---
icon: lucide/flag
status: Implemented
---

# Spec: Feature Flags — Mechanism and Lifecycle (08)

---

## Overview

The project follows trunk-based development with feature flags (rule from AGENTS.md): incomplete behavior is integrated into `main` hidden behind a **release flag**, and removing the flag when the feature stabilizes is part of the definition of done. This spec defines the mechanism that makes this operational — before the first consumer (spec 09, orphan backups, will add the first real flag, `orphan_restore`).

The central premise: **release flag is not a user setting**. The end user must not be able to turn on incomplete work, so flags cannot live in a file they edit (`config.toml`, `%APPDATA%\Blockoria\`) — nor in a variable the release build reads. Three decisions resolve this:

1. **Default in code** — the `Flag` enum declares each flag and its `default_enabled()`; in release this value is final.
2. **Override only in development** — in debug build, `BLOCKORIA_FLAGS="flag_a,flag_b"` enables flags by name; env code is removed at release compilation (`#[cfg(debug_assertions)]`).
3. **Compiler-guided removal** — `name()` and `default_enabled()` are **exhaustive matches without wildcard**: creating a variant without mapping it (or graduating a flag) is a compile error that lists every touch point.

The frontend is a read-only consumer: single source of truth on the backend, map delivered by `cmd_feature_flags`. No `VITE_*`, no flag store on the front.

---

## Functional Requirements

### RF-01: `FeatureFlags` port and `Flag` enum on application layer

- **Given** the `blockoria-application` crate
- **Then** it defines:
- `trait FeatureFlags: Send + Sync` with a single **infallible** method: `is_enabled(&self, flag: Flag) -> bool` — no `Result`; ignored or unmatched flag resolves to code default
- `enum Flag` with `name() -> &'static str`, `default_enabled() -> bool` and `const ALL: &'static [Flag]`
- **And** the enum **starts empty**: each flag is introduced by the spec of the feature it hides (spec 09 introduces `OrphanRestore`) — mechanism without consumer does not invent fake flags
- **And** `name()` and `default_enabled()` use **exhaustive `match` without wildcard `_`** — the central lifecycle rule (RF-05)
- **And** the **domain layer does not know flags exist** (AGENTS.md rule)

Nomenclature (first flag, arriving with spec 09):

| Concept                            | Value                         |
| ---------------------------------- | ----------------------------- |
| Variant                            | `Flag::OrphanRestore`         |
| `name()` / env token / IPC map key | `orphan_restore` (snake_case) |

> The `feature.` prefix from AGENTS.md name example was the path in `config.toml`, which no longer exists; the flag name is pure snake_case identifier.

### RF-02: `CodeFeatureFlags` impl on infrastructure layer

- **Given** the `blockoria-infrastructure` crate
- **Then** `CodeFeatureFlags` (unit struct, no state) implements the port:
- in **debug**, reads `BLOCKORIA_FLAGS` — comma-separated list, trimmed, exact match against `name()`; matching token → `true`
- in **release**, env `let` is **removed at compilation** (`#[cfg(not(debug_assertions))]`) — result is always default
- **And** unknown token (does not match any flag in `Flag::ALL`) emits a **stderr warning** — env var typo does not become half an hour of silent debugging
- **And** no changes to `Config`/`config.toml`/`cmd_save_config` — flags do not live in user-editable file

Resolution table (canonical source):

| Situation                            | Result                                                  |
| ------------------------------------ | ------------------------------------------------------- |
| Release, any `BLOCKORIA_FLAGS`       | `default_enabled()` (env code does not exist in binary) |
| Debug, without `BLOCKORIA_FLAGS`     | `default_enabled()`                                     |
| Debug, token `== name()`             | `true`                                                  |
| Debug, unlisted/unknown token        | default + stderr warning                                |
| Debug, empty or whitespace-only list | `default_enabled()`                                     |

- **And** there is no syntax to turn off (`flag=false`): all flags are born `false`; forcing-off a default-true is YAGNI
- **And** entire logic lives in pure function `resolve(name, env_list, default)` — **target of unit tests**; env list is passed explicitly, tests never read nor write process env (`set_var` is `unsafe` in edition 2024 and racy between test threads)

### RF-03: IPC command `cmd_feature_flags`

- **Given** the Tauri adapter
- **When** frontend invokes `cmd_feature_flags`
- **Then** receives map `{ "<name>": bool }` with **one entry per flag in `Flag::ALL`**, resolved value (default applied when absent in env)
- **And** command is **read-only**: no `set` command exists — flags are not settings
- **And** today, with zero registered flags, map is empty; spec 09 will fill it

### RF-04: Frontend read-only consumer (contract)

- **Given** React frontend
- **Then** single source of flags is backend via `cmd_feature_flags`
- **And** no `VITE_*` nor flag store on front
- **And** when first UI needs branching (spec 09): TS union type mirroring `Flag::ALL` + helper — removing a union member makes `tsc` list usages, same symmetry as Rust enum
- **And** spec 08 **does not add frontend files** — there is still nothing to hide

### RF-05: Lifecycle (central contract)

| Operation                            | Steps                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Create**                           | 1. The feature spec declares name + default (almost always `false`). 2. `+1` variant on enum. 3. `+1` arm in `name()` — exhaustive match **forces**. 4. `+1` arm in `default_enabled()` — idem. 5. `+1` in `Flag::ALL`. 6. Use case gains `&dyn FeatureFlags`; **command rejects with `ApplicationError::Config` when flag is off** — backend gate, never just UI. BDD covers both states; tests inject fake, never env real. 7. Front: `+1` member on TS union (when UI branches). |
| **Edit** (dev)                       | `$env:BLOCKORIA_FLAGS="nome"` + restart of `cargo tauri dev`. No UI, no `set` command.                                                                                                                                                                                                                                                                                                                                                                                              |
| **Graduate** (flag → permanent code) | 1. Remove variant → compiler lists `name()`, `default_enabled()`, `ALL`, use case, command, test fakes. 2. Remove disabled branch + use case parameter; keep feature path. 3. Remove TS union member → `tsc` lists usages. 4. Remove BDD/test scenarios for "off" state (transient behavior). 5. Update spec/ADR if decision is architectural. It is **definition of done**, not optional cleanup.                                                                                  |
| **Cancel**                           | Same as graduate, also removing feature code.                                                                                                                                                                                                                                                                                                                                                                                                                                       |

### RF-06: Cargo features ≠ feature flags

- `[features]` in `Cargo.toml` is compile-time, for build variants — separation already established in AGENTS.md, kept intact. Flag from this spec is runtime, resolved by `is_enabled`.

---

## Acceptance Criteria

1. `resolve`: no env → default
2. `resolve`: env with flag name → `true`
3. `resolve`: list with multiple tokens and spaces → listed one turns on
4. `resolve`: token not matching any flag → default
5. `resolve`: empty/whitespace list → default
6. `resolve`: non-false default is respected (contract parameter)
7. Release: release path = `resolve` with env `None` (env `let` removed at compilation — verified by `cargo check --release`)
8. IPC: map of known flags with defaults (empty today)
9. `cargo test`, `cargo fmt` and `cargo clippy -- -D warnings` green; **zero changes** to `Config`/`cmd_save_config`

---

## Out of Scope

- **Hot-reload / toggle hot** — flag changes ~1× in lifetime; restart resolves. If needed later, re-read env per call.
- **UI to edit flags / `set` command** — flags are not user settings.
- **Beta distribution channel** — accepted cost: in release, enabling flag requires recompiling with default changed; no "beta" build for third parties without separate installer. Review trigger: if a beta channel exists one day, move override to config (retro-compatible) and register in new ADR.
- **`strum`/EnumIter** — new dependency for two lines; `Flag::ALL` is manual array (`shortcut`: forgetting to list = front doesn't see flag, immediate discovery in dev).
- **Frontend of this spec** — no files; real consumption arrives with spec 09.

---

## References

- ADR: [`0002-feature-flags.md`](../adr/0002-feature-flags.md)
- BDD: [`tests/features/08-feature-flags.feature`](https://github.com/DandanLeinad/blockoria/blob/main/tests/features/08-feature-flags.feature)
- AGENTS.md — sections "Trunk-based development and feature flags" and "Adapters"
