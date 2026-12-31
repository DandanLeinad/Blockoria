# Changelog

## [0.11.2] - 2026-12-31

### Documentation

- docs: complete bilingual documentation (pt-BR + en) — specs 01–08, ADRs 0000–0002, development pages
- docs: convert ASCII art diagrams to Mermaid in specs and development pages
- docs: fix internal links across English docs (`../specs/`, `../adr/`)
- docs: add missing `docs/en/specs/index.md` and index entries to both `zensical.toml` and `zensical.en.toml`
- docs: update AGENTS.md, README.md, README.pt-BR.md to reflect bilingual structure (`docs/pt-BR/`, `docs/en/`)
- docs: fix `zensical.toml` `docs_dir` case to match `docs/pt-BR` folder

## [0.11.1] - 2026-12-17

### Dependencies

- deps(frontend): update npm packages to latest — radix-ui 1.3.x, @tauri-apps/api 2.13.0, @tauri-apps/plugin-dialog 2.9.0, @tauri-apps/plugin-fs 2.8.0, @tauri-apps/plugin-opener 2.7.3, react 19.3.1, react-dom 19.3.1, react-router-dom 7.18.8, tailwindcss 4.3.5, tailwind-merge 3.7.3, lucide-react 1.93.0, vite 8.4.4, vitest 5.1.2, eslint 10.17.0, typescript-eslint 8.76.0, @vitejs/plugin-react 6.3.1
- deps(frontend): add `typecheck` npm script (`tsc -b`)
- deps(backend): remove unused `tokio`, `uuid`, `walkdir` from blockoria-infrastructure (were declared but never imported)
- deps(security): update cargo-deny advisories — remove obsolete RUSTSEC-2024-0370, RUSTSEC-2025-0081, RUSTSEC-2025-0075, RUSTSEC-2025-0080, RUSTSEC-2025-0100, RUSTSEC-2025-0098; add chrono RUSTSEC-2026-0543 (unmaintained, tracked in issue #21 for jiff migration)

### Fixes

- fix(pre-commit): update TypeScript check to use new `typecheck` npm script (`bun run --cwd app typecheck`)

### Documentation

- docs(readme): update Vite badge 8.3→8.4; clarify tokio is transitive via Tauri (not direct dep)

## [0.11.0] - 2026-11-09

### Features

- feat(backend): feature flags mechanism (spec 08) — launch flags with defaults in code (`Flag::default_enabled`), env-var override (`BLOCKORIA_FLAGS`) compiled only in debug builds (`#[cfg(debug_assertions)]`); the end user cannot enable incomplete work in release
- feat(application): `FeatureFlags` port + empty `Flag` enum — `name()`/`default_enabled()` are exhaustive matches without a wildcard arm: adding an unmapped variant, or graduating a flag to permanent code, is a compiler-guided change (spec 08, RF-05)
- feat(infrastructure): `CodeFeatureFlags` — pure `resolve()` (unit-test target), comma-list env with trim + exact match, unknown tokens warn on stderr instead of failing silently
- feat(adapter): `cmd_feature_flags` — read-only resolved map `{ name: enabled }` of all known flags for the frontend (single source in the backend, no `VITE_*`)

### Testing

- test(infrastructure): 115 -> 121 (+6 resolution unit tests, Given/When/Then)
- test(adapter): 3 -> 4 (+1 feature flags IPC map test)
- test: backend total 244 (domain 66 + 12 doctests, application 21, infra 121 + 20 integration, adapter 4); full suite 291 passing
- test: `cargo check --release` verifies the env read is compiled out in release builds (spec 08 criterion 7)

### Documentation

- docs: add spec 08 SDD (`docs/specs/08-feature-flags.md`) + 7 BDD Gherkin scenarios (`tests/features/08-feature-flags.feature`)
- docs: add ADR-0002 (feature flags: defaults in code, debug-only env override, accepted release cost with a revisit trigger for a future beta channel)
- docs: application.md (FeatureFlags port, command table, structure) and index.md (feature flags section, real test counts)

## [0.10.0] - 2026-10-20

### Features

- feat(application): add `ApplicationError` taxonomy (spec 07) — `NotFound { World|Backup }`, `Validation`, `Storage`, `Config` replace `DomainError` as the ports' and use cases' error type
- feat(adapter): structured IPC error contract — `CommandError` serializes as `{ "code", "message" }` with codes `not_found|validation|storage|config|unknown` (was a debug string "Domain error: ...")
- feat(front): PT-BR human error messages via `tauriError.ts` — `getTauriError` never discards the payload, `humanMessage` maps each code to a human message
- feat(front): ErrorBoundary + router `errorElement` (ErrorScreen/RouteError) — render crashes show a fallback with "Recarregar" instead of a white screen
- feat(adapter): native startup dialog (`rfd`) when `create_state` fails, showing the expected Minecraft Bedrock path before exiting with code 1 — no more silent death in console-less release builds

### Improvements

- refactor(application+infra): all ports, use cases, repositories and `Config` return `ApplicationError`; config failures stop masquerading as `InvalidBackupPath`
- refactor(front): every error surface shows the mapped cause — ListBackups, CreateBackup, and Settings catches no longer swallow the error
- refactor(domain): `DomainError` is purely validation — `From<io::Error>` removed; I/O only enters the system as `ApplicationError::Storage`

### Fixes

- fix(front): WorldList always showed "Erro desconhecido" (`instanceof Error` is always false for Tauri rejections) — now shows the mapped message with the raw payload as a detail line
- fix(front): CreateBackup stops leaking hardcoded English ("InvalidWorldPath: World not found") to the user — "Mundo não encontrado"
- fix(front): vitest was missing the `@/` alias (ui/\* components were untestable) and vite.config.ts built it Windows-broken (`URL.pathname` → `/C:/...`) — both via `fileURLToPath`
- fix(build): tauri.conf.json bundle version was stuck at 0.6.0 since v0.6.0 — now follows the release version

### Testing

- test(application): 15 -> 21 (taxonomy unit tests, Given/When/Then)
- test(adapter): +3 IPC contract tests (structured serialization, code mapping)
- test(front): 33 -> 47 across 6 files (+10 tauriError, +2 WorldList regression, +2 ErrorBoundary)
- test: backend total 237 (domain 66 + 12 doctests, application 21, infra 115 + 20 integration, adapter 3); full suite 284 passing

### Documentation

- docs: add spec 07 SDD (`docs/specs/07-error-handling.md`) + 17 BDD Gherkin scenarios (`tests/features/07-error-handling.feature`)
- docs: add ADR-0001 (error taxonomy decision) — first ADR, with the 0000 template
- docs: reorganize specs and BDD into a numbered paired layout (`docs/specs/NN-name.md` ↔ `tests/features/NN-name.feature`); BDD scenarios consolidated into `tests/features/` (`docs/features/` removed)
- docs: full update for the taxonomy (index, application, domain); frontend.md rewritten ~950 -> ~270 lines — file/config dumps replaced with pointers to the real files

## [0.9.1] - 2026-10-18

### Security

- fix(security): bump virtualenv to 21.14.8 via pre-commit 4.7.0, closing Dependabot alerts 2-5 (three high, one medium; vulnerable ranges <= 21.7.12)

### CI/CD

- fix(ci): ignore unmaintained zbus family advisories in deny.toml — RUSTSEC-2026-0370 (`zvariant`), RUSTSEC-2026-0371 (`zbus_names`), RUSTSEC-2026-0372 (`zvariant_derive`); merged into zbus 6.0, but latest stable tauri-plugin-opener (2.7.2) still requires zbus ^5.9 on Linux targets — no safe upgrade until opener 3.0 is stable; Linux-only transitives of a Windows-only binary

### Fixes

- fix(release): sync workspace version fields with the released 0.9.0 — the v0.9.0 release squash missed the version-bump commit, leaving main at 0.8.0

### Dependencies

- deps(tooling): pre-commit 4.6.2 -> 4.7.0
- deps(tooling): commitlint pre-commit hook v9.26.0 -> v9.27.0
- deps(docs): zensical 0.0.68 -> 0.0.70

### Chores

- chore: remove orphaned scripts/run-e2e.ps1 (runner for the Playwright E2E infrastructure removed in 0.9.0)

## [0.9.0] - 2026-10-05

### Features

- feat(frontend): shadcn/ui design system migration (Button, Card, Dialog, Toast, Switch, Label, Separator, Icons)
- feat(frontend): Toast Notifications v2 — stack (5 max), animations, progress bar, hover pause, action buttons, rich content, persist, 6 positions, full a11y
- feat(frontend): Settings page with theme selector (Light/Dark/System), persisted to config.toml
- feat(frontend): Playwright E2E tests (6 scenarios: list worlds, create backup, list backups, restore, delete, full flow)
- feat(frontend): Tauri commands `cmd_get_config` / `cmd_save_config` for theme persistence
- feat(infrastructure): `gen_test_worlds` example generating valid level.dat fixtures for E2E

### Improvements

- refactor(frontend): migrate from custom UI to shadcn/ui (Radix + Tailwind), remove inline SVGs
- refactor(frontend): replace `alert()` with toast notifications across all screens
- refactor(frontend): ThemeContext + ThemeProvider for instant light/dark switching via CSS variables
- refactor(frontend): AppLayout sidebar adds Settings navigation link
- test: frontend unit tests 24 → 40 (add ToastContainer, ToastContext, useToast, useTheme)
- test: add 6 Playwright E2E tests with `cargo tauri dev` webServer

### Fixes

- fix(frontend): dark mode hover visibility on cards (bg-muted/50 + border-primary)
- fix(frontend): toast auto-dismiss race conditions, proper cleanup on unmount

### Dependencies

- deps(frontend): add @radix-ui/react-\*, class-variance-authority, clsx, tailwind-merge, sonner, lucide-react
- deps(frontend): @playwright/test for E2E
- deps(frontend): React 19.3, React Router 7.18, TypeScript 6.0, Tailwind 4.3

### Documentation

- docs: update index.md, frontend.md, application.md with all new features
- docs: add specs/06-toast-notifications.md (SDD spec)
- docs: add tests/features/06-toast-notifications.feature (BDD Gherkin)

## [0.8.0] - 2026-09-29

### Features

- feat(frontend): add `cmd_get_backup_root` Tauri command returning configured backup root from config.toml
- feat(frontend): CreateBackup now shows real backup destination path from backend config

### Improvements

- refactor(ui): centralize color tokens in @theme, remove 18 lines redundant @layer utilities
- refactor(ui): add semantic .bg-overlay utility for modal backdrops (adapts light/dark)
- refactor(ui): fix dark mode card hover visibility (bg-muted/50 + border-primary instead of invisible shadows)
- refactor(ui): migrate inline SVGs to Lucide icons via wrapper component (tree-shaken)
- refactor(ui): update AppLayout logo text, remove version badge

### Fixes

- fix(frontend): eliminate 7 hardcoded color occurrences across Toast, ListBackups, CreateBackup, WorldList

### Dependencies

- deps(frontend): @tauri-apps/\* 2.11/2.7/2.5 → 2.12/2.8/2.6
- deps(frontend): React 19.2 → 19.3, React Router 7.18.3 → 7.18.4
- deps(frontend): lucide-react 1.48 → 1.49, TypeScript 6.0.2 → 6.0.3
- deps(docs): zensical 0.0.63 → 0.0.66

### Documentation

- docs(frontend): add semantic opacity utilities, cmd_get_backup_root, real backup path explanation
- docs: update index.md with dark mode hover, real path, standardized tokens
- docs(specs): note backup root comes from backend via cmd_get_backup_root

## [0.7.0] - 2026-09-20

### Features

- feat(frontend): implement Tauri + React + TypeScript MVP with 3 screens
  - WorldList: grid of world cards with icons, badges, version, "Ver backups" action
  - CreateBackup: world info, backup destination, loading/success/error states with retry
  - ListBackups: ordered by date desc, Restaurar/Deletar modals with confirmation
- feat(frontend): React Router v7 with nested routes, loaders, sidebar layout
- feat(frontend): Tailwind CSS v4 design system with semantic tokens, dark mode
- feat(frontend): Tauri IPC integration (5 commands, typed DTOs)
- feat(frontend): 24 frontend tests (Vitest + React Testing Library)

### Documentation

- docs: add complete Frontend section to docs/index.md
- docs: add docs/frontend.md with architecture, design system, routing, screens, IPC, testing
- docs: update README.md Frontend status to ✅, update test counts

### Fixes & CI

- fix(deny): add Unicode crate advisory ignores and license allowances for Tauri deps
- fix(pre-commit): cross-platform TypeScript check, CI Linux deps for pre-commit job
- ci: add Linux dependencies to workflows for Tauri GTK/GLib native deps

### Testing

- test: 24 frontend tests passing (Vitest + React Testing Library)
- test: all 226 backend tests passing (domain 78, application 15, infrastructure 135)

## [0.6.0] - 2026-09-07

### Features

- feat(nbt): add NbtError with safety limits (MAX_SIZE=10MB, MAX_DEPTH=128, MAX_COMPOUND_ENTRIES=100k, MAX_LIST_LENGTH=1M, MAX_STRING_LENGTH=1M)
- feat(nbt): add NbtTagType enum (0-12) with TryFrom<u8>, has_payload/is_container/is_array helpers
- feat(nbt): add NbtValue AST and NbtList wrapper preserving element_type for TAG_List
- feat(nbt): add LeReader<R: Read> with exact byte counting, offset tracking, from_le_bytes (zero deps)
- feat(nbt): add generic Parser with depth tracking (compound, list, array, primitive types)
- feat(nbt): add LevelDatHeader (8-byte LE: version + nbt_size) and LevelDatParser with nbt_size validation
- feat(nbt): add extract_world_version supporting TAG_Int_Array and TAG_List[TAG_Int] formats for lastOpenedWithVersion
- feat(nbt): add JSON serialization (to_json_simple + to_json_typed) behind serde feature gate
- feat(infrastructure): integrate NBT parser in FileWorldRepository::parse_level_dat_version (was stub)

### Documentation

- docs: add SDD spec for LE-NBT level.dat parser (docs/specs/05-nbt-leveldat-parser.md)
- docs: add BDD scenarios in Gherkin (tests/features/05-nbt-leveldat-parser.feature)
- docs: update Infrastructure layer status to include NBT Parser (115 tests)
- docs: update README.md and docs/index.md with NBT Parser section and test counts (208 total)
- docs: update domain.md with NBT integration section

### Testing

- test: 115 new tests in blockoria-infrastructure (104 NBT core + 11 JSON)
- test: all 208 workspace tests passing (78 domain + 15 app + 115 infra)

### Dependencies

- deps: upgrade dirs to v7

## [0.5.0] - 2026-08-31

### Features

- feat(infrastructure): add FileWorldRepository with explicit directory traversal (20 tests)
- feat(infrastructure): add FileBackupRepository with timestamp-based structure (20 tests)
- feat(infrastructure): add Config system with config.toml at %APPDATA%\Blockoria\config.toml
- feat(domain): add WorldLocation enum (Account|Shared) with 11 TDD tests
- feat(domain): add BackupTimestamp::from_filename_safe for filename-safe parsing
- feat(domain): add Ord impl for BackupTimestamp (sort backups by timestamp)
- feat(domain): add Default for WorldVersion ([0,0,0,0,0])
- feat(domain): add Hash impl for AccountId (HashMap key support)
- feat(domain): add From<io::Error> for DomainError (ergonomic error conversion)
- feat(application): update all 5 use cases and ports for WorldLocation

### Documentation

- docs: update domain.md with WorldLocation and BackupTimestamp changes
- docs: update application.md with WorldLocation in use cases signatures
- docs: update Infrastructure layer status to Implemented (41 tests)
- docs: update README.md and docs/index.md with Infrastructure status
- docs: correct Domain test count to 78 (66 unit + 12 doctests)
- docs: update workspace structure in README and docs

### CI/CD

- ci: fix cargo-deny license validation (AGPL-3.0 -> AGPL-3.0-only)
- ci: add MPL-2.0 to allowed licenses for option-ext dependency

### Dependencies

- deps: add toml for config parsing

## [0.4.0] - 2026-08-29

### Features

- feat(application): add complete Application layer with 5 use cases (14 tests)
- feat(application): add WorldRepository and BackupRepository ports
- feat(application): add util::copy_dir_all shared utility (used by create_backup and restore_backup)

### Documentation

- docs: add domain.md and application.md reference pages
- docs: update Application layer status to Implemented (5 use cases, 14 tests)
- docs: correct Domain test count to 65 (54 unit + 11 doctests)
- docs: add agent skills configuration (issue-tracker.md, domain.md)
- docs: update Application layer status to Implemented (5 use cases)
- docs: update workspace structure in README
- docs: correct Domain test count to 65 (54 unit + 11 doctests)

### CI/CD

- ci: upgrade cargo-deny action to v2 with rust-version: stable
- ci: optimize security audit with cargo-binstall (pre-built binaries)
- ci: add cargo report future-incompatibilities step
- ci: add concurrency with cancel-in-progress to security audit
- ci: fix security audit workflow job ID (security-audit) and name (Security Audit)
- ci: fix security workflow jq parsing for all JSON formats
- ci: add rust-toolchain.toml (stable channel with rustfmt, clippy)

### Dependencies

- deps: bump zensical to 0.0.57

## [0.3.0] - 2026-08-26

### Features

- feat(application): add blockoria-application crate with create_backup use case
- feat(application): add iterative copy_dir_all to prevent stack overflow
- feat(application): add 5 integration tests for backup creation

### Bug Fixes

- fix: cargo-deny license identifier (AGPL-3.0-or-later -> AGPL-3.0)
- fix: security audit workflow jq parsing for all JSON formats
- fix: cargo-binstall cache conflict by removing ~/.cargo/bin from cache

### CI/CD

- ci: upgrade cargo-deny action to v2 with rust-version: stable
- ci: optimize security audit with cargo-binstall (pre-built binaries)
- ci: add cargo report future-incompatibilities step
- ci: add concurrency with cancel-in-progress to security audit
- ci: add rust-toolchain.toml (stable channel with rustfmt, clippy)

### Documentation

- docs: update Application layer status to started (create_backup implemented)
- docs: correct Domain test count to 65 (54 unit + 11 doctests)
- docs: update next steps to reflect remaining Application work

## [0.2.0] - 2026-08-16

### Features

- feat: complete blockoria-domain with 8 VOs, 2 aggregates, 64 tests
- feat: add WorldFolderName, LevelName, WorldPath, AccountId, WorldVersion, WorldIconPath, BackupTimestamp, BackupPath VOs
- feat: add World and Backup aggregates
- feat: add DomainError enum with 8 variants
- docs: add README.md with project overview and legal disclaimer

### Bug Fixes

- fix: pre-commit hooks with uv venv
- fix: DCO check skips merge commits

### CI/CD

- ci: add unified CI workflow (fmt, check, test, clippy, doc, pre-commit)
- ci: set publish = false on all workspace crates
- ci: remove duplicate tests.yml workflow

### Documentation

- docs: simplify to Portuguese-only, clean zensical config
- docs: fix VO count to 8

## [0.1.0] - 2026-07-30

### Features

- chore: initial workspace setup with clean architecture
- feat(domain): add DomainError enum with Display and Error trait
- feat(domain): add WorldFolderName VO with validation
- feat(domain): add WorldPath VO with filesystem validation
- feat(domain): add LevelName VO with validation
- feat(domain): add WorldModel VOs (AccountId, WorldVersion, IconPath)
- feat(domain): add BackupTimestamp and BackupPath VOs
- feat(domain): complete Domain Layer for CreateBackup
- ci: add Tests & Quality and Security Audit workflows
