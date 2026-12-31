---
icon: lucide/alert-triangle
---

# Troubleshooting

> Solutions for common errors when using Blockoria.

## "Error loading worlds"

| Cause                           | Solution                                 |
| ------------------------------- | ---------------------------------------- |
| Minecraft Bedrock not installed | Install from Microsoft Store             |
| No worlds created               | Create a world in the game and try again |
| AppData path changed            | Rare; reinstall Minecraft                |
| Permission denied               | Run as administrator (last resort)       |

**Action:** Click **Retry** (button on error screen) after fixing.

---

## "World not found" when creating backup

The world may have been:

- Moved or renamed outside Blockoria
- Deleted in Minecraft
- Corrupted (folder exists but `level.dat` missing)

**Action:** Verify the world still exists in Minecraft. Click **Refresh** on the main screen.

---

## "Permission denied writing to backup directory"

Blockoria writes to `%APPDATA%\Blockoria\backups\`. Common causes:

- Antivirus blocking writes
- `%APPDATA%` folder with restricted permissions
- Disk full

**Solutions:**

1. Add exception in antivirus for `%APPDATA%\Blockoria\`
2. Check disk space: `Win+R` → `cleanmgr`
3. Try running as administrator (last resort)

---

## "Insufficient disk space"

Each backup copies the entire world folder (can be hundreds of MB).
**Solutions:**

- Delete old backups on the **Backups** screen
- Free up space on the drive where `%APPDATA%` lives
- Move backup folder (not natively supported; edit `config.toml` manually)

---

## Restore didn't return to expected state

Remember: **restore overwrites files**, does not replace the entire folder.

- **New files** created after the backup **remain** in the world folder
- **Modified files** revert to backup version
- **Deleted files** after the backup **do not come back** (backup doesn't delete anything)

!!! warning "Make a manual backup before restoring"

Copy the world folder (`%APPDATA%\Minecraft Bedrock\Users\<id>\games\com.mojang\minecraftWorlds\<folder>`) to another location before restoring.

---

## White screen / app won't open

1. Restart PC
2. Reinstall Blockoria (uninstall via Windows and install latest `.msi`)
3. If persists, open a [GitHub issue](https://github.com/DandanLeinad/blockoria/issues/new?template=bug_report.md) with:
4. Windows version (`Win+R` → `winver`)
5. Blockoria version (footer of Settings screen)
6. Error screenshot (if any)

---

## Backups not showing in list

- Verify you're on the correct account (Account vs Shared)
- Click **Refresh** (circular arrow icon) on the backups screen
- Check that `backups/` folder exists at `%APPDATA%\Blockoria\`

---

## Theme doesn't change / won't save

- Verify `%APPDATA%\Blockoria\config.toml` is writable
- Try toggling: Light → Dark → System → Light
- Restart the app

---

## "World version" shows zeros `[0, 0, 0, 0, 0]`

The NBT parser couldn't read `level.dat` (corrupted or unexpected format).

- Does the world work in Minecraft? If yes, display only.
- If world won't open in-game, it may be corrupted.

---

## Error not listed here

1. Copy the full error message (click "Retry" to see details)
2. Open a [GitHub issue](https://github.com/DandanLeinad/blockoria/issues/new?template=bug_report.md) with:
3. Error message
4. What you were doing when it happened
5. Windows and Blockoria versions
6. If possible, attach the world's `level.dat` (no personal data)

---

**Previous:** [Backup and restore](backup-and-restore.md) | **Home:** [Installation](installation.md)
