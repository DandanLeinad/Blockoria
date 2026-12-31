---
icon: lucide/database
---

# Domain (`blockoria-domain`)

Pure domain layer, no external dependencies.

## Value Objects (9)

| VO                | Description                                      | Tests |
| ----------------- | ------------------------------------------------ | ----- |
| `WorldFolderName` | World folder name (12 chars + `=`)               | 7     |
| `LevelName`       | World display name                               | 4     |
| `WorldPath`       | World path (FS: exists + is_dir)                 | 5     |
| `AccountId`       | Microsoft account ID                             | 4     |
| `WorldVersion`    | World version `[u16; 5]` ≥ 0                     | 4     |
| `WorldIconPath`   | Icon path (`world_icon.jpeg`)                    | 6     |
| `BackupTimestamp` | UTC timestamp of backup                          | 6     |
| `BackupPath`      | Backup directory path                            | 5     |
| `WorldLocation`   | World location: `Account(AccountId)` \| `Shared` | 11    |

## Relevant Methods / Traits

- `BackupTimestamp::from_filename_safe()` — Parses timestamp from directory name (`YYYY-MM-DDTHH-MM-SSZ`)
- `BackupTimestamp: Ord` — Ordering to list most recent backups first
- `WorldVersion: Default` — Default version `[0,0,0,0,0]`
- `AccountId: Hash` — For use as key in `HashMap`

> The automatic conversion `From<io::Error> for DomainError` was **removed** (spec 07, RF-02): `DomainError` is now purely validation. I/O errors live in the application layer, as `ApplicationError::Storage`.

## Entities / Aggregates

| Entity   | Type           | Description                                                                             |
| -------- | -------------- | --------------------------------------------------------------------------------------- |
| `World`  | Aggregate Root | Minecraft world with folder_name, level_name, path, account_id, version, icon_path      |
| `Backup` | Aggregate Root | Backup with world_folder_name, world_account_id, world_version, created_at, backup_path |

## DomainError (8 variants)

Purely **validation** — each variant is a violated value object rule. I/O does not enter here (see `ApplicationError` in application).

| Variant                  | When it occurs                                                  |
| ------------------------ | --------------------------------------------------------------- |
| `InvalidWorldFolderName` | Invalid format (not 12 chars, doesn't end with `=`, whitespace) |
| `InvalidWorldPath`       | Empty, doesn't exist, not a directory                           |
| `InvalidWorldIconPath`   | File name is not `world_icon.jpeg`                              |
| `InvalidLevelName`       | Empty or only whitespace                                        |
| `InvalidAccountId`       | Empty or only whitespace                                        |
| `InvalidWorldVersion`    | Doesn't have 5 elements or contains negatives                   |
| `InvalidBackupTimestamp` | Before Unix epoch (1970)                                        |
| `InvalidBackupPath`      | Empty, doesn't exist, not a directory                           |

## Tests

| Metric     | Value          |
| ---------- | -------------- |
| Unit tests | 66             |
| Doctests   | 12             |
| **Total**  | **78 passing** |

``` bash
cargo test -p blockoria-domain        # 66 passed
cargo test -p blockoria-domain --doc  # 12 passed
```

## Crate Structure

``` text
crates/blockoria-domain/
├── Cargo.toml
└── src/
    ├── lib.rs                  # Public re-exports
    ├── error.rs                # DomainError (8 variants)
    ├── world_folder_name.rs
    ├── level_name.rs
    ├── world_path.rs
    ├── account_id.rs
    ├── world_version.rs
    ├── world_icon_path.rs
    ├── backup_timestamp.rs
    ├── backup_path.rs
    ├── world_location.rs       # WorldLocation enum
    └── entities.rs             # World, Backup
```

## Integration with Infrastructure (NBT)

The LE-NBT parser in `blockoria-infrastructure/src/nbt/` extracts `WorldVersion` from `level.dat`:

- `extract_world_version(&NbtValue)` → `Option<WorldVersion>`
- Supports `TAG_Int_Array` and `TAG_List[TAG_Int]` for `lastOpenedWithVersion`
- Integrated in `FileWorldRepository::parse_level_dat_version()`
