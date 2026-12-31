---
icon: lucide/hard-drive
---

# Infrastructure (`blockoria-infrastructure`)

> Concrete implementations of application ports: filesystem repositories, configuration and NBT parser.

## Repositories

### `FileWorldRepository` — implements `WorldRepository`

Reads Minecraft Bedrock worlds from `%APPDATA%\Minecraft Bedrock\Users\`:

``` text
Users/
  <account_id>/
    games/com.mojang/minecraftWorlds/
      <folder_name>/
        level.dat
        levelname.txt
        world_icon.jpeg
  Shared/
    games/com.mojang/minecraftWorlds/
      <folder_name>/
        ...
```

| Method                             | Description                                                                    |
| ---------------------------------- | ------------------------------------------------------------------------------ |
| `list_all()`                       | Scans `Users/*/games/com.mojang/minecraftWorlds/` and returns all valid worlds |
| `find_by_folder_name(folder_name)` | Searches in **all** accounts + Shared; returns first occurrence                |

!!! warning "`find_by_folder_name` signature"

    The trait `WorldRepository::find_by_folder_name` **does not receive `location`** as a parameter.
    The implementation scans all accounts + Shared and returns the first match.
    If there are worlds with the same `folder_name` in different accounts, behavior is undefined.
    Documentation in `application.md` is outdated (says it receives `location`).

### `FileBackupRepository` — implements `BackupRepository`

Stores backups in `%APPDATA%\Blockoria\backups\`:

``` text
backups/
  <account_id or "Shared">/
    <folder_name>_/
      2025-01-15T14-30-00Z/
        level.dat
        levelname.txt
        world_icon.jpeg
        db/...
```

| Method                                 | Description                                                                                             |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `save(backup)`                         | No-op — copy is done by use case; kept for interface completeness                                       |
| `list_by_world(folder_name, location)` | Lists backups filtering by `folder_name` + `location` (Account/Shared), ordered by descending timestamp |
| `delete(path)`                         | Removes backup directory (idempotent — OK if doesn't exist)                                             |

## Configuration (`Config`)

File: `%APPDATA%\Blockoria\config.toml`

``` toml
theme = "light"  # "light" | "dark" | "system"
```

| Method                  | Description                           |
| ----------------------- | ------------------------------------- |
| `Config::load()`        | Loads or creates default config       |
| `Config::save(&self)`   | Persists changes                      |
| `default_backup_root()` | Returns `%APPDATA%\Blockoria\backups` |

## NBT Parser (`src/nbt/`)

Complete **Little-Endian NBT** parser for Minecraft Bedrock `level.dat`.

### Components

| Module         | Responsibility                                                           |
| -------------- | ------------------------------------------------------------------------ |
| `error.rs`     | `NbtError` with offsets + limits (MAX_SIZE=10MB, MAX_DEPTH=128, etc.)    |
| `tag_type.rs`  | `NbtTagType` enum (0-12) with `TryFrom<u8>`                              |
| `value.rs`     | `NbtValue` AST + `NbtList` preserves `element_type`                      |
| `reader.rs`    | `LeReader<R: Read>` — LE binary reading via `from_le_bytes` (zero deps)  |
| `parser.rs`    | Generic recursive parser with depth tracking                             |
| `level_dat.rs` | `LevelDatHeader` (8 bytes LE), `LevelDatParser`, `extract_world_version` |
| `json.rs`      | `to_json_simple()` + `to_json_typed()` (feature `serde`)                 |

### Security Limits

``` rust
const MAX_LEVEL_DAT_SIZE: usize = 10_000_000;      // 10 MB
const MAX_NESTING_DEPTH: usize = 128;
const MAX_COMPOUND_ENTRIES: usize = 100_000;
const MAX_LIST_LENGTH: usize = 1_000_000;
const MAX_STRING_LENGTH: usize = 1_000_000;
```

### Integration

`FileWorldRepository::parse_level_dat_version()` uses the real parser to extract `WorldVersion` from `lastOpenedWithVersion` (supports `TAG_Int_Array` and `TAG_List[TAG_Int]`).

### NBT Tests

- 104 unit tests (core parser, reader, level_dat)
- 11 JSON serialization tests
- Zero `unwrap()`/`expect()` in parser logic

---

**Previous:** [Architecture](architecture.md) | **Next:** [Domain](domain.md) | [Application](application.md) | [Tests](testing.md)
