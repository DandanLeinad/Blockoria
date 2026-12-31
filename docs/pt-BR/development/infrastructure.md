---
icon: lucide/hard-drive
---

# Infraestrutura (`blockoria-infrastructure`)

> Implementações concretas dos ports da aplicação: repositórios de filesystem, configuração e parser NBT.

## Repositórios

### `FileWorldRepository` — implementa `WorldRepository`

Lê mundos do Minecraft Bedrock em `%APPDATA%\Minecraft Bedrock\Users\`:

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

| Método                             | Descrição                                                                           |
| ---------------------------------- | ----------------------------------------------------------------------------------- |
| `list_all()`                       | Varre `Users/*/games/com.mojang/minecraftWorlds/` e retorna todos os mundos válidos |
| `find_by_folder_name(folder_name)` | Busca em **todas** as contas + Shared; retorna primeira ocorrência                  |

!!! warning "Assinatura de `find_by_folder_name`"

    A trait `WorldRepository::find_by_folder_name` **não recebe `location`** como parâmetro.
    A implementação varre todas as contas + Shared e retorna o primeiro match.
    Se houver mundos com mesmo `folder_name` em contas diferentes, o comportamento é indefinido.
    A documentação em `application.md` está desatualizada (diz que recebe `location`).

### `FileBackupRepository` — implementa `BackupRepository`

Armazena backups em `%APPDATA%\Blockoria\backups\`:

```
backups/
  <account_id ou "Shared">/
    <folder_name>_/
      2025-01-15T14-30-00Z/
        level.dat
        levelname.txt
        world_icon.jpeg
        db/...
```

| Método                                 | Descrição                                                                                                    |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `save(backup)`                         | No-op — a cópia é feita pelo use case; mantido por completude da interface                                   |
| `list_by_world(folder_name, location)` | Lista backups filtrando por `folder_name` + `location` (Account/Shared), ordenados por timestamp decrescente |
| `delete(path)`                         | Remove diretório do backup (idempotente — OK se não existir)                                                 |

## Configuração (`Config`)

Arquivo: `%APPDATA%\Blockoria\config.toml`

``` toml
theme = "light"  # "light" | "dark" | "system"
```

| Método                  | Descrição                             |
| ----------------------- | ------------------------------------- |
| `Config::load()`        | Carrega ou cria config padrão         |
| `Config::save(&self)`   | Persiste alterações                   |
| `default_backup_root()` | Retorna `%APPDATA%\Blockoria\backups` |

## Parser NBT (`src/nbt/`)

Parser **Little-Endian NBT** completo para `level.dat` do Minecraft Bedrock.

### Componentes

| Módulo         | Responsabilidade                                                         |
| -------------- | ------------------------------------------------------------------------ |
| `error.rs`     | `NbtError` com offsets + limites (MAX_SIZE=10MB, MAX_DEPTH=128, etc.)    |
| `tag_type.rs`  | `NbtTagType` enum (0-12) com `TryFrom<u8>`                               |
| `value.rs`     | `NbtValue` AST + `NbtList` preserva `element_type`                       |
| `reader.rs`    | `LeReader<R: Read>` — LE binary reading via `from_le_bytes` (zero deps)  |
| `parser.rs`    | Parser genérico recursivo com depth tracking                             |
| `level_dat.rs` | `LevelDatHeader` (8 bytes LE), `LevelDatParser`, `extract_world_version` |
| `json.rs`      | `to_json_simple()` + `to_json_typed()` (feature `serde`)                 |

### Limites de Segurança

``` rust
const MAX_LEVEL_DAT_SIZE: usize = 10_000_000;      // 10 MB
const MAX_NESTING_DEPTH: usize = 128;
const MAX_COMPOUND_ENTRIES: usize = 100_000;
const MAX_LIST_LENGTH: usize = 1_000_000;
const MAX_STRING_LENGTH: usize = 1_000_000;
```

### Integração

`FileWorldRepository::parse_level_dat_version()` usa o parser real para extrair `WorldVersion` do `lastOpenedWithVersion` (suporta `TAG_Int_Array` e `TAG_List[TAG_Int]`).

### Testes NBT

- 104 testes unitários (core parser, reader, level_dat)
- 11 testes JSON serialization
- Zero `unwrap()`/`expect()` na lógica do parser

---

**Anterior:** [Arquitetura](architecture.md) | **Próximo:** [Domínio](domain.md) | [Aplicação](application.md) | [Testes](testing.md)
