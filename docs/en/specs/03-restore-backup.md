---
icon: lucide/rotate-ccw
status: Implemented
---

# Spec: Restore Backup (Screen 3 of 3)

## Overview

Screen to restore a previously created backup. The user selects a backup from the list, confirms the restoration, and the app replaces the original world files with the backup.

## Functional Requirements

### RF-01: Access restore backup screen

- **Given** the user is on the worlds list (`WorldList`)
- **When** they click on "View backups" (or similar) on a world
- **Then** navigate to `ListBackups` screen filtered for that world

### RF-02: List backups for a world

- **Given** the `ListBackups` screen opens for a specific world
- **When** it loads
- **Then** it must call `cmd_list_backups(world_folder_name, account_id)`
- **And** display backups list ordered by date (most recent first)
- **And** each backup shows: timestamp, path, world version

### RF-03: Restore selected backup

- **Given** the backups list is visible
- **When** the user clicks "Restore" on a backup
- **Then** it must show confirmation modal ("This will replace the current world. Continue?")
- **And** on confirm, calls `cmd_restore_backup(backup_path, world_folder_name, account_id)`
- **And** display loading during the operation
- **And** on success: toast "Backup restored successfully" + option to return to worlds list
- **And** on error: toast with message + "Try again" button

### RF-04: Validations before restoring

- **Given** the backup no longer exists on disk
- **When** trying to restore
- **Then** error: "Backup not found"

- **Given** the original world no longer exists
- **When** trying to restore
- **Then** error: "Original world not found"

- **Given** no write permission on the world
- **When** trying to restore
- **Then** error: "No permission to restore to world directory"

### RF-05: Loading and feedback states

- Loading spinner + "Restoring backup..." (disable buttons)
- Success/error toast with `role="alert"`
- Accessible confirmation modal (focus trap, Escape closes)

### RF-06: Accessibility

- List keyboard navigable
- "Restore" button with descriptive `aria-label`
- Confirmation modal with `role="dialog"`, `aria-modal="true"`
- Toast with `role="alert"`, `aria-live="assertive"`

## IPC Contract (already implemented on the backend)

``` typescript
// List backups
interface BackupSummaryDto {
  backup_path: string;
  timestamp: string; // ISO 8601
  world_folder_name: string;
  world_version: [number, number, number, number, number];
}

// invoke('cmd_list_backups', { world_folder_name: string, account_id: string | null })
// -> Promise<BackupSummaryDto[]>

// Restore backup
interface RestoreBackupResponseDto {
  success: boolean;
  message: string;
}

// invoke('cmd_restore_backup', {
//   backup_path: string,
//   world_folder_name: string,
//   account_id: string | null
// })
// -> Promise<RestoreBackupResponseDto>
```

## UI/UX

### Layout - Backups List

``` mermaid
flowchart TB
    subgraph Page["Backups: World X"]
        Header["← Back    Backups: World X"]

        subgraph Card1["Card — Backup"]
            B1["2026-09-11 14:30:00<br/>Version: 1.21.120.0<br/>[Restore]"]
        end

        subgraph Card2["Card — Backup"]
            B2["2026-09-10 08:15:00<br/>Version: 1.21.110.2<br/>[Restore]"]
        end
    end

    Page --> Header
    Page --> Card1
    Page --> Card2
```

### Confirmation Modal

``` mermaid
flowchart TB
    subgraph Modal["Confirm Restore"]
        Warning["⚠️ Confirm Restore"]
        Msg["This will replace ALL files<br/>of the world 'My Survival World'<br/>with the backup of 2026-09-11 14:30:00."]
        Irreversible["This action CANNOT be undone."]
        Actions["[Cancel]      [Restore]"]
    end

    Modal --> Warning
    Modal --> Msg
    Modal --> Irreversible
    Modal --> Actions
```

## Acceptance Criteria

1. From worlds list, access backups of a world → list loads
2. Backups ordered by date (most recent first)
3. Click restore → confirmation modal → confirm → loading → success
4. I/O error → toast with clear message + retry
5. Cancel modal → returns to list without restoring
6. Keyboard navigation + screen readers work
7. `bun test` + `cargo test` pass

## Out of Scope

- Preview backup before restoring
- Partial restore (select files)
- Automatic backup before restoring (snapshot)
- Restore scheduling
