---
icon: lucide/alert-triangle
status: Implemented
---

# Spec: Error Handling — Taxonomy, IPC Contract and UX (07)

---

## Overview

Errors today cross the system with corrupted semantics: `DomainError` is the universal type (any `io::Error` becomes `InvalidBackupPath`), the application layer has no own vocabulary, the adapter serializes the debug string (`"Domain error: InvalidWorldPath: ..."`) directly to the frontend, and the `WorldList` discards the real message. This spec defines: **honest categories per layer**, a **structured IPC contract** (`{code, message}`), **correct frontend surface** (bugfix + ErrorBoundary + PT-BR messages) and the **end of silent death on startup**.

**Root cause:** absence of categories. "Not found" (NotFound), "invalid input" (Validation) and "disk failed" (Storage) become indistinguishable after the first mapping — no boundary can decide anything (retry? notify? which text?).

---

## Functional Requirements

### RF-01: `ApplicationError` on the application layer

- **Given** any use case or port operation
- **When** it fails
- **Then** the error is `ApplicationError` (thiserror), with exactly these categories:

| Variant                           | When                                                              | Typical origin                              |
| --------------------------------- | ----------------------------------------------------------------- | ------------------------------------------- |
| `NotFound { what: What }`         | searched aggregate does not exist (`What::World`, `What::Backup`) | use cases, repos                            |
| `Validation(#[from] DomainError)` | input violates domain rule                                        | value objects                               |
| `Storage(#[from] io::Error)`      | real I/O failure (permission, disk, path)                         | repos, `copy_dir_all`, `fs::create_dir_all` |
| `Config(String)`                  | read/write/serialize `config.toml`                                | `Config::load`/`save`                       |

- **And** ports (`WorldRepository`, `BackupRepository`) return `ApplicationError`
- **And** `Display` is readable by code (English, technical, for log/debug)

### RF-02: `DomainError` becomes purely validation

- **Given** `DomainError`
- **When** inspected
- **Then** contains only the 8 existing validation variants
- **And** the `impl From<io::Error>` is **removed** — I/O never enters there again
- **And** every `?` of `io::Error` that today depends on that `From` now maps to `ApplicationError::Storage` (via `#[from]`)

### RF-03: Error contract on IPC

- **Given** a command that fails
- **When** the `CommandError` arrives at the frontend via `invoke()`
- **Then** it serializes as **object** `{ "code": "<code>", "message": "<string>" }` (no longer `to_string()`)
- **And** `code` ∈ `not_found` | `validation` | `storage` | `config` | `unknown`
- **And** mapping `ApplicationError → CommandError` is 1:1 by category: `NotFound → not_found`, `Validation → validation`, `Storage → storage`, `Config → config`; remaining cases (e.g. poisoned lock) → `unknown`
- **And** `message` remains technical (English) — translation lives on the frontend (RF-04)

### RF-04: Frontend extracts and translates error

- **Given** `invoke()` rejects
- **When** `getTauriError(unknown)` is called (new `app/src/utils/tauriError.ts`)
- **Then** returns `{ code: ErrorCode, message: string }`
- **And** if the payload does not have the known shape (raw string, object without `code`), returns `{ code: 'unknown', message: <payload as string> }` — **the raw message is never discarded**
- **And** a PT-BR map by `code` produces the human message displayed to the user:

| code         | Human message (default)                          |
| ------------ | ------------------------------------------------ |
| `not_found`  | "Mundo ou backup não encontrado"                 |
| `validation` | "Dados inválidos"                                |
| `storage`    | "Erro ao acessar arquivos (permissões ou disco)" |
| `config`     | "Erro nas configurações"                         |
| `unknown`    | "Erro desconhecido" (+ raw message as detail)    |

### RF-05: Bugfix — WorldList never discards the message

- **Given** `cmd_list_worlds` fails
- **When** `WorldList` captures the error
- **Then** the error screen shows the extracted message (RF-04) — never a fixed "Erro desconhecido"
- (today: `err instanceof Error` is always false for Tauri's string → real message is replaced by generic)

### RF-06: ErrorBoundary + errorElement on router

- **Given** any uncaught render exception
- **When** React propagates it
- **Then** an `ErrorBoundary` renders a failure screen with "Reload" button
- **And** the router declares `errorElement` covering loader failures
- **And** no crash becomes a blank screen

### RF-07: Existing catches stop swallowing the cause

- `SettingsPage` (load and save): toast shows extracted message (RF-04) instead of fixed string
- `CreateBackup` (fallback of `cmd_get_backup_root`): keeps visual fallback — accepted as informative label degradation, not data

### RF-08: Startup without silent death

- **Given** `create_state()` fails (e.g. `%APPDATA%\Minecraft Bedrock` nonexistent)
- **When** `main.rs` detects the error
- **Then** shows native message box (`rfd::MessageDialog` — crate already transitive of `tauri-plugin-dialog`) with the expected path before exiting
- **And** the process exits with code ≠ 0 — release with `windows_subsystem = "windows"` cannot simply not open without saying anything

### RF-09: Partial data degradation policy (explicit contract)

Failure of **data** degrades; failure of **operation** is error. Always:

| Situation                               | Behavior                                               |
| --------------------------------------- | ------------------------------------------------------ |
| `level.dat` unreadable / invalid NBT    | version `[0,0,0,0,0]` (default), world listed          |
| `levelname.txt` unreadable/empty        | `LevelName` "Unknown World"                            |
| `world_icon.jpeg` absent/unreadable     | world without icon                                     |
| World folder with invalid `folder_name` | folder skipped, listing continues                      |
| `Users/` directory nonexistent          | ERROR — listing operation fails (startup warns, RF-08) |

- **And** this table is the canonical source: nothing else degrades silently beyond it
- **And** `NbtError` does not change — it is already the repo's quality standard; repository degradation is deliberate

---

## IPC Contract (Proposed API)

``` rust
// src-tauri/src/lib.rs
#[derive(Debug, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum ErrorCode { NotFound, Validation, Storage, Config, Unknown }

#[derive(Debug, thiserror::Error)]
pub enum CommandError {
    #[error("{message}")]
    Structured { code: ErrorCode, message: String },
}

// Serialize impl → object { "code": "...", "message": "..." }
pub type CommandResult<T> = Result<T, CommandError>;
```

``` typescript
// app/src/utils/tauriError.ts
export type ErrorCode =
  | "not_found"
  | "validation"
  | "storage"
  | "config"
  | "unknown";

export interface TauriError {
  code: ErrorCode;
  message: string;
}

export function getTauriError(error: unknown): TauriError;
export function humanMessage(error: TauriError): string; // PT-BR map (RF-04)
```

---

## Acceptance Criteria (BDD direction)

1. **application (unit, fakes):** restore with nonexistent backup → `Err(ApplicationError::NotFound { what: Backup })` — not `InvalidBackupPath`
2. **application (unit):** copy failure in `copy_dir_all` → `Err(ApplicationError::Storage(_))` — not validation variant
3. **infrastructure (contract):** `test_contract.rs` battery runs against `ApplicationError` with same guarantees as before
4. **adapter (unit):** `CommandError` serializes as `{code, message}`; `ApplicationError::NotFound` → `code: "not_found"`
5. **front (unit):** `getTauriError` with object `{code, message}` preserves both; with raw string → `{code: 'unknown', message: <string>}`
6. **front (regression):** `cmd_list_worlds` rejecting → WorldList error screen shows message, not "Erro desconhecido"
7. **front (unit):** ErrorBoundary captures child throw → renders fallback with Reload
8. **main (integration/manual):** Bedrock directory missing → message box with path and exit without invisible crash

---

## Decisions

- **No feature flag.** IPC contract changes from string → object, but both sides (adapter + frontend) live in the same PR, same release. Internal contract, no external consumers. Spec records the absence and why.
- **`DomainError` keeps `String` payload.** Validation messages are assertive in test via `PartialEq`; structuring now doesn't pay off (YAGNI).
- **`NbtError` untouched.** The repo's best error type; integration degrades by decision (RF-09), not bug.
- **PT-BR on front, English on back.** IPC `message` remains technical; human translation lives only in `humanMessage`. No i18n framework.
- **Promotion to ADR:** if `ApplicationError` taxonomy stabilizes as the permanent ports error boundary, register ADR in `docs/adr/` when closing this feature.

---

## Out of Scope

- `anyhow`/`anyhow`-like in core — categories already resolve
- i18n / multi-language framework
- Telemetry/sentry, file logging (local app; release without console)
- Error type per use case — one `ApplicationError` suffices
- Removing redundant `success: bool` from response DTOs (stable, not an error)
- Legacy UWP path of Minecraft Bedrock
