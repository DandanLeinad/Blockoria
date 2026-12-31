---
icon: lucide/alert-triangle
status: Accepted
date: 2026-10-19
---

# ADR-0001: Error taxonomy per layer (`ApplicationError`)

## Status

Accepted (2026-10-19)

## Context

Up to v0.9.1, `DomainError` was the universal error type of the entire backend: ports, use cases, infrastructure, and even the Tauri adapter returned exclusively **domain validation** variants for any kind of failure. Observed consequences in the code:

- `impl From<io::Error> for DomainError` converted **any** I/O into `InvalidBackupPath` — reading `config.toml`, iterating `read_dir`, and lock traversal all appeared as "backup path validation error".
- The application layer had no own vocabulary: "backup not found" (`InvalidBackupPath("Backup not found")`), "world not found" (`InvalidWorldPath("World not found")`) and file copy failure were all indistinguishable from validation.
- Without categories, no boundary can decide anything: Tauri's `CommandError` serialized the debug string (`"Domain error: InvalidWorldPath: ..."`) directly to the frontend, which had no way to programmatically distinguish "not found" from "no disk permission".
- Missing categories = generic messages or leaking internals in English on the UI (WorldList even discarded the real message due to an `instanceof Error` bug).

Full specification: [`07-error-handling.md`](../specs/07-error-handling.md).

## Decision

1. **`blockoria-application` gains `ApplicationError`** (thiserror) as the error type of ports and use cases, with exactly 4 categories:
2. `NotFound { what: What::World | What::Backup }` — searched aggregate does not exist
3. `Validation(#[from] DomainError)` — domain rule violated
4. `Storage(#[from] io::Error)` — real I/O failure (permission, disk, path)
5. `Config(String)` — read/write/serialize `config.toml`
6. **`DomainError` returns to being purely validation**: the `From<io::Error>` is removed. I/O enters the system through one place only: `ApplicationError::Storage`.
7. **The IPC contract is structured**: `CommandError` serializes as object `{ "code", "message" }`, with `code ∈ not_found | validation | storage | config | unknown` mapping 1:1 to categories; `message` remains technical (English, for logging).
8. **PT-BR lives only on the frontend**: `tauriError.ts` extracts `{code, message}` from any rejection (never discards the payload) and `humanMessage` maps `code` → human message. No i18n framework — just a `Record`.
9. **Startup failures don't die silently**: `main.rs` shows a native message box (`rfd`) with the error (including the path searched) before exiting with code ≠ 0.
10. **Render crash doesn't become a blank screen**: global `ErrorBoundary` + `errorElement` on router with shared fallback (`ErrorScreen`).

## Consequences

- **Positives:** frontend can react by category (right message, retry where it makes sense); logs stop lying about the cause; "not found" is searchable in log/future telemetry; partial data degradation (unreadable NBT → default version etc.) became explicit in spec 07 instead of implicit.
- **Negatives / costs:** mechanical migration across the whole chain (ports → use cases → infra → adapter) done in a single commit since traits and impls must move together; contract tests and mocks rewritten for the new type; the diff touched 13 files in the migration commit.
- **Known ceiling:** `What` has only `World | Backup` — new entities will require extending the enum (local change, no IPC contract break since `code` remains `not_found`).

## Alternatives Considered

| Alternative                                                                | Why rejected                                                                                                       |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Keep universal `DomainError`, adding variants                              | Enum would grow with non-validation cases; category would remain ambiguous at boundary                             |
| `anyhow` in core                                                           | Loses programmatic categorization frontend needs; errors become opaque                                             |
| Error type per use case                                                    | Type explosion for 4 local app operations; YAGNI                                                                   |
| Remap in adapter (Tauri) with categories, keeping ports with `DomainError` | Categories would be born without information: I/O already crushed into `InvalidBackupPath` before reaching adapter |

## References

- Spec: [`07-error-handling.md`](../specs/07-error-handling.md)
- BDD: [`tests/features/07-error-handling.feature`](https://github.com/DandanLeinad/blockoria/blob/main/tests/features/07-error-handling.feature)
