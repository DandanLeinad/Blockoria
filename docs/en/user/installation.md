---
icon: lucide/download
---

# Installation

> Guide for end users: how to get and run Blockoria for the first time.

!!! warning "Project in development"

    Blockoria **does not yet have published releases/binaries** (`.msi`, `.exe`, `.zip`).
    It is in active development — to use it, build and run locally (see below).
    No releases on GitHub yet; ignore any download links for now.

## Requirements

- Windows 10 (version 1903 or later) or Windows 11
- Minecraft Bedrock Edition installed (from Microsoft Store)
- At least one world created in Minecraft
- **Rust toolchain** (stable) + **Bun** — see [Development setup (pt-BR)](https://dandanleinad.github.io/Blockoria/development/testing.md#frontend-typescript)

## How to run (development)

``` bash
# 1. Clone the repository
git clone https://github.com/DandanLeinad/blockoria.git
cd blockoria

# 2. Install frontend dependencies
cd app && bun install && cd ..

# 3. Run in development mode (compiles Rust + starts Vite dev server + opens Tauri window)
cargo tauri dev
```

> The `cargo tauri dev` command compiles the Rust backend, starts the Vite dev server (port 1420), and opens the Tauri window with hot-reload on the frontend.

## Production build (generates binaries)

``` bash
# Generates .msi / .exe installer in src-tauri/target/release/bundle/
cargo tauri build
```

> Production build generates `.msi` installer (Windows) in `src-tauri/target/release/bundle/msi/`.
> **No releases published yet** — run `cargo tauri build` locally if you want to test the installer.

## First run

1. Open Blockoria (via `cargo tauri dev` or generated `.msi` installer)
2. On the home screen, the world list loads automatically
3. If no worlds appear:
4. Verify Minecraft Bedrock is installed
5. Check that worlds exist in the game
6. Click **Refresh** (circular arrow icon) in the top right

## Where files are stored (during development)

<!-- markdownlint-disable MD028 -->

> **Currently (development):** the app runs via `cargo tauri dev` and stores data at:
> `C:\Users\<your_user>\AppData\Roaming\Blockoria\` (or `%APPDATA%\Blockoria\`)
>
> - `config.toml` — configuration (theme, etc.)
> - `backups/` — world backups

> **Executable (dev `cargo tauri dev`):** `src-tauri/target/debug/blockoria-tauri.exe`

> **Future (MSI installer):** installed executable goes to `%LOCALAPPDATA%\Programs\Blockoria\` (Tauri/MSI default).
> Config and backups **always** go to `%APPDATA%\Blockoria\` (Roaming), regardless of how the app was installed.

<!-- markdownlint-enable MD028 -->

## Uninstall

Use "Add or remove programs" in Windows and search for "Blockoria". Uninstall **does not remove** your backups or config — they remain in `%APPDATA%\Blockoria\`.

---

**Next:** [Backup and restore](backup-and-restore.md) — create, list, restore, delete, open folder.
