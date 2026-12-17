# Keryx Mining OS

A small, headless operating system for Keryx mining rigs with NVIDIA cards. Flash it to a USB stick, plug the rig into your router, scan the QR code on its screen with your phone, and the rig is mining. You watch it from your phone or any PC in your home network with **[Keryx Node Sentinel](https://github.com/neuralmarscore/keryx-node-sentinel)**.
*Unofficial community tool, in beta – feedback welcome.*

![Rig screen after the first start](docs/rig-screen.png)

## Why this OS

- **Made for Keryx:** the official [keryx-miner-supr](https://github.com/ocminer/keryx-miner-supr), Node Sentinel and the right NVIDIA driver, nothing else.
- **No keyboard needed:** the rig's screen shows its address and a QR code. Everything else happens in the browser on your phone.
- **Updates itself, like Sentinel:** miner, Sentinel and the OS tools update on their own, and a miner that does not start is rolled back automatically.
- **Safe by design:** only your public wallet address is ever asked for, never a seed phrase. Downloads only come from GitHub and the miner is checksum-verified. SSH is off until you turn it on.

## Features

- **Bootable USB image:** Ubuntu 24.04 base, about 600 MB to download, fits on any 8 GB stick. UEFI (also with Secure Boot) and legacy BIOS.
- **First start:** uses the full size of the stick, gives the rig its own name and keys, and installs Ubuntu's recommended NVIDIA driver. The rig restarts once by itself (5–15 minutes).
- **Setup in the browser:** a wizard in the Sentinel look, protected by a 6-digit setup code from the rig screen. Steps: wallet → node (pool, solo with a node in your network, or solo on this rig) → GPUs & storage → install with a live log.
- **Miner from its official release:** `modern` build for RTX 20 and newer, `legacy` build for older cards, SHA-256 verified before it runs. The miner is not bundled or modified.
- **AI models on a second disk (optional):** the wizard can format a spare disk for the AI models. It asks first, and never touches the system stick or a disk in use.
- **Node Sentinel preinstalled** on port 8501, with your wallet and node filled in.
- **Automatic updates with rollback:** every 6 hours. If a new miner does not start, the rig goes back to the previous one and skips that version.
- **Miner profile:** start arguments, download names and the miner API live in [`miner-profile.json`](miner-profile.json). When the miner changes, only that file changes online, and every rig picks it up on the next check.

| Setup on your phone | Sentinel on the rig |
|---|---|
| ![Setup wizard](docs/setup-wizard.png) | ![Node Sentinel](docs/sentinel-on-rig.png) |

## Download and flash

1. Download `keryx-mining-os-<version>.img.xz` from the [Releases page](../../releases).
2. Flash it to a USB stick (8 GB or more) with [balenaEtcher](https://etcher.balena.io) or [Rufus](https://rufus.ie). Both take the `.img.xz` directly.
3. Plug the stick and a network cable into the rig and start it from the stick.
4. Scan the QR code on the rig's screen, or open the address shown there on any PC in your home network, and enter the setup code.

Notes:
- **Secure Boot:** the stick boots with Secure Boot on. If Ubuntu has no signed driver for your card, the driver is built on the rig and Secure Boot has to be switched off in the BIOS.
- **Maintenance login:** press Ctrl+Alt+F2. User `miner`, password `keryx`. You must pick a new password at the first login.
- **SSH** is off. Turn it on after you changed the password: `sudo systemctl enable --now ssh`.
- The first start of the miner downloads its AI model (several GB). Shares follow after that.

## Install on an existing Ubuntu (without the stick)

Already have Ubuntu 22.04 or 24.04 on the rig? Copy this folder to it and run:

```bash
sudo bash install.sh
```

It checks the NVIDIA driver, asks for wallet, rig name, mode, AI tier and auto-update, installs the miner and Sentinel and shows a QR code at the end. Remove it again with `sudo bash uninstall.sh` (add `--all` to also delete models and history).

## Everyday commands

| What | Command |
|---|---|
| Status and versions | `keryx-update status` |
| Look for a new miner | `keryx-update check` |
| Update the miner now | `sudo keryx-update install` |
| Go back to the previous miner | `sudo keryx-update rollback` |
| Update Sentinel / the OS tools | `sudo keryx-update sentinel` · `sudo keryx-update os` |
| Change settings | `sudo keryx-setup && sudo systemctl restart keryx-miner` |
| Miner log | `tail -f /var/lib/keryx/logs/keryx-miner.log` |
| Services | `systemctl status keryx-miner keryx-sentinel` |

## Where things live

| Path | What |
|---|---|
| `/etc/keryx/rig.json` | your settings |
| `/opt/keryx/bin` | the OS tools (this repository's `bin/`) |
| `/opt/keryx/miner/versions/<ver>` | installed miner versions; `current` points to the active one |
| `/opt/keryx/sentinel` | Node Sentinel |
| `/var/lib/keryx/models` | AI models (they survive miner updates) |
| `/var/lib/keryx/logs` | logs, rotated daily |

## Known limitations (beta)

- Tested in a virtual PC (UEFI): boot, growing the stick, rig identity, rig screen, setup page and Sentinel work. **Not yet tested on real rigs:** the NVIDIA driver install at first start, formatting a second disk, legacy BIOS boot.
- Solo mode needs a `keryxd` node in your network or on the rig. The OS does not install the node yet, because there is no official Linux build.
- NVIDIA only (the Keryx miner is CUDA). AMD cards are not supported.
- Firewall: never forward ports 80 or 8501 in your router.

## Project layout (for contributors)

- `bin/keryxos.py` – shared helpers: paths, settings, miner profile, GitHub releases, safe downloads
- `bin/keryx-update` – updates for miner, Sentinel and the OS tools, with rollback
- `bin/keryx-setup` – setup wizard in the terminal (used by `install.sh`)
- `bin/keryx-web` – setup wizard in the browser (port 80)
- `bin/keryx-console` – status screen with QR code on the rig's monitor
- `bin/keryx-firstboot` – first start: grow the stick, identity, NVIDIA driver
- `bin/keryx-data-disk` – formats a spare disk for the AI models
- `bin/keryx-miner-run` – starts the miner with the arguments from the profile
- `systemd/` – the services and the update timer
- `image/build-image.sh` – builds the USB image

## Building the image (maintainers)

`sudo bash image/build-image.sh <version>` on Ubuntu (needs `debootstrap gdisk dosfstools mtools xz-utils zerofree`). Node Sentinel is taken from its latest release. GitHub Actions (`.github/workflows/build-image.yml`) does it whenever a release is published and attaches the image to it. A test build without a release: Actions → Build Mining OS image → Run workflow.

## Releasing an update (maintainers)

Rigs with auto-update on check this repository's releases every 6 hours.

1. Push the changes to `main`.
2. On GitHub create a **Release** with a higher tag (e.g. `v0.2.0`). Rigs update their OS tools within 6 hours, and GitHub builds a new USB image for new users.

A change to `miner-profile.json` on `main` reaches all rigs without a release.

## Credits

Idea: **rocknrollfella** · built by **RaRan88** with Claude · miner: [keryx-miner-supr](https://github.com/ocminer/keryx-miner-supr) by ocminer / Suprnova (its own license; this OS only downloads and starts the official release).

Feedback and bugs: [Issues](../../issues) · Discord: `raran88`

## License

GNU GPL v3 – Copyright (c) 2026 RaRan88. See the `LICENSE` file. You may use, change and share this OS, also commercially, as long as your changed version stays open source under the GPL and keeps this copyright notice.

Node Sentinel, which the image includes, is under the MIT License (see its own repository).
