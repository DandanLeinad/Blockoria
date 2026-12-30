---
icon: lucide/database-backup
hide:
  - toc
  - navigation
---

# Blockoria

> Backup manager for **Minecraft Bedrock Edition** worlds on Windows 10/11.
> Native GUI, versioned backups, direct restore.

!!! warning "Legal Notice"
    **NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.**
    This is an independent open-source project, developed as hobby/study.

!!! warning "Early Development — Restore Risk"
    Blockoria is in active development. **Restore overwrites world files** without creating a safety copy first and **does not remove new files** that exist in the destination. Make your own manual backups before restoring.

## What it does

- **Lists worlds** automatically detected in `%APPDATA%\Minecraft Bedrock\`
- **Creates versioned backups** with timestamp (per-world folder + date/time)
- **Restores** by copying backup files over the world folder (overwrites)
- **Deletes** old backups
- **Opens backup folder** in Explorer
- **Theme** light/dark/system, persisted

## First steps

- [Installation](user/installation.md) — download, requirements, first run
- [Backup and restore](user/backup-and-restore.md) — create, list, restore, delete, open folder

Developer documentation (architecture, specs, ADRs) is available only in Portuguese.

---

**License:** AGPL-3.0-or-later — [Code on GitHub](https://github.com/DandanLeinad/blockoria)

**Maintainer:** Daniel Silva — [danielcontato.dev@gmail.com](mailto:danielcontato.dev@gmail.com)
