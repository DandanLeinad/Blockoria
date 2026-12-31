---
icon: lucide/trash-2
status: Implemented
---

# Spec: Delete Backup (Screen 4 of 3 - Extra Operation)

## Overview

Operation to delete a specific backup. Unlike the other screens, this is a simple destructive action that can be done directly on the backups list (button per item) or via confirmation modal.

## Functional Requirements

### RF-01: Delete backup from list

- **Given** the backups list (`ListBackups`) is visible
- **When** the user clicks the delete icon/button (🗑️) on a backup
- **Then** it must show confirmation modal ("Are you sure? This action cannot be undone.")
- **And** on confirm, calls `cmd_delete_backup(backup_path)`
- **And** show loading during the operation
- **And** on success: remove item from list + toast "Backup deleted successfully"
- **And** on error: toast with message + item remains on the list

### RF-02: Validations

- **Given** the backup no longer exists on disk
- **When** trying to delete
- **Then** error: "Backup not found" (idempotent — OK if it already doesn't exist)

- **Given** no delete permission
- **When** trying to delete
- **Then** error: "No permission to delete this backup"

### RF-03: Visual feedback

- Delete button with 🗑️ icon + `aria-label="Delete backup of {timestamp}"`
- Loading on button during deletion (disable)
- Success/error toast
- List updates automatically (remove item)

### RF-04: Accessibility

- Delete button keyboard navigable
- Confirmation modal with focus trap
- Toast with `role="alert"`

## IPC Contract (already implemented on the backend)

``` typescript
// Delete backup
interface DeleteBackupResponseDto {
  success: boolean;
  message: string;
}

// invoke('cmd_delete_backup', { backup_path: string })
// -> Promise<DeleteBackupResponseDto>
```

## UI/UX

### On backups list (button per item)

``` mermaid
flowchart TB
    subgraph Item["Backup Item"]
        Info["2026-09-11 14:30:00<br/>Version: 1.21.120.0"]
        Actions["[Restore]    [🗑️]"]
    end

    Item --> Info
    Item --> Actions
```

### Confirmation Modal

``` mermaid
flowchart TB
    subgraph Modal["Confirm Deletion"]
        Warning["🗑️ Confirm Deletion"]
        Msg["Are you sure you want to delete<br/>the backup of 2026-09-11 14:30:00?"]
        Irreversible["This action CANNOT be undone."]
        Actions["[Cancel]      [Delete]"]
    end

    Modal --> Warning
    Modal --> Msg
    Modal --> Irreversible
    Modal --> Actions
```

## Acceptance Criteria

1. On backups list, delete button per item
2. Click delete → confirmation modal → confirm → loading → item removed + toast
3. Cancel modal → nothing happens
4. Error → toast + item remains
5. Empty list after deleting last → empty state
6. `bun test` + `cargo test` pass

## Out of Scope

- Delete multiple backups at once (batch)
- Trash/recover deleted backup
- Automatic retention policy
