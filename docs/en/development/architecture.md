---
icon: lucide/git-branch
---

# Architecture

> Overview of Blockoria's hexagonal architecture for developers.

## Overview

Blockoria follows **hexagonal architecture** (ports and adapters) with strict layer separation:

``` mermaid
flowchart TB
    subgraph Driving["Driving Adapter"]
        Tauri["Tauri Commands<br/>(src-tauri/src/lib.rs)"]
    end

    subgraph App["Application Layer<br/>blockoria-application"]
        UC["Use Cases (5)"]
        Ports["Ports (Traits)"]
        FF["FeatureFlags<br/>(spec 08)"]
    end

    subgraph Domain["Domain Layer<br/>blockoria-domain"]
        VOs["Value Objects (9)"]
        Entities["Entities (2)"]
        DError["DomainError (8)"]
    end

    subgraph Driven["Driven Adapter<br/>blockoria-infrastructure"]
        FWRepo["FileWorldRepository<br/>implements WorldRepository"]
        FBRepo["FileBackupRepository<br/>implements BackupRepository"]
        Config["Config (config.toml)"]
        NBT["NBT Parser<br/>(level.dat)"]
    end

    Tauri -->|calls| UC
    UC -->|uses| Ports
    UC -->|uses| FF
    Ports -.->|define| Domain
    FF -.->|define| Domain
    Domain <-.->|define| Ports
    Ports -->|implements| FWRepo
    Ports -->|implements| FBRepo
    FWRepo -->|uses| Config
    FWRepo -->|uses| NBT
    FBRepo -->|uses| Config
```

## Dependency Rule

> **The arrow always points inward** — outer layers depend on interfaces (ports) defined in inner layers. The domain knows nothing external.

| Layer           | Depends on                  | Does not depend on              |
| --------------- | --------------------------- | ------------------------------- |
| Driving (Tauri) | Application                 | Infrastructure, Domain (direct) |
| Application     | Domain                      | Infrastructure, Driving         |
| Domain          | —                           | Everything                      |
| Infrastructure  | Application (ports), Domain | Driving                         |

## Layers

### Domain (`blockoria-domain`)

- **Zero external dependencies**
- 9 Value Objects, 2 Entities (World, Backup), DomainError (8 variants)
- Pure business rule validation

### Application (`blockoria-application`)

- 5 Use Cases: `create_backup`, `list_worlds`, `list_backups`, `restore_backup`, `delete_backup`
- Ports (traits): `WorldRepository`, `BackupRepository`, `FeatureFlags`
- `ApplicationError` taxonomy (spec 07): `NotFound`, `Validation`, `Storage`, `Config`
- Feature Flags (spec 08): code defaults, debug-only override via `BLOCKORIA_FLAGS`

### Infrastructure (`blockoria-infrastructure`)

- `FileWorldRepository` — implements `WorldRepository` (filesystem)
- `FileBackupRepository` — implements `BackupRepository` (filesystem)
- `Config` — loads/saves `config.toml` in `%APPDATA%\Blockoria\`
- NBT Parser — LE-NBT parser for `level.dat` (extracts `WorldVersion`)

### Driving Adapter (`src-tauri`)

- Tauri Commands (`src-tauri/src/lib.rs`) — 9 IPC commands
- Calls use cases directly
- Serializes `ApplicationError` → `{ "code", "message" }` (spec 07)

---

**Next:** [Domain](domain.md) | [Application](application.md) | [Infrastructure](infrastructure.md) | [Tests](testing.md)
