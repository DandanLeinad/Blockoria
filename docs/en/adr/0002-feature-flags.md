---
icon: lucide/flag
status: Accepted
date: 2026-11-01
---

# ADR-0002: Feature flags with code default and debug-only override

## Status

Accepted (2026-11-01)

## Context

The project follows trunk-based development with feature flags (AGENTS.md):
incomplete behavior is integrated into `main` hidden behind a flag, and
removing the flag when the feature stabilizes is part of the definition of done.
The mechanism needed to exist before the first consumer (spec 09, orphan
backups).

The first proposal put flag state in `config.toml`
(`%APPDATA%\Blockoria\config.toml`). The place was reevaluated and rejected:
release flag hides incomplete work, and the end user **must not** be able to
turn it on — `config.toml` is exactly the file they edit. Three concrete
problems sealed the rejection:

- `cmd_save_config` rewrites the whole file — could erase flags;
- an invalid TOML value in flags would crash the entire config loading;
- installed app and development app would share the same file.

## Decision

1. **The default lives in code.** The `Flag` enum (application) declares each flag;
   `Flag::default_enabled()` returns the default (all are born `false`). In
   release, this value is final — no file nor variable can change it.
2. **Override only in development.** In debug build,
   `BLOCKORIA_FLAGS="name_a,name_b"` enables flags by name. The env code is behind
   `#[cfg(debug_assertions)]`: in release **it is not even compiled**. In
   automated tests, override is injected fake (`&dyn FeatureFlags`) — tests never
   read nor write process env.
3. **Compiler-guided removal.** `Flag::name()` and
   `Flag::default_enabled()` are **exhaustive matches without wildcard**: creating
   a variant without mapping it, or removing a variant still in use, is a compile
   error listing each touch point. Graduating a flag (turning into permanent code)
   is deleting the variant and following the errors to the end — use case,
   command and frontend TS union included.
4. **Hard backend gate.** The flagged command rejects with
   `ApplicationError::Config` when the flag is off — hiding the button on UI is
   cosmetic, never the sole barrier.
5. **Frontend read-only.** `cmd_feature_flags` delivers the resolved map
   (`{ "<name>": bool }`) of all known flags. No `VITE_*`, no flag store on front.
6. **No runtime toggle.** Flags are not settings: changing flag in dev = env var
7. restart. No `set` command exists.
8. **Cargo features remain another tool** (compile-time,
   build variants) — AGENTS.md separation stands.

## Consequences

- **Positives:** real trunk-based — feature code navigates the release binary,
  inaccessible; flag removal is compiler-driven (zero grep, zero orphan config on
  user machines); tests are pure functions, no I/O nor process state; `Config`
  and `cmd_save_config` stay untouched.
- **Negatives / costs:** in release, a flag only turns on by recompiling with
  changed default — no "beta" build for third parties without separate installer.
  Accepted cost for a single-contributor project. **Review trigger:** if a
  distributed beta channel ever exists, move override to config (retro-compatible
  by construction) and register the change in a new ADR.
- **Known ceiling:** `Flag::ALL` is a manual array (no `strum`/EnumIter — new
  dependency for two lines): forgetting to list a variant means frontend doesn't
  see it; discovery is immediate in dev.

## Alternatives Considered

| Alternative                                                           | Why rejected                                                                                                                                 |
| --------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| Flag state in `config.toml` (`%APPDATA%`)                             | End user edits the file; `cmd_save_config` could erase flags; invalid TOML crashes entire config; dev and installed app share same file      |
| Cargo features per flag (`cargo tauri dev --features orphan_restore`) | CI matrix, two compilations to test on/off, and conflicts with AGENTS.md separation (Cargo features = compile-time, feature flags = runtime) |
| Edit `default_enabled()` constant on branch                           | Zero mechanism, but easy to commit enabled by mistake — the worst error in a flow where flag exists to never go live on `main`               |
| Env var read also in release                                          | End user could turn on incomplete work                                                                                                       |
| `strum`/EnumIter to derive `Flag::ALL`                                | New dependency for two lines                                                                                                                 |

## References

- Spec: [`08-feature-flags.md`](../specs/08-feature-flags.md)
- BDD: [`tests/features/08-feature-flags.feature`](https://github.com/DandanLeinad/blockoria/blob/main/tests/features/08-feature-flags.feature)
- AGENTS.md — sections "Trunk-based development and feature flags" and "Adapters"
