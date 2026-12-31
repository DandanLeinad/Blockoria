---
icon: lucide/hard-drive
status: Implemented
---

# Spec: Create Backup (Screen 2 of 3)

## Overview

Screen to create a backup of a selected world. The user chooses a world from the list, confirms the action, and the app creates a versioned backup with a timestamp in the configured directory.

## Functional Requirements

### RF-01: Access create backup screen

- **Given** the user is on the worlds list (`WorldList`)
- **When** they click on a world (or the "Create backup" button on the card)
- **Then** navigate to the `CreateBackup` screen with the world pre-selected

### RF-02: Confirm backup creation

- **Given** the `CreateBackup` screen opens with a world selected
- **When** the user clicks "Create backup"
- **Then** it must call `cmd_create_backup(world_folder_name, account_id)`
- **And** show loading during the operation
- **And** on success: show toast "Backup created successfully" + backup path
- **And** on error: show friendly message + "Try again" button

### RF-03: Validations before creating

- **Given** the world no longer exists on disk
- **When** trying to create a backup
- **Then** error: "World not found" (must not crash)

- **Given** the backup directory has no write permission
- **When** trying to create a backup
- **Then** error: "No permission to write to backup directory"

- **Given** the disk is full
- **When** trying to create a backup
- **Then** error: "Insufficient disk space"

### RF-04: Visual feedback during operation

- Loading spinner + "Creating backup..." (disable button)
- Optional progress if backup is large (future)
- Success toast with timestamp and location

### RF-05: Post-success navigation

- **Given** backup created successfully
- **When** user clicks "View backups" (or similar)
- **Then** navigate to `ListBackups` screen filtered for that world

### RF-06: Accessibility

- "Create backup" button with descriptive `aria-label`
- Loading with `aria-live="polite"`
- Toast with `role="alert"`
- Keyboard navigation functional

## IPC Contract (already implemented on the backend)

``` typescript
// Tauri command
interface CreateBackupResponseDto {
  backup_path: string;
  timestamp: string;        // ISO 8601
  world_folder_name: string;
}

// invoke('cmd_create_backup', { world_folder_name: string, account_id: string | null })
// -> Promise<CreateBackupResponseDto>
```

## UI/UX

### Layout (Modal or Page)

``` mermaid
flowchart TB
    subgraph Page["Create Backup"]
        Header["← Back          Create Backup"]

        subgraph Info["World Information"]
            World["World: My Survival World<br/>Type: Shared<br/>Version: 1.21.120.0"]
        end

        subgraph Dest["Backup Destination"]
            Path["Backup will be saved at:<br/>%APPDATA%\\Blockoria\\backups\\<br/>My Survival World\\<br/>2026-09-11T14-30-00Z\\"]
        end

        Actions["[Cancel]      [Create Backup]"]
    end

    Page --> Header
    Page --> Info
    Page --> Dest
    Page --> Actions
    Info --> World
    Dest --> Path
```

> **Note**: The base path (`%APPDATA%\Blockoria\backups`) now comes from the backend via `cmd_get_backup_root`, respecting the user's `config.toml`. The timestamp is generated on the frontend (preview) and on the backend (real).

### States

1. **Initial** — shows world info + backup destination
2. **Loading** — spinner, button disabled
3. **Success** — green toast + "View backups" button + "Create another"
4. **Error** — red toast + message + "Try again"

## Acceptance Criteria

1. From worlds list, click world → opens CreateBackup pre-filled
2. Create backup → loading → success with informative toast
3. I/O error → toast with clear message + retry works
4. Non-existent world → error "World not found"
5. Keyboard navigation + screen readers work
6. `bun test` + `cargo test` pass

## Out of Scope

- Automatic backup scheduling
- Compression/encryption of backup
- Incremental/differential backup
- Push notification
