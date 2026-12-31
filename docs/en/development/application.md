---
icon: lucide/layers
---

# Application (`blockoria-application`)

Application layer with use cases and ports (traits). Contains orchestrated business logic, without infrastructure dependencies.

## Ports (Traits)

> All methods return `Result<...>` = `std::result::Result<T, ApplicationError>` — the application layer error taxonomy (spec 07). Exception: `FeatureFlags::is_enabled` is **infallible** (flag without override resolves to code default — spec 08).

### `WorldRepository`

- `list_all()` — Returns all known worlds
- `find_by_folder_name(folder_name)` — Searches world by folder name across all locations (accounts + Shared). **Does not receive `location`** — the implementation scans all accounts + Shared and returns the first occurrence.

### `BackupRepository`

- `save()` — Persists a backup (reserved for future use)
- `list_by_world(location)` — Lists backups for a world by `WorldLocation`
- `delete(path)` — Removes a backup by path (idempotent)

### `FeatureFlags`

- `is_enabled(flag: Flag)` — Resolves the release flag (infallible: no override → code default)

The `Flag` enum starts empty (spec 08): each flag is introduced by the spec of the feature it hides (spec 09 adds `OrphanRestore`). `name()` and `default_enabled()` are **exhaustive matches without wildcard** — creating a variant without mapping it, or graduating a flag, is a compile error that lists each touch point. Defaults live in code; override only in debug (`BLOCKORIA_FLAGS`, removed from release compilation); refusal gate in the command, never just UI. Details and lifecycle: ADR-0002 and spec 08.

## Error Taxonomy (`ApplicationError`)

Spec 07 (RF-01): honest categories instead of validation variants reused for everything.

| Category                             | When                                      | Typical origin                                    |
| ------------------------------------ | ----------------------------------------- | ------------------------------------------------- |
| `NotFound { what: World \| Backup }` | Searched aggregate does not exist         | use cases (`restore_backup`, `cmd_create_backup`) |
| `Validation(#[from] DomainError)`    | Domain rule violated                      | value objects                                     |
| `Storage(#[from] io::Error)`         | Real I/O failure (permission, disk, path) | repositories, `copy_dir_all`                      |
| `Config(String)`                     | Read/write/serialize `config.toml`        | `Config::load`/`save`                             |

`Display` is technical (English, for logging): `not found: backup`, `validation: ...`, `storage: ...`, `config: ...`. The human PT-BR message is the frontend's responsibility (map by IPC `code`).

## Use Cases (5)

| Use Case           | Description                                                    | Tests |
| ------------------ | -------------------------------------------------------------- | ----- |
| `create_backup`    | Creates backup of a world copying files                        | 5     |
| `list_worlds`      | Lists all known worlds                                         | 2     |
| `list_backups`     | Lists backups filtering by world + account via `WorldLocation` | 4     |
| `restore_backup`   | Restores world from backup                                     | 3     |
| `delete_backup`    | Removes backup by path                                         | 1     |
| `error` (taxonomy) | `ApplicationError`: categories, `From`, `Display`              | 6     |

Total: 21 tests

## Utilities

- `util::copy_dir_all` — Recursive directory copy (used by create_backup and restore_backup); returns `io::Error` (becomes `Storage` via `#[from]`)

## Tests

| Metric     | Value          |
| ---------- | -------------- |
| Unit tests | 21             |
| **Total**  | **21 passing** |

``` bash
cargo test -p blockoria-application
```

## Structure

``` text
crates/blockoria-application/
├── Cargo.toml
└── src/
    ├── lib.rs              # Public re-exports
    ├── error.rs            # Result<T> = Result<T, ApplicationError> + taxonomy (spec 07)
    ├── ports/
    │   ├── mod.rs
    │   ├── world_repository.rs
    │   ├── backup_repository.rs
    │   └── feature_flags.rs     # FeatureFlags + Flag (spec 08)
    ├── use_cases/
    │   ├── mod.rs
    │   ├── create_backup.rs
    │   ├── list_worlds.rs
    │   ├── list_backups.rs
    │   ├── restore_backup.rs
    │   └── delete_backup.rs
    └── util.rs             # copy_dir_all
```

## Architecture

``` mermaid
flowchart TD
    subgraph App["Application Layer<br/>blockoria-application"]
        ports["ports/ <br/>Traits (interfaces)"]
        use_cases["use_cases/ <br/>Business logic"]
        util["util/ <br/>Shared utilities"]
    end

    subgraph Domain["Domain Layer<br/>blockoria-domain"]
    end

    App -->|depends on| Domain
```

The application layer **does not depend on infrastructure** (filesystem, network, etc.). Everything external is accessed via ports (traits) implemented by the infrastructure layer.

## Use Case Details

### `create_backup`

Creates a new backup of a Minecraft Bedrock world.

- **Input**: `World` aggregate + `backup_root` path
- **Process**: Generates timestamp → creates sanitized directory → recursively copies all files
- **Output**: `Backup` aggregate with path, timestamp, version, folder_name, account_id
- **Errors**: `Storage` (I/O: create directory, copy files), `Validation` (invalid backup path)

### `list_worlds`

Lists all known worlds in the repository.

- **Input**: `&dyn WorldRepository`
- **Output**: `Vec<World>`
- **Errors**: Propagates `ApplicationError` from repository

### `list_backups`

Lists backups filtering by world + account via `WorldLocation`.

- **Input**: `folder_name: &WorldFolderName`, `location: &WorldLocation`, `&dyn BackupRepository`
- **Output**: `Vec<Backup>` ordered by descending timestamp (most recent first)
- **Errors**: Propagates `ApplicationError` from repository

### `restore_backup`

Restores a world from a specific backup.

- **Input**: `backup_path`, `folder_name`, `location`, `&dyn BackupRepository`, `&dyn WorldRepository`
- **Process**: Verifies backup belongs to world/account → gets world path → copies backup files to world (overwrite)
- **Output**: `()`
- **Errors**: `NotFound { what: Backup }` (backup doesn't belong to world/account), `NotFound { what: World }` (world doesn't exist), `Storage` (copy failure), `Validation` (invalid VO)

### `delete_backup`

Removes a backup by path.

- **Input**: `backup_path`, `&dyn BackupRepository`
- **Process**: `fs::remove_dir_all` (idempotent — OK if doesn't exist)
- **Output**: `()`
- **Errors**: `Storage` for I/O failures, `Validation` for invalid `BackupPath`

## Integration with Tauri (Commands)

Tauri commands in `src-tauri/src/lib.rs` call these use cases directly:

| Command               | Use Case                     | Parameters                                                |
| --------------------- | ---------------------------- | --------------------------------------------------------- |
| `cmd_list_worlds`     | `list_worlds`                | `state: State<AppState>`                                  |
| `cmd_create_backup`   | `create_backup`              | `world_folder_name`, `account_id`, `state`                |
| `cmd_list_backups`    | `list_backups`               | `world_folder_name`, `account_id`, `state`                |
| `cmd_restore_backup`  | `restore_backup`             | `backup_path`, `world_folder_name`, `account_id`, `state` |
| `cmd_delete_backup`   | `delete_backup`              | `backup_path`, `state`                                    |
| `cmd_get_backup_root` | — (direct config access)     | `state`                                                   |
| `cmd_get_config`      | — (direct config access)     | `state`                                                   |
| `cmd_save_config`     | — (direct config access)     | `theme`, `state`                                          |
| `cmd_feature_flags`   | — (flag resolution, spec 08) | `state`                                                   |

<!-- markdownlint-disable MD028 -->

> **Note**: Commands `cmd_get_config`, `cmd_save_config` (access `Config` in `AppState`) and `cmd_feature_flags` (resolve `Flag::ALL`) do not go through use cases — configuration and flags are infrastructure/adapter concerns, not business rules.

> **IPC Errors**: commands serialize `ApplicationError` as object `{ "code", "message" }` (`CommandError`, spec 07 RF-03) — codes `not_found|validation|storage|config|unknown`, mapping 1:1 to categories. Frontend translates `code` to PT-BR (see [`frontend.md`](frontend.md)).
