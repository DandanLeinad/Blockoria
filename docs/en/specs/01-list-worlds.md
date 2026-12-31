---
icon: lucide/list
status: Implemented
---

# Spec: List Worlds (Screen 1 of 3)

## Overview

Blockoria's main screen. Lists all Minecraft Bedrock Edition worlds detected in the default directories (per-Xbox account and Shared), displaying level name, version, icon, and whether it is a shared world.

## Functional Requirements

### RF-01: Load world list on app open

- **Given** the app starts
- **When** the `WorldList` component mounts
- **Then** it must call `cmd_list_worlds` via IPC
- **And** show loading while loading
- **And** render the list with returned data

### RF-02: Display data for each world

For each world, show:

- `folder_name` (folder name)
- `level_name` (level name in the game)
- `version` (array [major, minor, patch, build, revision])
- `is_shared` ("Shared" badge or Xbox account)
- `account_id` (if not shared)
- `icon_path` (world image, if it exists)

### RF-03: Error states

- **Given** `cmd_list_worlds` fails (I/O, permission, invalid path)
- **When** error is returned
- **Then** show friendly message + "Try again" button
- **And** log error to console

### RF-04: Empty list

- **Given** no worlds found
- **Then** show empty state: "No worlds found" + help (where to look)

### RF-05: Accessibility

- Keyboard navigable list (Tab/Enter)
- `role="list"` + `role="listitem"`
- `aria-label` on container
- Images with descriptive `alt`

## IPC Contract (already implemented on the backend)

``` typescript
// Tauri command
interface WorldSummaryDto {
  folder_name: string;
  level_name: string;
  version: [number, number, number, number, number];
  is_shared: boolean;
  account_id: string | null;
  icon_path: string | null;
}

// invoke('cmd_list_worlds') -> Promise<WorldSummaryDto[]>
```

## UI/UX

### Layout

``` mermaid
flowchart TB
    subgraph App["Blockoria"]
        Loading["[🔄] Loading...<br/>(loading)"]

        subgraph WorldList["Worlds List"]
            subgraph Card1["Card — World"]
                W1["📁 My Survival World<br/>Version: 1.21.120.0<br/>[Shared]"]
            end

            subgraph Card2["Card — World"]
                W2["📁 Creative World<br/>Version: 1.20.80.1<br/>Account: abc123..."]
            end
        end
    end

    App --> Loading
    App --> WorldList
    WorldList --> Card1
    WorldList --> Card2
```

### Suggested Components

- `WorldList` — container, fetch, states
- `WorldCard` — renders one world
- `WorldIcon` — image with fallback
- `EmptyState` — empty list
- `ErrorState` — error + retry

## Acceptance Criteria

1. App opens → shows loading → lists real worlds from `%APPDATA%\Minecraft Bedrock\`
2. Shared and per-account worlds appear correctly
3. Icon loads if `icon_path` exists
4. I/O error → toast/alert + retry works
5. Empty list → informative empty state
6. Keyboard navigation works
7. `bun test` + `cargo test` pass

## Out of Scope (next specs)

- Create backup (spec 02)
- Restore backup (spec 03)
- Delete backup (spec 04)
- Filters/sorting
- World details (modal)
