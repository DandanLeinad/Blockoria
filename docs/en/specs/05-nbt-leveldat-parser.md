---
icon: lucide/database
status: Implemented
---

# Spec: LE-NBT Parser for level.dat (Minecraft Bedrock)

---

## 1. Context and Motivation

The `level.dat` file of Minecraft Bedrock Edition stores global world metadata (version, seed, name, game mode, spawn, last access) in **Little-Endian NBT (LE-NBT)** format.

Currently, `FileWorldRepository::parse_level_dat_version` (lines 195-200) returns `None` (stub). We need a complete parser to extract `WorldVersion` and, in the future, other metadata.

**Objective:** Implement a generic, safe, and idiomatic LE-NBT parser in Rust, integrated with the existing Clean Architecture.

---

## 2. LE-NBT Format (Reference)

### 2.1 level.dat Header (8 bytes)

| Offset | Size    | Type     | Description               |
| ------ | ------- | -------- | ------------------------- |
| 0-3    | 4 bytes | `i32` LE | File version/type         |
| 4-7    | 4 bytes | `i32` LE | NBT payload size in bytes |

### 2.2 NBT Payload (after header)

Little-Endian NBT format (different from Java Edition which is Big-Endian).

**Tag Types (IDs 0-12):**

| ID  | Name           | Description                                                 |
| --- | -------------- | ----------------------------------------------------------- |
| 0   | TAG_End        | End of Compound/List                                        |
| 1   | TAG_Byte       | `i8` signed                                                 |
| 2   | TAG_Short      | `i16` LE                                                    |
| 3   | TAG_Int        | `i32` LE                                                    |
| 4   | TAG_Long       | `i64` LE                                                    |
| 5   | TAG_Float      | `f32` LE                                                    |
| 6   | TAG_Double     | `f64` LE                                                    |
| 7   | TAG_Byte_Array | `[i32 length][bytes...]`                                    |
| 8   | TAG_String     | `[u16 length][UTF-8 bytes...]`                              |
| 9   | TAG_List       | `[u8 subtype][i32 length][elements...]`                     |
| 10  | TAG_Compound   | Repeated: `[u8 tag_id][string name][payload]` until TAG_End |
| 11  | TAG_Int_Array  | `[i32 length][i32 values...]`                               |
| 12  | TAG_Long_Array | `[i32 length][i64 values...]`                               |

**Rules:**

- All numbers: **Little-Endian**
- Strings: `u16` length + UTF-8
- TAG_List: all elements same type (subtype)
- TAG_Compound: name/value pairs until TAG_End (id=0)

---

## 3. level.dat Data Structure (Bedrock)

Typical root compound structure:

``` mermaid
flowchart TD
    root["TAG_Compound('')<br/>root without name or 'Data'"]:::compound

    root --> fv["TAG_Int('formatVersion')<br/>ex: 123"]:::int
    root --> lv["TAG_Int('levelVersion')<br/>ex: 1"]:::int
    root --> ln["TAG_String('LevelName')<br/>'My World'"]:::string
    root --> rs["TAG_Long('RandomSeed')<br/>world seed"]:::long
    root --> gt["TAG_Int('GameType')<br/>0=Survival, 1=Creative, 2=Adventure"]:::int
    root --> lov["TAG_Int('lastOpenedWithVersion')[5]<br/>TAG_Int_Array or TAG_List"]:::int
    root --> lp["TAG_Long('LastPlayed')<br/>Unix ms timestamp"]:::long
    root --> spx["TAG_Int('SpawnX')"]:::int
    root --> spy["TAG_Int('SpawnY')"]:::int
    root --> spz["TAG_Int('SpawnZ')"]:::int
    root --> ot["...other fields"]:::other

    classDef compound fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef int fill:#fff3e0,stroke:#e65100,stroke-width:1px
    classDef string fill:#f3e5f5,stroke:#4a148c,stroke-width:1px
    classDef long fill:#e8f5e9,stroke:#1b5e20,stroke-width:1px
    classDef other fill:#f5f5f5,stroke:#616161,stroke-width:1px,stroke-dasharray: 5 5
```

**Initial target field:** `lastOpenedWithVersion` → `WorldVersion [u16; 5]`

---

## 4. Architecture and Location

### 4.1 New Module: `blockoria-infrastructure/src/nbt/`

``` text
src/nbt/
├── mod.rs              # Public exports
├── error.rs            # NbtError (thiserror)
├── tag_type.rs         # NbtTagType enum (repr u8, TryFrom<u8>)
├── value.rs            # NbtValue enum + NbtList wrapper
├── reader.rs           # LeReader<R: Read> (LE binary reading)
├── parser.rs           # Generic parser (recursive, depth tracking)
├── level_dat.rs        # LevelDatHeader, LevelDatParser, extract_version
└── json.rs             # Optional JSON serialization (simple + typed)
```

### 4.2 Existing Integration

**`FileWorldRepository::parse_level_dat_version`** (lines 195-200):

``` rust
// BEFORE (stub):
fn parse_level_dat_version(path: &Path) -> Option<WorldVersion> { None }

// AFTER:
fn parse_level_dat_version(path: &Path) -> Option<WorldVersion> {
    let file = fs::File::open(path).ok()?;
    let mut parser = LevelDatParser::new(file).ok()?;
    let nbt = parser.parse().ok()?;
    extract_world_version(&nbt)
}
```

**`blockoria-infrastructure/src/lib.rs`:**

``` rust
pub mod nbt;
pub use nbt::{NbtValue, NbtError, LevelDatParser, extract_world_version};
```

---

## 5. Internal Representation (NBT AST)

### 5.1 NbtTagType

``` rust
#[repr(u8)]
pub enum NbtTagType {
    End = 0, Byte = 1, Short = 2, Int = 3, Long = 4,
    Float = 5, Double = 6, ByteArray = 7, String = 8,
    List = 9, Compound = 10, IntArray = 11, LongArray = 12,
}
impl TryFrom<u8> for NbtTagType { ... }
```

### 5.2 NbtValue

``` rust
pub enum NbtValue {
    Byte(i8),
    Short(i16),
    Int(i32),
    Long(i64),
    Float(f32),
    Double(f64),
    ByteArray(Vec<u8>),
    String(String),
    List(NbtList),                    // Wrapper preserves element_type
    Compound(BTreeMap<String, NbtValue>),  // Deterministic order
    IntArray(Vec<i32>),
    LongArray(Vec<i64>),
}

pub struct NbtList {
    pub element_type: NbtTagType,
    pub values: Vec<NbtValue>,
}
```

**Why `BTreeMap`?** Deterministic order → stable tests, consistent JSON, easy debug. Irrelevant overhead for small metadata.

**Why `NbtList` wrapper?** Empty TAG_List loses `subtype` if just `Vec<NbtValue>`. Wrapper preserves info for future round-trip.

---

## 6. Binary Reading (LeReader)

``` rust
pub struct LeReader<R: Read> {
    reader: BufReader<R>,
    offset: u64,
}

impl<R: Read> LeReader<R> {
    pub fn new(reader: R) -> Self { ... }
    pub fn offset(&self) -> u64 { self.offset }

    // LE reading via from_le_bytes (no byteorder dep)
    pub fn read_i8(&mut self) -> Result<i8, NbtError>
    pub fn read_u8(&mut self) -> Result<u8, NbtError>
    pub fn read_i16(&mut self) -> Result<i16, NbtError>
    pub fn read_u16(&mut self) -> Result<u16, NbtError>
    pub fn read_i32(&mut self) -> Result<i32, NbtError>
    pub fn read_i64(&mut self) -> Result<i64, NbtError>
    pub fn read_f32(&mut self) -> Result<f32, NbtError>
    pub fn read_f64(&mut self) -> Result<f64, NbtError>
    pub fn read_string(&mut self) -> Result<String, NbtError>
}
```

---

## 7. Security Limits (Hardcoded Constants)

``` rust
const MAX_STRING_LENGTH: usize = 1_000_000;        // 1 MB
const MAX_ARRAY_LENGTH: usize = 10_000_000;        // 10M elements (~40MB)
const MAX_LIST_LENGTH: usize = 1_000_000;          // 1M elements
const MAX_COMPOUND_ENTRIES: usize = 100_000;       // 100K entries
const MAX_NESTING_DEPTH: usize = 128;              // Stack overflow prevention
const MAX_LEVEL_DAT_SIZE: usize = 10_000_000;      // 10 MB whole file
```

**Applied in:**

- `read_string`: validates length ≤ MAX_STRING_LENGTH
- Arrays/Lists: validates length ≤ MAX_ARRAY_LENGTH/MAX_LIST_LENGTH
- Compound: counts entries, validates ≤ MAX_COMPOUND_ENTRIES
- Recursion: `depth` parameter, validates ≤ MAX_NESTING_DEPTH
- `LevelDatParser`: validates `nbt_size` ≤ MAX_LEVEL_DAT_SIZE, uses `take(nbt_size)` on reader

---

## 8. Error Handling (NbtError)

``` rust
#[derive(Debug, thiserror::Error)]
pub enum NbtError {
    #[error("Unexpected EOF at offset {offset}")]
    UnexpectedEof { offset: u64 },

    #[error("Unknown tag ID {id} at offset {offset}")]
    UnknownTag { id: u8, offset: u64 },

    #[error("Invalid UTF-8 in string at offset {offset}: {source}")]
    InvalidUtf8 { offset: u64, source: std::str::Utf8Error },

    #[error("Negative length {len} for {context} at offset {offset}")]
    NegativeLength { len: i32, context: &'static str, offset: u64 },

    #[error("Excessive length {len} for {context} at offset {offset} (max {max})")]
    ExcessiveLength { len: i32, context: &'static str, max: usize, offset: u64 },

    #[error("Maximum nesting depth ({max}) exceeded at offset {offset}")]
    MaxDepthExceeded { max: usize, offset: u64 },

    #[error("IO error at offset {offset}: {source}")]
    Io { offset: u64, source: std::io::Error },

    #[error("Invalid level.dat header: {reason}")]
    InvalidHeader { reason: String },
}
```

**Principles:**

- Zero `unwrap()`/`expect()` in parser logic
- All errors carry `offset` for debug
- `NegativeLength` prevents `vec![0; len as usize]` with negative len
- `ExcessiveLength` prevents OOM allocation

---

## 9. WorldVersion Extraction

``` rust
// In level_dat.rs
pub fn extract_world_version(nbt: &NbtValue) -> Option<WorldVersion> {
    // Navigates: root -> "Data" (or root directly) -> "lastOpenedWithVersion"
    // Accepts: TAG_Int_Array (id=11) OR TAG_List of TAG_Int (id=9, subtype=3)
    // Converts i32[] → [u16; 5] validating 5 elements ≥ 0
}
```

---

## 10. JSON Serialization (Optional)

Two modalities in `json.rs`:

``` rust
// 1. Simple (for display)
pub fn to_json_simple(value: &NbtValue) -> serde_json::Value { ... }
// {"LevelName": "Mundo", "lastOpenedWithVersion": [1,21,0,0,0]}

// 2. Typed (preserves full NBT info)
pub fn to_json_typed(value: &NbtValue) -> serde_json::Value { ... }
// {"type": "Compound", "value": {"LevelName": {"type": "String", "value": "Mundo"}}}
```

**Feature gate:** Only with feature `"serde"` (consistent with domain).

---

## 11. Tests (TDD)

### 11.1 Unit (inline `#[cfg(test)]`)

| Module      | Key Tests                                                   |
| ----------- | ----------------------------------------------------------- |
| `tag_type`  | `try_from_valid`, `try_from_invalid`                        |
| `value`     | `construct_all`, `pattern_match`, `eq`                      |
| `reader`    | `read_i32_le`, `read_string`, `eof`, `limits`               |
| `parser`    | Each tag type, nested, empty list preserves type, max depth |
| `level_dat` | `parse_header`, `extract_version`, `invalid_size`           |

### 11.2 Integration (`tests/nbt_integration_tests.rs`)

- valid synthetic `level.dat` → correct version
- corrupted `level.dat` → appropriate error
- Round-trip parse → JSON → value construction

### 11.3 Contract (in `test_contract.rs`)

``` rust
fn test_level_dat_version_parsing<R: WorldRepository>(repo: &R, ctx: &ContractTestContext)
```

---

## 12. Acceptance Criteria

- [ ] `cargo fmt` passes
- [ ] `cargo clippy -D warnings` passes
- [ ] **134 existing tests** continue passing
- [ ] **≥ 40 new NBT tests** passing
- [ ] Zero `unwrap()`/`expect()` in parser logic
- [ ] `parse_level_dat_version` returns correct `WorldVersion`
- [ ] Limits prevent OOM/stack overflow
- [ ] Rustdoc on all `pub` items

---

## 13. Out of Scope (Future)

- Complete LevelDB parser (`db/` - chunks, entities, block states)
- Parsing cache
- CLI tool for debug
- Extraction of more fields: `LevelName`, `Seed`, `GameType`, `Spawn`, `LastPlayed`

---

## 14. Architectural Decisions (ADR)

| Decision                | Choice                 | Justification           |
| ----------------------- | ---------------------- | ----------------------- |
| `BTreeMap` vs `HashMap` | `BTreeMap`             | Deterministic order     |
| Empty list type info    | `NbtList` wrapper      | Spec compliance         |
| Extra dependencies      | **Zero** (std only)    | Minimalism              |
| Serde                   | Feature gate `"serde"` | Consistency with domain |
| JSON                    | Two modes              | Flexibility             |
