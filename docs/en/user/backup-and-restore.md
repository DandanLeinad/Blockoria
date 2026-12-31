---
icon: lucide/hard-drive
---

# Backup and restore

> Guide for end users: how to create, list, restore, and delete world backups.

## Overview

Blockoria creates **versioned backups**: each backup is a complete copy of the world folder in its own timestamped directory. Disk structure:

``` text
%APPDATA%\Blockoria\backups\
  <account_id or "Shared">\
    <folder_name_of_world>_\
      2025-01-15T14-30-00Z\
        level.dat
        levelname.txt
        world_icon.jpeg
        db\ ...
      2025-01-16T09-15-00Z\
        ...
```

## Create backup

1. On the home screen (**Worlds**), locate the desired world
2. Click **Create backup** (`+` icon on the world card)
3. Review the world, type (Account/Shared), and version
4. The backup path is shown — click **Create Backup**
5. Wait for completion; on success you see:
6. Backup folder (clickable to open in Explorer)
7. Formatted date/time
8. Buttons: **View backups** / **Create another**

!!! note "Backup is a full copy"

Each backup copies **all files** from the world folder (`level.dat`, `db/`, `world_icon.jpeg`, etc.). Old backups are never modified or auto-removed.

## List backups

1. On the backup screen (after creating) or by clicking **View backups** on the world card
2. List shows cards sorted by date (newest first)
3. Each card displays:
4. World icon (or placeholder)
5. Formatted date/time (en-US)
6. World version at backup time
7. **Open folder** button (external link icon) — opens in Explorer
8. **Restore** button (circular arrow icon)
9. **Delete** button (trash icon)

## Restore backup

!!! danger "Restore overwrites"

Restore **copies backup files over the current world files**. - **Does not create a safety copy** of current state before restoring - **Does not remove new files** that exist in the world folder but not in the backup - Action **cannot be undone** by Blockoria

Flow:

1. In the backup list, click **Restore** on the desired backup
2. Read the confirmation modal:
3. Shows world name and backup date
4. Warning: "This action **CANNOT** be undone"
5. Confirm by clicking **Restore** (red button)
6. Wait; on success, toast "Backup restored successfully!" appears and screen closes

## Delete backup

1. In the backup list, click the **trash** icon on the backup card
2. Confirm in modal: "Are you sure you want to delete the backup from [date]?"
3. Confirm with **Delete** (red button)
4. Backup disappears from list and toast "Backup deleted successfully!" appears

!!! note "Deletion is permanent"

Deleted backups **do not go to Windows Recycle Bin** and cannot be recovered by Blockoria.

## Open backup folder

- In the backup list, click the **external link** icon (arrow out of box) on the card corner
- Opens Windows Explorer directly in that backup folder (`.../backups/<account>/<world>_<timestamp>/`)
- Useful for manual file copying or inspection

## Theme (light/dark/system)

1. In the side menu, click **Settings** (gear icon)
2. Under **Theme**, choose:
3. **Light** — always light
4. **Dark** — always dark
5. **System** — follows Windows setting
6. Change is immediate and saved automatically to `%APPDATA%\Blockoria\config.toml`

## Where backups are stored

Default: `%APPDATA%\Blockoria\backups\`

Structure by account/world:

``` text
backups\
  123456789012345678\          ← Microsoft account ID (or "Shared")
    aaaaaaaaaaa_\
      2025-01-15T14-30-00Z\    ← ISO 8601 timestamp (UTC)
        level.dat
        levelname.txt
        world_icon.jpeg
        db\
```

The exact path is shown on the **Create backup** screen before confirming.

---

**Previous:** [Installation](installation.md) | **Next:** [Troubleshooting](troubleshooting.md)
