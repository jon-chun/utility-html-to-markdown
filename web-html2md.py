#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import traceback
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple
from urllib.parse import urljoin, urlparse, urlunparse, urldefrag, parse_qsl, urlencode
from urllib import robotparser

import requests
import yaml
from bs4 import BeautifulSoup
from requests import Response

# --- 3P lib: html-to-markdown ---
from html_to_markdown import (
    convert_to_markdown,
    convert_to_markdown_stream,
    HtmlToMarkdownError,
    MissingDependencyError,
)

# -------------------- Constants / Globals --------------------
ROBOTS_FLAG = False  # <== NEW: default False (ignore robots). Can be overridden by config or CLI.

SAFE_ALLOWED = re.compile(r"[a-z0-9_\-]")
DASHES = re.compile(r"[-]{2,}")
UNDERS = re.compile(r"[_]{2,}")

def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)

def canonicalize_url(u: str) -> str:
    url, _frag = urldefrag(u)
    p = urlparse(url)
    q = parse_qsl(p.query, keep_blank_values=True)
    q.sort()
    return urlunparse((p.scheme.lower(), p.netloc.lower(), p.path or "/", p.params, urlencode(q), ""))

def safe_component(raw: str) -> str:
    if not raw:
        return "index"
    s = raw.replace(".", "-").replace(" ", "_").lower()
    out = []
    for ch in s:
        if SAFE_ALLOWED.match(ch) or ch.isalnum():
            out.append(ch)
        elif ch in ["/", "\\"]:
            out.append("-")
        else:
            out.append("-")
    s2 = "".join(out)
    s2 = DASHES.sub("-", s2)
    s2 = UNDERS.sub("_", s2).strip("-_")
    return s2 or "index"

def url_to_output_paths(url: str, root_dir: str) -> Tuple[str, str]:
    p = urlparse(url)
    safe_root = safe_component(p.netloc)
    path_part = (p.path or "/").strip("/")
    path_part = "index" if not path_part else path_part.replace("/", "__")
    page_base = path_part
    if p.query:
        page_base += "__q_" + safe_component(p.query)
    safe_page = safe_component(page_base)
    root_folder = os.path.join(root_dir, safe_root)
    page_md_path = os.path.join(root_folder, f"{safe_page}.md")
    return root_folder, page_md_path

def is_probably_html(resp: Response) -> bool:
    ctype = (resp.headers.get("Content-Type") or "").lower()
    return "text/html" in ctype or "application/xhtml" in ctype or ctype.startswith("text/")

def extract_metadata(html: bytes) -> Dict[str, Optional[str]]:
    try:
        soup = BeautifulSoup(html, "lxml")
    except Exception:
        soup = BeautifulSoup(html, "html.parser")
    title = (soup.title.string.strip() if soup.title and soup.title.string else None)
    desc_tag = soup.find("meta", attrs={"name": "description"})
    desc = desc_tag["content"].strip() if (desc_tag and desc_tag.has_attr("content")) else None
    return {"title": title, "meta_description": desc}

def find_links(html: bytes, base_url: str) -> List[str]:
    try:
        soup = BeautifulSoup(html, "lxml")
    except Exception:
        soup = BeautifulSoup(html, "html.parser")
    out = []
    for a in soup.find_all(["a", "area"]):
        href = (a.get("href") or "").strip()
        if not href or href.startswith(("mailto:", "javascript:", "tel:", "data:")):
            continue
        out.append(canonicalize_url(urljoin(base_url, href)))
    return out

# -------------------- Config models --------------------
@dataclass
class MarkdownOptions:
    parser: str = "lxml"
    heading_style: str = "atx"
    list_indent_width: int = 2
    preprocess_html: bool = True
    preprocessing_preset: str = "aggressive"
    whitespace_mode: str = "normalized"
    highlight_style: str = "double-equal"
    br_in_tables: bool = False
    stream_processing: bool = False
    wrap: bool = False
    wrap_width: int = 100

@dataclass
class GlobalsConfig:
    website_depth_max: int = 3
    output_dir: str = "outputs"
    logs_dir: str = "log"
    cache_dir: str = ".cache"                  # <== NEW
    user_agent: str = "web-html2md/1.1"
    timeout_seconds: int = 20
    request_delay_seconds: float = 0.5
    max_pages_per_site: int = 1000
    same_domain_only: bool = True
    respect_robots_txt: bool = ROBOTS_FLAG     # <== default from global flag
    include_url_patterns: List[str] = field(default_factory=list)
    disallowed_url_patterns: List[str] = field(default_factory=list)
    markdown: MarkdownOptions = field(default_factory=MarkdownOptions)

@dataclass
class TargetsConfig:
    pages: List[str] = field(default_factory=list)
    sites: List[SiteTarget] = field(default_factory=list)


@dataclass
class AppConfig:
    version: int = 1
    globals: GlobalsConfig = field(default_factory=GlobalsConfig)
    targets: TargetsConfig = field(default_factory=TargetsConfig)

@dataclass
class SiteTarget:
    url: str
    website_depth_max: Optional[int] = None  # None => use globals.website_depth_max


# -------------------- Lightweight cache --------------------
class Cache:
    """Very small persistent cache using one JSON file per URL hash,
    plus a pre-scan of outputs to avoid re-downloading/overwriting."""
    def __init__(self, cache_dir: str, output_dir: str) -> None:
        self.cache_dir = cache_dir
        self.output_dir = output_dir
        ensure_dir(cache_dir)
        self._done_paths: Set[str] = set()
        self._scan_outputs()

    def _scan_outputs(self) -> None:
        if not os.path.isdir(self.output_dir):
            return
        for root, _, files in os.walk(self.output_dir):
            for fn in files:
                if fn.endswith(".md"):
                    self._done_paths.add(os.path.join(root, fn))

    @staticmethod
    def _url_key(url: str) -> str:
        return hashlib.sha1(url.encode("utf-8")).hexdigest()

    def get_meta(self, url: str) -> Dict[str, Any]:
        key = self._url_key(url)
        path = os.path.join(self.cache_dir, f"{key}.json")
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def set_meta(self, url: str, meta: Dict[str, Any]) -> None:
        key = self._url_key(url)
        path = os.path.join(self.cache_dir, f"{key}.json")
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def output_exists_for(self, url: str, root_dir: str) -> bool:
        _, md_path = url_to_output_paths(url, root_dir)
        return md_path in self._done_paths or os.path.exists(md_path)

# -------------------- Crawler --------------------
class Crawler:
    def __init__(self, cfg: AppConfig, dry_run: bool, no_cache: bool) -> None:
        self.cfg = cfg
        self.dry_run = dry_run
        self.no_cache = no_cache
        self.session = requests.Session()
        self.session.headers["User-Agent"] = cfg.globals.user_agent
        self.timeout = cfg.globals.timeout_seconds
        self.cache = Cache(cfg.globals.cache_dir, cfg.globals.output_dir)
        self.robots_cache: Dict[str, robotparser.RobotFileParser] = {}

        self.include_re = [re.compile(p) for p in (cfg.globals.include_url_patterns or []) if p]
        self.disallow_re = [re.compile(p) for p in (cfg.globals.disallowed_url_patterns or []) if p]

        self.run_log: Dict[str, Any] = {
            "started_at": now_iso(),
            "config": json.loads(json.dumps(cfg, default=lambda o: o.__dict__)),
            "runs": [],
        }
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        ensure_dir(cfg.globals.logs_dir)
        ensure_dir(cfg.globals.output_dir)
        self.log_path = os.path.join(cfg.globals.logs_dir, f"log_{ts}.json")
        self.report_path = os.path.join(cfg.globals.output_dir, f"report_{ts}.md")

    # --- robots ---
    def can_fetch(self, url: str) -> bool:
        if not self.cfg.globals.respect_robots_txt:
            return True
        p = urlparse(url)
        root = f"{p.scheme}://{p.netloc}"
        rp = self.robots_cache.get(root)
        if rp is None:
            rp = robotparser.RobotFileParser()
            rp.set_url(urljoin(root, "/robots.txt"))
            try:
                rp.read()
            except Exception:
                rp.parse("")  # permissive on failure
            self.robots_cache[root] = rp
        return rp.can_fetch(self.cfg.globals.user_agent, url)

    # --- fetch with If-None-Match / If-Modified-Since support ---
    def fetch(self, url: str) -> Tuple[Optional[Response], Optional[Exception], bool]:
        """returns (response, error, not_modified)"""
        if self.dry_run:
            return None, None, False

        headers = {}
        if not self.no_cache:
            meta = self.cache.get_meta(url)
            if et := meta.get("etag"):
                headers["If-None-Match"] = et
            if lm := meta.get("last_modified"):
                headers["If-Modified-Since"] = lm

        backoff = [0, 1, 2]
        last_exc = None
        for d in backoff:
            if d:
                time.sleep(d)
            try:
                resp = self.session.get(url, timeout=self.timeout, allow_redirects=True, headers=headers)
                if resp.status_code == 304:
                    return resp, None, True
                return resp, None, False
            except Exception as e:
                last_exc = e
        return None, last_exc, False

    # --- convert ---
    def convert_html(self, html_bytes: bytes) -> Tuple[str, Optional[str]]:
        o = self.cfg.globals.markdown
        try:
            if o.stream_processing:
                chunks = []
                for ch in convert_to_markdown_stream(html_bytes, chunk_size=4096 if o.preprocess_html else 2048):
                    chunks.append(ch)
                return "".join(chunks), None
            else:
                md = convert_to_markdown(
                    html_bytes,
                    parser=(None if o.parser == "auto" else o.parser) or "lxml",
                    heading_style=o.heading_style,
                    list_indent_width=o.list_indent_width,
                    preprocess_html=o.preprocess_html,
                    preprocessing_preset=o.preprocessing_preset,
                    whitespace_mode=o.whitespace_mode,
                    highlight_style=o.highlight_style,
                    br_in_tables=o.br_in_tables,
                    wrap=o.wrap,
                    wrap_width=o.wrap_width,
                )
                return md, None
        except MissingDependencyError as e:
            try:
                md = convert_to_markdown(html_bytes, parser="html.parser")
                return md, None
            except Exception as e2:
                return "", f"MissingDependencyError->fallback_failed: {e2}"
        except HtmlToMarkdownError as e:
            return "", f"HtmlToMarkdownError: {e}"
        except Exception as e:
            return "", f"Unexpected conversion error: {e}"

    # --- single page ---
    def process_page(self, url: str, depth: int) -> Dict[str, Any]:
        t0 = time.monotonic()
        url = canonicalize_url(url)
        entry: Dict[str, Any] = {
            "url": url, "depth": depth, "status": "unknown", "http_status": None,
            "content_bytes": None, "md_bytes": None, "output_path": None,
            "elapsed_seconds": None, "error": None, "meta": None, "cache_used": False,
        }

        # skip if output already exists (pre-scan)
        if not self.no_cache and self.cache.output_exists_for(url, self.cfg.globals.output_dir):
            entry["status"] = "skipped"
            entry["error"] = {"type": "cache", "message": "output already exists"}
            print(f"[skip exists] {url}")
            entry["elapsed_seconds"] = round(time.monotonic() - t0, 3)
            return entry

        try:
            if not self.can_fetch(url):
                entry["status"] = "skipped"
                entry["error"] = {"type": "robots", "message": "Blocked by robots.txt"}
                print(f"[skip robots] {url}")
                return entry

            # DRY RUN: simulate success up to conversion
            if self.dry_run:
                root_folder, md_path = url_to_output_paths(url, self.cfg.globals.output_dir)
                entry["status"] = "dry-run"
                entry["output_path"] = md_path
                print(f"[dry-run] {url} -> would write {md_path}")
                return entry

            resp, err, not_modified = self.fetch(url)
            if err is not None:
                entry["status"] = "error"
                entry["error"] = {"type": "network", "message": str(err), "traceback": traceback.format_exc()}
                print(f"[error fetch] {url} -> {err}")
                return entry

            if not_modified:
                # use previous metadata, do not re-write file
                entry["status"] = "skipped"
                entry["error"] = {"type": "cache", "message": "HTTP 304 Not Modified"}
                entry["http_status"] = 304
                entry["cache_used"] = True
                print(f"[304 cached] {url}")
                return entry

            entry["http_status"] = resp.status_code
            if resp.status_code != 200:
                entry["status"] = "error"
                entry["error"] = {"type": "http", "message": f"HTTP {resp.status_code}"}
                print(f"[http {resp.status_code}] {url}")
                return entry

            if not is_probably_html(resp):
                entry["status"] = "skipped"
                entry["error"] = {"type": "content-type", "message": resp.headers.get("Content-Type")}
                print(f"[skip non-html] {url}")
                return entry

            html_bytes = resp.content or b""
            entry["content_bytes"] = len(html_bytes)
            entry["meta"] = extract_metadata(html_bytes)

            md_text, conv_err = self.convert_html(html_bytes)
            if conv_err:
                entry["status"] = "error"
                entry["error"] = {"type": "convert", "message": conv_err}
                print(f"[error convert] {url} -> {conv_err}")
                return entry

            root_folder, md_path = url_to_output_paths(url, self.cfg.globals.output_dir)
            ensure_dir(root_folder)
            # prepend source header (helps future mapping)
            header = [
                "<!--",
                f"source-url: {url}",
                f"fetched-at: {now_iso()}",
                f"title: {(entry.get('meta') or {}).get('title') or ''}",
                "-->",
                "",
            ]
            with open(md_path, "w", encoding="utf-8") as f:
                f.write("\n".join(header) + md_text)
            entry["output_path"] = md_path
            entry["md_bytes"] = len(md_text.encode("utf-8"))
            entry["status"] = "ok"
            print(f"[ok] {url} -> {md_path}")

            # update cache metadata
            if not self.no_cache:
                meta = {
                    "etag": resp.headers.get("ETag"),
                    "last_modified": resp.headers.get("Last-Modified"),
                    "stored_path": md_path,
                    "stored_at": now_iso(),
                    "http_status": 200,
                }
                self.cache.set_meta(url, meta)

            return entry
        except KeyboardInterrupt:
            raise
        except Exception as e:
            entry["status"] = "error"
            entry["error"] = {"type": "unexpected", "message": str(e), "traceback": traceback.format_exc()}
            print(f"[error unexpected] {url} -> {e}")
            return entry
        finally:
            entry["elapsed_seconds"] = round((entry.get("elapsed_seconds") or 0) + (time.monotonic() - t0), 3)

    # --- site crawl ---
    def crawl_site(self, start_url: str, depth_limit: Optional[int]) -> Dict[str, Any]:
        t0 = time.monotonic()
        start_url = canonicalize_url(start_url)
        root_netloc = urlparse(start_url).netloc

        # effective depth = per-site override if provided, else global
        effective_depth = (
            max(0, int(depth_limit))
            if depth_limit is not None
            else max(0, self.cfg.globals.website_depth_max)
        )

        visited: Set[str] = set()
        q: deque[Tuple[str, int]] = deque([(start_url, 0)])
        pages: List[Dict[str, Any]] = []

        max_pages = max(1, self.cfg.globals.max_pages_per_site)

        while q and len(pages) < max_pages:
            url, depth = q.popleft()
            if url in visited:
                continue
            visited.add(url)

            if self.cfg.globals.same_domain_only and urlparse(url).netloc != root_netloc:
                continue
            if self.include_re and not any(r.search(url) for r in self.include_re):
                continue
            if self.disallow_re and any(r.search(url) for r in self.disallow_re):
                continue

            page = self.process_page(url, depth)
            pages.append(page)

            time.sleep(self.cfg.globals.request_delay_seconds)

            # discover children only if within depth AND not in dry-run mode
            if page["status"] in ("ok", "skipped", "dry-run") and depth < effective_depth and not self.dry_run:
                if page.get("http_status") == 200 and not page.get("error"):
                    # re-fetch for link discovery (simple + robust)
                    resp, _, _ = self.fetch(url)
                    if resp and resp.status_code == 200 and is_probably_html(resp):
                        for child in find_links(resp.content, url):
                            if child not in visited:
                                q.append((child, depth + 1))

        return {
            "start_url": start_url,
            "mode": "site",
            "root_domain": root_netloc,
            "effective_depth": effective_depth,
            "pages_processed": sum(1 for p in pages if p["status"] == "ok"),
            "pages_errors": sum(1 for p in pages if p["status"] == "error"),
            "pages_skipped": sum(1 for p in pages if p["status"] in ("skipped", "dry-run")),
            "elapsed_seconds": round(time.monotonic() - t0, 3),
            "pages": pages,
        }


    # --- run / report ---
    def run(self) -> Tuple[str, str]:
        t0 = time.monotonic()
        runs: List[Dict[str, Any]] = []

        # single pages
        for u in self.cfg.targets.pages:
            u = canonicalize_url(u)
            entry = {"start_url": u, "mode": "page", "pages": [self.process_page(u, 0)]}
            entry["pages_processed"] = sum(1 for p in entry["pages"] if p["status"] == "ok")
            entry["pages_errors"] = sum(1 for p in entry["pages"] if p["status"] == "error")
            entry["pages_skipped"] = sum(1 for p in entry["pages"] if p["status"] in ("skipped", "dry-run"))
            entry["elapsed_seconds"] = sum(p["elapsed_seconds"] or 0 for p in entry["pages"])
            runs.append(entry)
            time.sleep(self.cfg.globals.request_delay_seconds)

        # sites with per-site depth overrides
        for site in self.cfg.targets.sites:
            runs.append(self.crawl_site(site.url, site.website_depth_max))

        self.run_log.update(
            {"runs": runs, "finished_at": now_iso(), "total_elapsed_seconds": round(time.monotonic() - t0, 3)}
        )

        # write logs and report (even in dry-run)
        with open(self.log_path, "w", encoding="utf-8") as f:
            json.dump(self.run_log, f, indent=2, ensure_ascii=False)
        self._write_report_markdown()

        print(f"\n==> JSON log: {self.log_path}")
        print(f"==> Report : {self.report_path}")
        return self.log_path, self.report_path


    def _write_report_markdown(self) -> None:
        lines: List[str] = []
        lines.append("# web-html2md report")
        lines.append("")
        lines.append(f"- Started:  {self.run_log['started_at']}")
        lines.append(f"- Finished: {self.run_log.get('finished_at')}")
        lines.append(f"- Total elapsed: {self.run_log.get('total_elapsed_seconds')}s")
        lines.append("")

        for run in self.run_log["runs"]:
            if run["mode"] == "site":
                lines.append(
                    f"## Target: {run['start_url']}  ({run['mode']})  — depth used: {run.get('effective_depth', '?')}"
                )
            else:
                lines.append(f"## Target: {run['start_url']}  ({run['mode']})")

            lines.append(
                f"- OK: {run['pages_processed']} | Skipped: {run['pages_skipped']} | Errors: {run['pages_errors']} | Elapsed: {run['elapsed_seconds']}s"
            )
            lines.append("")
            lines.append("| Depth | HTTP | Bytes (html→md) | Title | Output | Status | Error |")
            lines.append("|------:|-----:|----------------:|-------|--------|--------|-------|")
            for p in run["pages"]:
                title = (p.get("meta") or {}).get("title") or ""
                html_b = p.get("content_bytes") or 0
                md_b = p.get("md_bytes") or 0
                err = ""
                if p["status"] == "error" and p.get("error"):
                    et = p["error"].get("type")
                    em = p["error"].get("message")
                    err = f"{et}: {em}" if (et or em) else "error"
                out = p.get("output_path") or ""
                lines.append(
                    f"| {p.get('depth', '')} | {p.get('http_status') or ''} | {html_b} → {md_b} | {title} | {out} | {p['status']} | {err} |"
                )
            lines.append("")

        ensure_dir(os.path.dirname(self.report_path))
        with open(self.report_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

# -------------------- Config & CLI --------------------
def load_config(path: str) -> AppConfig:
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}

    graw = raw.get("globals") or {}
    mraw = graw.get("markdown") or {}
    traw = raw.get("targets") or {}

    # --- Markdown options ---
    m = MarkdownOptions(
        parser=mraw.get("parser", "lxml"),
        heading_style=mraw.get("heading_style", "atx"),
        list_indent_width=int(mraw.get("list_indent_width", 2)),
        preprocess_html=bool(mraw.get("preprocess_html", True)),
        preprocessing_preset=mraw.get("preprocessing_preset", "aggressive"),
        whitespace_mode=mraw.get("whitespace_mode", "normalized"),
        highlight_style=mraw.get("highlight_style", "double-equal"),
        br_in_tables=bool(mraw.get("br_in_tables", False)),
        stream_processing=bool(mraw.get("stream_processing", False)),
        wrap=bool(mraw.get("wrap", False)),
        wrap_width=int(mraw.get("wrap_width", 100)),
    )

    # --- Globals ---
    g = GlobalsConfig(
        website_depth_max=int(graw.get("website_depth_max", 3)),
        output_dir=graw.get("output_dir", "outputs"),
        logs_dir=graw.get("logs_dir", "log"),
        cache_dir=graw.get("cache_dir", ".cache"),
        user_agent=graw.get("user_agent", "web-html2md/1.1"),
        timeout_seconds=int(graw.get("timeout_seconds", 20)),
        request_delay_seconds=float(graw.get("request_delay_seconds", 0.5)),
        max_pages_per_site=int(graw.get("max_pages_per_site", 1000)),
        same_domain_only=bool(graw.get("same_domain_only", True)),
        respect_robots_txt=bool(graw.get("respect_robots_txt", ROBOTS_FLAG)),
        include_url_patterns=list(graw.get("include_url_patterns") or []),
        disallowed_url_patterns=list(graw.get("disallowed_url_patterns") or []),
        markdown=m,
    )

    # --- Targets: normalize `sites` to List[SiteTarget] (backwards-compatible) ---
    sites_raw = list((traw.get("sites") or []))
    sites: List[SiteTarget] = []
    for item in sites_raw:
        if isinstance(item, str):
            sites.append(SiteTarget(url=item, website_depth_max=None))
        elif isinstance(item, dict):
            url = item.get("url")
            if not url:
                continue  # or raise ValueError("site entry missing 'url'")
            depth = item.get("website_depth_max", None)
            sites.append(
                SiteTarget(
                    url=url,
                    website_depth_max=int(depth) if depth is not None else None,
                )
            )
        # silently ignore unknown types

    t = TargetsConfig(
        pages=list(traw.get("pages") or []),
        sites=sites,
    )

    return AppConfig(
        version=int(raw.get("version", 1)),
        globals=g,
        targets=t,
    )


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Convert web pages/sites to Markdown files.")
    ap.add_argument("-c", "--config", default="config.yaml", help="Path to config.yaml")
    ap.add_argument("--dry-run", action="store_true", help="Plan only: no network fetches and no file writes")
    ap.add_argument("--no-cache", action="store_true", help="Ignore cache (re-download and overwrite outputs)")
    ap.add_argument("--robots", dest="robots", action="store_true", help="Respect robots.txt regardless of config")
    ap.add_argument("--no-robots", dest="no_robots", action="store_true", help="Ignore robots.txt regardless of config")
    return ap.parse_args()

def main() -> int:
    args = parse_args()
    try:
        cfg = load_config(args.config)
    except FileNotFoundError:
        print(f"ERROR: config file not found: {args.config}", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"ERROR: failed to parse config: {e}", file=sys.stderr)
        return 2

    # CLI overrides for robots flag
    if args.robots:
        cfg.globals.respect_robots_txt = True
    if args.no_robots:
        cfg.globals.respect_robots_txt = False

    ensure_dir(cfg.globals.output_dir)
    ensure_dir(cfg.globals.logs_dir)
    ensure_dir(cfg.globals.cache_dir)

    crawler = Crawler(cfg, dry_run=args.dry_run, no_cache=args.no_cache)
    try:
        crawler.run()
    except KeyboardInterrupt:
        print("\nInterrupted. Writing partial log/report...", file=sys.stderr)
        try:
            with open(crawler.log_path, "w", encoding="utf-8") as f:
                json.dump(crawler.run_log, f, indent=2, ensure_ascii=False)
            crawler._write_report_markdown()
        except Exception:
            pass
        return 130
    return 0

if __name__ == "__main__":
    sys.exit(main())
