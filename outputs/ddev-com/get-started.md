<!--
source-url: https://ddev.com/get-started
fetched-at: 2025-09-30T19:23:35-04:00
title: Get Started | DDEV
-->
 Get Started \| DDEV 

Raised: $8,049Goal: $12,000

Raised: $8,049Goal: $12,000

67% of monthly goalHelp us cross the finish line!

[Sponsor DDEV](https://github.com/sponsors/ddev)

# Get Started

Install and start using DDEV.

## Choose your platform:

We’ll use OrbStack since it’s the simplest of [several options](https://docs.ddev.com/en/stable/users/install/docker-installation/#macos). OrbStack is not free for professional use, but several other options are open\-source and free to use.

## 1/4Install OrbStack Docker Provider

With [Homebrew](https://brew.sh) installed, you
 can install OrbStack with one command:

```
→ brew install orbstack docker
```

Download and run the [OrbStack installer](https://orbstack.dev/download).

Launch OrbStack, accept the license agreement.

Confirm that you now have a Docker provider:

```
→ docker version
```

## 2/4Install DDEV

```
→ brew install ddev/ddev/ddev
```

```
→ curl -fsSL https://ddev.com/install.sh | bash
```

Confirm that DDEV is installed: 🎉

```
→ ddev -v
ddev version v1.24.8
```

## 3/4Run `mkcert -install`

Running `mkcert -install` is a one\-time operation. It allows your browser to trust the HTTPS/TLS certificates served by DDEV.

```
→ mkcert -install
Created a new local CA 💥
Sudo password:
The local CA is now installed in the system trust store! ⚡️
The local CA is now installed in the Firefox trust store (requires browser restart)! 🦊
```

## 4/4Create a
 Project

Navigate to a project you’d like to spin up with DDEV:

```
→ cd ~/dev/my-project
```

Initialize the project by running the [`ddev config`](https://docs.ddev.com/en/stable/users/usage/commands/#config) command:

```
→ ddev config
```

Start the project for the first time. You’ll use the same command to start
 it later, too!

```
→ ddev start
```

If it’s a Composer project, you may also need to run [`ddev composer install`](https://docs.ddev.com/en/stable/users/usage/commands/#composer).

Now run the [launch command](https://docs.ddev.com/en/stable/users/usage/commands/#launch) to open your project in a browser:

```
→ ddev launch
```

## Explore \& Enjoy!

Take a peek at your project’s new `.ddev/` directory. You can add
 this to your repo to share your DDEV config, edit `.ddev/config.yaml` to change [project options](https://docs.ddev.com/en/stable/users/configuration/config/), or even go about your business and pretend this folder doesn’t exist.

Run the [help command](https://docs.ddev.com/en/stable/users/usage/commands/#help) (or plain `ddev`) to see the actions you can take with the CLI:

```
→ ddev -h
```

Use the [describe command](https://docs.ddev.com/en/stable/users/usage/commands/#describe) to see a project’s parts and database connection details:

```
→ ddev describe
```

If you’re done working on a project and want to shut it down without
 removing anything, use the [stop command](https://docs.ddev.com/en/stable/users/usage/commands/#stop):

```
→ ddev stop
```

If you were just kicking the tires and you want to permanently delete the
 project and its resources without touching your code, run the [delete command](https://docs.ddev.com/en/stable/users/usage/commands/#delete):

```
→ ddev delete
```

DDEV will remove everything it created for the project and have no memory of
 its existence.

To [uninstall](https://docs.ddev.com/en/stable/users/usage/uninstall/) DDEV, first clean up its Docker bits and delete its files from
 your system:

```
→ ddev clean --all
→ ddev hostname --remove-inactive
→ rm -r ~/.ddev
→ rm -r ~/.ddev_mutagen_data_directory
```

Then remove the `ddev` binary however you installed it:

```
→ brew uninstall ddev
```

```
→ rm /usr/local/bin/ddev
```

## Join the DDEV Community

DDEV is an open source project with a growing community, and there are lots
 of ways to [get involved](/support-ddev)!

We’ll use WSL2 with Docker\-CE since it’s the fastest and most
 straightforward of [several options](https://docs.ddev.com/en/stable/users/install/docker-installation/#windows).

## 1/3Install WSL2
 with Ubuntu

Run the following in PowerShell terminal:

```
\> wsl --install
```

You’ll probably need to reboot.

If you had previously installed WSL, update it:

```
\> wsl --update
```

Then, install an Ubuntu distro named "DDEV":

```
\> wsl --install Ubuntu --name DDEV
```

Verify that you now have an Ubuntu distro set as default:

```
\> wsl -l -v
 NAME STATE VERSION
* DDEV Stopped 2
```

## 2/3 Run the Installer

[Download Windows Installer ↓](https://github.com/ddev/ddev/releases/download/v1.24.8/ddev_windows_amd64_installer.v1.24.8.exe)

Run the installer selecting the preferred "Docker CE" approach and selecting your "DDEV" distro. You can also find all releases at [DDEV Releases](https://github.com/ddev/ddev/releases).

In the “DDEV” terminal app or Windows Terminal "DDEV" profile, confirm that the `ddev` binary is
 installed: 🎉

```
$ ddev --version
ddev version v1.24.8
```

## 3/3Create a
 Project

Tip: Watch the [video tutorial](/blog/watch-ddev-local-from-scratch-with-windows-wsl2/) showing all of this.

**Important:** Work inside the WSL2 "DDEV" distro, not on your Windows C:\\ drive. Open the "DDEV" app from your Start menu to access the Linux terminal.

To view files from Windows Explorer or your IDE: `Explorer > Linux > DDEV > home > [your-username]`

Create a directory for your project:

```
$ mkdir -p ~/dev/my-project && cd ~/dev/my-project
```

Initialize the project by running the [`ddev config`](https://docs.ddev.com/en/stable/users/usage/commands/#config) command:

```
$ ddev config
```

Start the project for the first time. You'll use the same command to start
 it later, too!

```
$ ddev start
```

If it's a Composer project, you may also need to run [`ddev composer install`](https://docs.ddev.com/en/stable/users/usage/commands/#composer).

Now run the [launch command](https://docs.ddev.com/en/stable/users/usage/commands/#launch) to open your project in a browser:

```
$ ddev launch
```

## Explore \& Enjoy!

Take a peek at your project's new `.ddev/` directory. You can add
 this to your repo to share your DDEV config, edit `.ddev/config.yaml` to change [project options](https://docs.ddev.com/en/stable/users/configuration/config/), or even go about your business and pretend this folder doesn't exist.

Run the [help command](https://docs.ddev.com/en/stable/users/usage/commands/#help) (or plain `ddev`) to see the actions you can take with the CLI:

```
$ ddev -h
```

Use the [describe command](https://docs.ddev.com/en/stable/users/usage/commands/#describe) to see a project's parts and database connection details:

```
$ ddev describe
```

If you're done working on a project and want to shut it down without
 removing anything, use the [stop command](https://docs.ddev.com/en/stable/users/usage/commands/#stop):

```
$ ddev stop
```

If you were just kicking the tires and you want to permanently delete the
 project and its resources without touching your code, run the [delete command](https://docs.ddev.com/en/stable/users/usage/commands/#delete):

```
$ ddev delete
```

DDEV will remove everything it created for the project and have no memory of
 its existence.

To [uninstall](https://docs.ddev.com/en/stable/users/usage/uninstall/) DDEV, first clean up its Docker bits and delete its files from
 your system:

```
$ ddev clean --all
$ ddev hostname --remove-inactive
$ rm -r ~/.ddev
```

Remove the `ddev` binary from the WSL2 distro:

```
$ sudo apt-get remove ddev ddev-wsl2
```

Lastly, remove DDEV from Windows by visiting *Add or remove programs*,
 finding “DDEV”, and choosing *Uninstall*. If you do not need the "DDEV" distro, you can also remove it by running `wsl --unregister DDEV`.

## Join the DDEV Community

DDEV is an open source project with a growing community, and there are lots
 of ways to [get involved](/support-ddev)!

We’ll install Docker and DDEV with your package manager, as detailed in the [Linux installation docs](https://docs.ddev.com/en/stable/users/install/ddev-installation/#linux).

## 1/4Install
 Docker

Docker installation on Linux depends on what flavor you’re using.
 It’s best to use your native package repository (`apt`, `yum`, etc.):

* [Ubuntu](https://docs.docker.com/install/linux/docker-ce/ubuntu/)
* [CentOS](https://docs.docker.com/install/linux/docker-ce/centos/)
* [Debian](https://docs.docker.com/install/linux/docker-ce/debian/)
* [Fedora](https://docs.docker.com/install/linux/docker-ce/fedora/)
* [binaries](https://docs.docker.com/install/linux/docker-ce/binaries/)

Linux installation **absolutely** requires adding your Linux user to the `docker` group,
 and configuring the Docker daemon to start at boot.
 See [Post\-installation steps for Linux](https://docs.docker.com/engine/install/linux-postinstall/).

## 2/4Install DDEV

```
$ sudo sh -c 'echo ""'
$ sudo apt-get update && sudo apt-get install -y curl
$ sudo install -m 0755 -d /etc/apt/keyrings
$ curl -fsSL https://pkg.ddev.com/apt/gpg.key | gpg --dearmor | sudo tee /etc/apt/keyrings/ddev.gpg > /dev/null
$ sudo chmod a+r /etc/apt/keyrings/ddev.gpg
$ sudo sh -c 'echo ""'
$ echo "deb [signed-by=/etc/apt/keyrings/ddev.gpg] https://pkg.ddev.com/apt/ * *" | sudo tee /etc/apt/sources.list.d/ddev.list >/dev/null
$ sudo sh -c 'echo ""'
$ sudo apt-get update && sudo apt-get install -y ddev

```

```
$ sudo sh -c 'echo ""'
$ echo '[ddev]
name=ddev
baseurl=https://pkg.ddev.com/yum/
gpgcheck=0
enabled=1' | perl -p -e 's/^ +//' | sudo tee /etc/yum.repos.d/ddev.repo >/dev/null
$ sudo sh -c 'echo ""'
$ sudo dnf install --refresh ddev

```

```
$ yay -S ddev-bin
```

```
$ curl -fsSL https://ddev.com/install.sh | bash
```

Confirm that you’ve now got DDEV installed: 🎉

```
$ ddev -v
ddev version v1.24.8
```

## 3/4Run `mkcert -install`

Running `mkcert -install` is a one\-time operation. It allows your browser to trust the HTTPS/TLS certificates served by DDEV.

```
$ mkcert -install
Created a new local CA 💥
The local CA is now installed in the system trust store! ⚡️
The local CA is now installed in the Firefox and/or Chrome/Chromium trust store (requires browser restart)! 🦊
```

## 4/4Create a
 Project

Navigate to a project you’d like to spin up with DDEV:

```
$ cd ~/dev/my-project
```

Initialize the project by running the [`ddev config`](https://docs.ddev.com/en/stable/users/usage/commands/#config) command:

```
$ ddev config
```

Start the project for the first time. You’ll use the same command to start
 it later, too!

```
$ ddev start
```

If it’s a Composer project, you may also need to run [`ddev composer install`](https://docs.ddev.com/en/stable/users/usage/commands/#composer).

Now run the [launch command](https://docs.ddev.com/en/stable/users/usage/commands/#launch) to open your project in a browser:

```
$ ddev launch
```

## Explore \& Enjoy!

Take a peek at your project’s new `.ddev/` directory. You can add
 this to your repo to share your DDEV config, edit `.ddev/config.yaml` to change [project options](https://docs.ddev.com/en/stable/users/configuration/config/), or even go about your business and pretend this folder doesn’t exist.

Run the [help command](https://docs.ddev.com/en/stable/users/usage/commands/#help) (or plain `ddev`) to see the actions you can take with the CLI:

```
$ ddev -h
```

Use the [describe command](https://docs.ddev.com/en/stable/users/usage/commands/#describe) to see a project’s parts and database connection details:

```
$ ddev describe
```

If you’re done working on a project and want to shut it down without
 removing anything, use the [stop command](https://docs.ddev.com/en/stable/users/usage/commands/#stop):

```
$ ddev stop
```

If you were just kicking the tires and you want to permanently delete the
 project and its resources without touching your code, run the [delete command](https://docs.ddev.com/en/stable/users/usage/commands/#delete):

```
$ ddev delete
```

DDEV will remove everything it created for the project and have no memory of
 its existence.

To [uninstall](https://docs.ddev.com/en/stable/users/usage/uninstall/) DDEV, first clean up its Docker bits and delete its files from
 your system:

```
$ ddev clean --all
$ ddev hostname --remove-inactive
$ rm -r ~/.ddev
```

Then remove the `ddev` binary however you installed it:

```
$ sudo apt-get remove ddev
```

```
$ sudo dnf remove ddev
```

```
$ yay -R ddev-bin
```

```
$ sudo rm /usr/local/bin/ddev
```

## Join the DDEV Community

DDEV is an open source project with a growing community, and there are lots
 of ways to [get involved](/support-ddev)!

## 1/2Launch a
 Provider \& Install DDEV

1. [Create a new codespace](https://github.com/codespaces/new) for your project or open an existing one.
2. Edit the project’s `.devcontainer/devcontainer.json` file:

  ```
  { "image": "mcr.microsoft.com/devcontainers/universal:2", "features": { "ghcr.io/ddev/ddev/install\-ddev:latest": {} }}
  ```

3. Save the file and rebuild the container by running VS Code’s
 “Codespaces: Rebuild Container” action. (`⌘` \+ `SHIFT` \+ `P` on a Mac or `CTRL` \+ `SHIFT` \+ `P` on Windows, then search for “rebuild”.)

Confirm that you’ve now got DDEV installed: 🎉

```
→ ddev -v
ddev version v1.24.8
```

## 2/2Create a
 Project

Navigate to a project you’d like to spin up with DDEV:

```
→ cd ~/dev/my-project
```

Initialize the project by running the [`ddev config`](https://docs.ddev.com/en/stable/users/usage/commands/#config) command:

```
→ ddev config
```

Start the project for the first time. You’ll use the same command to start
 it later, too!

```
→ ddev start
```

If it’s a Composer project, you may also need to run [`ddev composer install`](https://docs.ddev.com/en/stable/users/usage/commands/#composer).

Now run the [launch command](https://docs.ddev.com/en/stable/users/usage/commands/#launch) to open your project in a browser:

```
→ ddev launch
```

## Explore \& Enjoy!

Take a peek at your project’s new `.ddev/` directory. You can add
 this to your repo to share your DDEV config, edit `.ddev/config.yaml` to change [project options](https://docs.ddev.com/en/stable/users/configuration/config/), or even go about your business and pretend this folder doesn’t exist.

Run the [help command](https://docs.ddev.com/en/stable/users/usage/commands/#help) (or plain `ddev`) to see the actions you can take with the CLI:

```
→ ddev -h
```

Use the [describe command](https://docs.ddev.com/en/stable/users/usage/commands/#describe) to see a project’s parts and database connection details:

```
→ ddev describe
```

If you’re done working on a project and want to shut it down without
 removing anything, use the [stop command](https://docs.ddev.com/en/stable/users/usage/commands/#stop):

```
→ ddev stop
```

If you were just kicking the tires and you want to permanently delete the
 project and its resources without touching your code, run the [delete command](https://docs.ddev.com/en/stable/users/usage/commands/#delete):

```
→ ddev delete
```

DDEV will remove everything it created for the project and have no memory of
 its existence.

## Join the DDEV Community

DDEV is an open source project with a growing community, and there are lots
 of ways to [get involved](/support-ddev)!

