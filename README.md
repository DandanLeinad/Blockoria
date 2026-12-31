<!-- markdownlint-disable-file MD033 MD041 -->
<div align="center">

# Blockoria

**Back up and restore your Minecraft Bedrock worlds on Windows.**

**English** · [Português](README.pt-BR.md) · [Documentation (en)](https://dandanleinad.github.io/Blockoria/en/)

[![CI](https://github.com/DandanLeinad/Blockoria/actions/workflows/ci.yml/badge.svg)](https://github.com/DandanLeinad/Blockoria/actions/workflows/ci.yml)
[![License: AGPL-3.0-or-later](https://img.shields.io/badge/license-AGPL--3.0--or--later-blue)](LICENSE)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078d6)

</div>

> [!CAUTION]
> NOT AN OFFICIAL MINECRAFT PRODUCT - NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT

![Blockoria world list](docs/assets/screenshots/worlds.png)

> [!WARNING]
> Blockoria is in early development. Restoring **overwrites** world files and does not create a safety copy first.
> Close Minecraft and copy your world folder somewhere else before restoring.

## Features

- Finds your worlds, from Microsoft accounts and the shared folder
- Creates timestamped backups
- Lists, restores and deletes backups
- Light, dark and system themes

The app interface is currently in **Brazilian Portuguese only**.

## How it works

A backup is a plain copy of the world folder, with no compression. Restoring copies those files back over the world. Files created after the backup are not removed.

## Getting started

There is no installer yet, so you need to build from source.

**Requirements:** Windows 10/11, [Rust](https://rustup.rs) (stable), [Bun](https://bun.sh),
[Tauri prerequisites](https://tauri.app/start/prerequisites/) and the Tauri CLI (`cargo install tauri-cli`).

```powershell
git clone https://github.com/DandanLeinad/Blockoria.git
cd Blockoria
bun install --cwd app
cargo tauri dev
```

## Where your files are

| What              | Folder                               |
| ----------------- | ------------------------------------ |
| Minecraft worlds  | `%APPDATA%\Minecraft Bedrock\Users\` |
| Blockoria backups | `%APPDATA%\Blockoria\backups\`       |

## For developers

Rust core in layers (domain, application, infrastructure), with Tauri 2 and React on top.

```text
app/         React + TypeScript interface
src-tauri/   Tauri commands
crates/      domain, application, infrastructure
docs/        documentation, specs and ADRs
tests/       BDD scenarios (Gherkin)
```

```powershell
cargo test --workspace     # backend
bun run --cwd app test     # frontend
```

More in the [documentation (en)](https://dandanleinad.github.io/Blockoria/en/) and the [changelog](CHANGELOG.md).

## License

[AGPL-3.0-or-later](LICENSE).

> [!CAUTION]
> NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT
