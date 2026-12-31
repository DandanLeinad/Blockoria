---
icon: lucide/git-branch
---

# Arquitetura

> Visão geral da arquitetura hexagonal do Blockoria para desenvolvedores.

## Visão Geral

O Blockoria segue **arquitetura hexagonal** (ports and adapters) com separação estrita de camadas:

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

## Regra de Dependência

> **A seta sempre aponta para dentro** — camadas externas dependem de interfaces (ports) definidas nas camadas internas. O domínio não conhece nada externo.

| Camada          | Depende de                  | Não depende de                  |
| --------------- | --------------------------- | ------------------------------- |
| Driving (Tauri) | Application                 | Infrastructure, Domain (direto) |
| Application     | Domain                      | Infrastructure, Driving         |
| Domain          | —                           | Tudo                            |
| Infrastructure  | Application (ports), Domain | Driving                         |

## Camadas

### Domain (`blockoria-domain`)

- **Zero dependências externas**
- 9 Value Objects, 2 Entities (World, Backup), DomainError (8 variants)
- Pura validação de regras de negócio

### Application (`blockoria-application`)

- 5 Use Cases: `create_backup`, `list_worlds`, `list_backups`, `restore_backup`, `delete_backup`
- Ports (traits): `WorldRepository`, `BackupRepository`, `FeatureFlags`
- Taxonomia `ApplicationError` (spec 07): `NotFound`, `Validation`, `Storage`, `Config`
- Feature Flags (spec 08): defaults no código, override só em debug via `BLOCKORIA_FLAGS`

### Infrastructure (`blockoria-infrastructure`)

- `FileWorldRepository` — implementa `WorldRepository` (filesystem)
- `FileBackupRepository` — implementa `BackupRepository` (filesystem)
- `Config` — carrega/salva `config.toml` em `%APPDATA%\Blockoria\`
- NBT Parser — LE-NBT parser para `level.dat` (extraí `WorldVersion`)

### Driving Adapter (`src-tauri`)

- Tauri Commands (`src-tauri/src/lib.rs`) — 9 commands IPC
- Chama use cases diretamente
- Serializa `ApplicationError` → `{ "code", "message" }` (spec 07)

---

**Próximo:** [Domínio](domain.md) | [Aplicação](application.md) | [Infraestrutura](infrastructure.md) | [Testes](testing.md)
