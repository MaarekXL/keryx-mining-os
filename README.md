# Keryx Mining OS

A small, headless operating system for Keryx mining rigs with NVIDIA cards. Flash it to a USB stick, plug the rig into your router, scan the QR code on its screen with your phone, and the rig is mining. You watch it from your phone or any PC in your home network with **[Keryx Node Sentinel](https://github.com/neuralmarscore/keryx-node-sentinel)**.
*Unofficial community tool, in beta – feedback welcome.*

![Rig screen after the first start](docs/rig-screen.png)

## Why this OS

- **Made for Keryx:** the official [Keryx Labs miner](https://github.com/Keryx-Labs/keryx-miner) (or, if you prefer, the [Suprnova fork](https://github.com/ocminer/keryx-miner-supr)), Node Sentinel and the right NVIDIA driver, nothing else.
- **No keyboard needed:** the rig's screen shows its address and a QR code. Everything else happens in the browser on your phone.
- **Updates itself, like Sentinel:** miner, Sentinel and the OS tools update on their own, and a miner that does not start is rolled back automatically.
- **Safe by design:** only your public wallet address is ever asked for, never a seed phrase. The miner is checksum-verified, OS and Sentinel updates must carry the maintainer's signature, and Sentinel never runs as root. SSH is off until you turn it on. Details: [Security](#security).

## Features

- **Bootable USB image:** Ubuntu 24.04 base, about 600 MB to download, fits on any 8 GB stick. UEFI (also with Secure Boot) and legacy BIOS.
- **First start:** uses the full size of the stick, gives the rig its own name and keys, and installs Ubuntu's recommended NVIDIA driver. The rig restarts once by itself (5–15 minutes).
- **Setup in the browser:** a wizard in the Sentinel look, protected by a 6-digit setup code from the rig screen. Steps: wallet → node (pool, solo with a node in your network, or solo on this rig) → GPUs & storage → install with a live log.
- **Miner from its official release:** the official Keryx Labs `keryx-miner` by default, the Suprnova fork `keryx-miner-supr` as an option in the setup. Downloaded from the miner's own GitHub release and SHA-256 verified before it runs; not bundled or modified. The official miner's escrow key lives in its own folder that only the miner can read.
- **AI models on a second disk (optional):** the wizard can format a spare disk for the AI models. It asks first, and never touches the system stick or a disk in use.
- **Node Sentinel preinstalled** on port 8501, with your wallet and node filled in.
- **Automatic updates with rollback:** every 6 hours. If a new miner does not start, the rig goes back to the previous one and skips that version.
- **Miner profile:** where each miner comes from and how it is started lives in [`bin/miner-profile.json`](bin/miner-profile.json). It is part of the signed OS tools, so it can only change with a signed OS update, never on its own.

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
| Switch miner (official / Suprnova) | `sudo keryx-setup && sudo keryx-update install` |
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
| `/var/lib/keryx/miner-state` | the official miner's escrow key and state (only the miner user can read it) |
| `/etc/keryx/release-signing.pub` | the key OS updates must be signed with (never replaced by an update) |
| `/var/lib/keryx/logs` | logs, rotated daily |

## Known limitations (beta)

- Tested in a virtual PC (UEFI): boot, growing the stick, rig identity, rig screen, setup page and Sentinel work. **Not yet tested on real rigs:** the NVIDIA driver install at first start, formatting a second disk, legacy BIOS boot.
- Solo mode needs a `keryxd` node in your network or on the rig. The OS does not install the node yet, because there is no official Linux build.
- NVIDIA only (the Keryx miner is CUDA). AMD cards are not supported.
- The official miner (0.6.3 and newer) needs NVIDIA driver 595 or newer. If Ubuntu's recommended driver is older, `keryx-update` logs a warning; not tested on real rigs yet.
- Not tested yet with the real official miner on a GPU: the exact folder layout inside its zip and the stats API. The OS finds the `keryx-miner` binary in the zip by itself.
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
- `bin/miner-profile.json` – where each miner comes from and how it is started
- `bin/release-signing.pub` – public key of the release signing key
- `tools/sign-release.py` – signs a release on the maintainer's own computer
- `systemd/` – the services and the update timer
- `image/build-image.sh` – builds the USB image

## Building the image (maintainers)

`sudo bash image/build-image.sh <version>` on Ubuntu (needs `debootstrap gdisk dosfstools mtools xz-utils zerofree`). Node Sentinel is taken from its latest signed release (the build stops if the signature is missing or wrong). GitHub Actions (`.github/workflows/build-image.yml`) does it whenever a release is published and attaches the image to it. A test build without a release: Actions → Build Mining OS image → Run workflow.

## Releasing an update (maintainers)

Rigs with auto-update on check this repository's releases every 6 hours, but they only install a release that carries a **signed tools package**. The private signing key stays on the maintainer's computer, never on GitHub.

Once: `pip install cryptography`, then `python tools/sign-release.py keygen` (only Python is needed, git is optional). Keep the `.key` file and its password safe (and backed up), and put the printed `release-signing.pub` into `bin/` of this repository.

For every release:

1. Raise `VERSION` (e.g. `0.2.1`), push to `main`.
2. On GitHub create a **Release** with the tag `v0.2.1`. GitHub builds the USB image and attaches it.
3. On your computer: `python tools/sign-release.py sign v0.2.1` (uses your git checkout if there is one, otherwise downloads the tag from GitHub).
4. Upload the two files from `dist/` (`keryx-mining-os-tools-0.2.1.tar.gz` and `.sig`) to that release.

Until step 4 is done, rigs simply wait. A package that is not signed with the right key, is changed, or is older than what a rig has, is refused.

Node Sentinel releases are signed with the same key: after GitHub has attached the Sentinel ZIPs to a release (e.g. `v0.27.0`), run `python tools/sign-release.py sentinel v0.27.0` and upload the three files from `dist/sentinel-0.27.0/` to that Sentinel release. Rigs (and the Sentinel program's own "Update now") only install a Sentinel release once it is signed. Sign the Sentinel release before publishing an OS release, because the image build takes the latest signed Sentinel.

## Security

What a rig trusts, and why:

| What | Where from | How it is checked | Runs as |
|---|---|---|---|
| OS tools, services, miner profile | this repository's releases | Ed25519 signature with the maintainer's offline key (`/etc/keryx/release-signing.pub`), version must be newer | root |
| Miner | the miner's own GitHub release (Keryx Labs or Suprnova) | SHA-256 published with that release | user `keryx` |
| Node Sentinel | Sentinel's GitHub release | Ed25519 signature of its `SHA256SUMS` with the same offline key, version must be newer | user `keryx-dash` (cannot read the escrow key, never root) |

- The miner profile is never fetched on its own. Which miner, from which repository, with which arguments, only changes with a signed OS update.
- The setup page (port 80) runs as root and therefore never loads Sentinel code.
- Rigs that started on 0.1.0 had no signing key yet: they take the key from the first update (0.2.0) once, and from then on only accept signed updates.
- Found a problem? Please report it privately to `raran88` on Discord rather than in a public issue.

## Forking

Forks are welcome (GPL-3.0, see [License](#license)). Rigs only accept updates signed with the key in `/etc/keryx/release-signing.pub`, so a fork can never push updates to rigs running this OS, and this project's releases never reach rigs running a fork. To run your own fork with working updates:

1. `python tools/sign-release.py keygen` to make your own signing key, and put your `release-signing.pub` into `bin/`.
2. Change the repositories in `bin/miner-profile.json` (`sentinel`, `os`), `OS_REPO` in `bin/keryxos.py`, `GITHUB_REPO`/`SENTINEL_REPO` in `tools/sign-release.py` and `SENTINEL_REPO` in `image/build-image.sh`.
3. If you also fork Node Sentinel: put your public key into `RELEASE_KEY_PEM` in its `sentinel/signing.py`.
4. Sign your releases as described above. Without your own key, a fork builds and runs, but its rigs refuse every OS and Sentinel update.

## Credits

Idea: **rocknrollfella** · built by **RaRan88** with Claude · miners: [keryx-miner](https://github.com/Keryx-Labs/keryx-miner) by Keryx Labs (default) and [keryx-miner-supr](https://github.com/ocminer/keryx-miner-supr) by ocminer / Suprnova (optional). Each miner has its own license; this OS only downloads and starts their official releases.

Feedback and bugs: [Issues](../../issues) · Discord: `raran88`

## License

GNU GPL v3 – Copyright (c) 2026 RaRan88. See the `LICENSE` file. You may use, change and share this OS, also commercially, as long as your changed version stays open source under the GPL and keeps this copyright notice.

Node Sentinel, which the image includes, is under the MIT License (see its own repository).
