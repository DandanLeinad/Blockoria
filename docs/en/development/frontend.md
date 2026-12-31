---
icon: lucide/monitor
---

# Front-end (Tauri + React + TypeScript)

> Technical documentation of Blockoria's graphical interface for developers.

## Architecture

The frontend is a **driving adapter** in the hexagonal architecture:

``` mermaid
flowchart TB
    subgraph Frontend["React + TypeScript"]
        subgraph Screens["Screens"]
            WL["WorldList<br/>(Screen 1)"]
            CB["CreateBackup<br/>(Screen 2)"]
            LB["ListBackups<br/>(Screen 3)"]
        end

        subgraph Router["React Router v7<br/>Nested routes, errorElement, useNavigate, useParams"]
        end

        WL --> Router
        CB --> Router
        LB --> Router
    end

    Router -->|invoke()| IPC["Tauri IPC"]
    IPC --> Tauri["Tauri Commands<br/>(src-tauri/src/lib.rs)"]
    Tauri --> App["blockoria-application<br/>(Use Cases)"]
```

9 IPC commands (`cmd_list_worlds`, `cmd_create_backup`, `cmd_list_backups`, `cmd_restore_backup`, `cmd_delete_backup`, `cmd_get_backup_root`, `cmd_get_config`, `cmd_save_config`, `cmd_feature_flags`) — full contracts in the [Tauri Integration](#tauri-integration-ipc) section.

---

## Structure

``` text
app/
├── vite.config.ts          # Vite + React + Tailwind v4 (alias @/ via fileURLToPath)
├── vitest.config.ts        # Vitest + jsdom + RTL (same alias)
├── components.json         # shadcn/ui config
└── src/
    ├── main.tsx            # Entry: ErrorBoundary → App
    ├── App.tsx             # ToastProvider (custom) → RouterProvider
    ├── router.tsx          # Routes + errorElement (RouteError)
    ├── index.css           # Tailwind v4 theme (@theme) — source of truth for tokens
    ├── lib/utils.ts        # cn() = clsx + tailwind-merge
    ├── components/         # WorldList, CreateBackup, ListBackups, useToast,
    │   │                   # ToastContext, ToastContainer, Theme(.tsx/-Context),
    │   │                   # AppLayout, ErrorBoundary, ErrorScreen, RouteError
    │   └── ui/             # shadcn/ui: button, card, dialog, toast, switch,
    │                       # label, separator, Icons (Lucide), Toaster (sonner)
    ├── pages/              # WorldListPage, CreateBackupPage, ListBackupsPage, SettingsPage
    ├── test/setup.ts       # Vitest setup (mocks @tauri-apps/api/core and Tauri plugins)
    └── utils/
        ├── format.ts       # formatDate, formatVersion
        └── tauriError.ts   # getTauriError + humanMessage (spec 07)
```

---

## Toast Notifications — Mixed Usage (Partial Dead Code)

> **Attention:** the project uses **two toast systems simultaneously**. This is partial dead code.

| System                                   | Where used                             | Main file                                                              |
| ---------------------------------------- | -------------------------------------- | ---------------------------------------------------------------------- |
| **Custom ToastContainer/ToastContext**   | WorldList, CreateBackup, ErrorBoundary | `src/components/ToastContainer.tsx`, `src/components/ToastContext.tsx` |
| **Sonner** (via `toast` from `"sonner"`) | ListBackups, SettingsPage              | `src/components/ui/toast.tsx` (Sonner wrapper)                         |

> **Partial dead code:** two toast systems coexist. The custom (`ToastProvider` in `App.tsx`) is used by older screens; Sonner (wrapper in `src/components/ui/toast.tsx`) is used by newer screens. No documented unification plan.

---

## Routing (React Router v7)

``` tsx
// src/router.tsx
export const router = createBrowserRouter([
  {
    path: '/',
    element: (
      <ThemeProvider>
        <ToastProvider>        {/* custom ToastContext */}
          <AppLayout />
        </ToastProvider>
      </ThemeProvider>
    ),
    errorElement: <RouteError />,   // spec 07, RF-06
    children: [
      { index: true, element: <WorldListPage /> },
      { path: 'world/:folderName/backup/create', element: <CreateBackupPage /> },
      { path: 'world/:folderName/backups', element: <ListBackupsPage /> },
      { path: 'settings', element: <SettingsPage /> },
    ],
  },
])
```

We don't use loaders — each screen loads its own data in the component (`useEffect` + `invoke`), with loading/error/empty states. Route/render crashes are captured by `errorElement`.

**Layout** (`AppLayout.tsx`): fixed sidebar (desktop) + mobile header, `NavLink` with active state, `<Outlet />` in main.

---

## Screens (MVP)

| Screen       | Route                              | Files                                       | Tauri Command                                                 |
| ------------ | ---------------------------------- | ------------------------------------------- | ------------------------------------------------------------- |
| WorldList    | `/`                                | `WorldList.tsx` / `WorldListPage.tsx`       | `cmd_list_worlds`                                             |
| CreateBackup | `/world/:folderName/backup/create` | `CreateBackup.tsx` / `CreateBackupPage.tsx` | `cmd_list_worlds`, `cmd_get_backup_root`, `cmd_create_backup` |
| ListBackups  | `/world/:folderName/backups`       | `ListBackups.tsx` / `ListBackupsPage.tsx`   | `cmd_list_backups`, `cmd_restore_backup`, `cmd_delete_backup` |
| Settings     | `/settings`                        | `SettingsPage.tsx` + `Theme.tsx`            | `cmd_get_config`, `cmd_save_config`                           |

Common behaviors: loading/empty/error states with retry, keyboard navigation (`Escape` closes modal/screen), success/error toasts, error messages via `humanMessage(getTauriError(err))`.

---

## Tauri Integration (IPC) { #tauri-integration-ipc }

### Error Contract (`CommandError`, spec 07 RF-03)

Every failing command **rejects with an object** (no more debug string):

``` json
{ "code": "not_found", "message": "not found: backup" }
```

| Code         | When                                      | Maps from                                      |
| ------------ | ----------------------------------------- | ---------------------------------------------- |
| `not_found`  | Searched aggregate doesn't exist          | `ApplicationError::NotFound`                   |
| `validation` | Domain rule violated                      | `ApplicationError::Validation` / `DomainError` |
| `storage`    | Real I/O failure (permission, disk, path) | `ApplicationError::Storage` / `io::Error`      |
| `config`     | Read/write `config.toml`                  | `ApplicationError::Config`                     |
| `unknown`    | Outside taxonomy (e.g. poisoned lock)     | `CommandError::unknown()`                      |

`message` remains technical (English, for log/debug). PT-BR translation is frontend's responsibility.

### Extraction and Translation (`src/utils/tauriError.ts`, RF-04)

``` typescript
export function getTauriError(error: unknown): TauriError
// Extracts { code, message } from any invoke() rejection — NEVER
// discards the payload: unknown shapes become { code: 'unknown',
// message: <raw payload> }.

export function humanMessage(error: TauriError): string
// PT-BR map by code:
// not_found   → "Mundo ou backup não encontrado"
// validation  → "Dados inválidos"
// storage     → "Erro ao acessar arquivos (permissões ou disco)"
// config      → "Erro nas configurações"
// unknown     → "Erro desconhecido" (+ raw payload as detail)
```

Usage: `humanMessage(getTauriError(err))` — pattern in toasts, banners and error screens. **Bugfix RF-05**: WorldList used `err instanceof Error` (always false for Tauri's string) and showed fixed "Erro desconhecido" — now shows mapped message, with raw payload as detail line when `unknown`.

### Render Crash (RF-06)

- **`ErrorBoundary`** (class) wraps app in `main.tsx` — last line of defense for crashes outside router
- **`RouteError`** is root route's `errorElement` — React Router captures route/render errors first
- Both render shared **`ErrorScreen`** ("Something went wrong" + Reload); RouteError includes raw error detail
- **Blank screen eliminated**

### TypeScript DTOs (frontend contract)

``` typescript
// src/components/WorldList.tsx
export interface WorldSummaryDto {
  folder_name: string
  level_name: string
  version: [number, number, number, number, number]
  is_shared: boolean
  account_id: string | null
  icon_path: string | null
}

// src/components/ListBackups.tsx
interface BackupSummaryDto {
  backup_path: string
  icon_path: string | null
  timestamp: string
  world_folder_name: string
  world_version: [number, number, number, number, number]
}

// src/components/CreateBackup.tsx
interface CreateBackupResponseDto {
  backup_path: string
  timestamp: string
  world_folder_name: string
}

// src-tauri/src/lib.rs (serialized to frontend)
interface ConfigDto {
  theme: string  // 'light' | 'dark' | 'system'
}
```

### Invocation

``` typescript
import { invoke } from '@tauri-apps/api/core'

const worlds = await invoke<WorldSummaryDto[]>('cmd_list_worlds')

const result = await invoke<CreateBackupResponseDto>('cmd_create_backup', {
  worldFolderName: world.folder_name,   // camelCase → snake_case automatic
  accountId: world.account_id,
})

await invoke('cmd_save_config', { config: { theme: 'dark' } })
```

> **Attention**: arguments arrive at Rust in **camelCase** (Tauri automatic conversion to `snake_case`).

---

## IPC Commands (9 total)

Counted in `src-tauri/src/lib.rs`:

| #   | Command               | Description                                               |
| --- | --------------------- | --------------------------------------------------------- |
| 1   | `cmd_list_worlds`     | Lists worlds → `WorldSummaryDto[]`                        |
| 2   | `cmd_create_backup`   | Creates backup → `CreateBackupResponseDto`                |
| 3   | `cmd_list_backups`    | Lists backups → `BackupSummaryDto[]`                      |
| 4   | `cmd_restore_backup`  | Restores backup → `RestoreBackupResponseDto`              |
| 5   | `cmd_delete_backup`   | Deletes backup → `DeleteBackupResponseDto`                |
| 6   | `cmd_get_backup_root` | Returns configured backup_root → `String`                 |
| 7   | `cmd_get_config`      | Returns config (theme) → `ConfigDto`                      |
| 8   | `cmd_save_config`     | Saves config (theme) → `()`                               |
| 9   | `cmd_feature_flags`   | Resolved feature flag map → `{ name: enabled }` (spec 08) |

---

## Tests

Vitest + React Testing Library + jsdom. Setup in `src/test/setup.ts` (mocks `@tauri-apps/api/core` and Tauri plugins). The `@/` alias is configured in `vitest.config.ts` via `fileURLToPath`.

Required pattern — commented Given/When/Then blocks:

``` tsx
it('given a structured rejection when loading fails then shows the mapped human message', async () => {
  // Given
  vi.mocked(invoke).mockRejectedValue({ code: 'storage', message: 'permission denied' })

  // When
  render(<WorldList />)

  // Then
  await waitFor(() => {
    expect(screen.getByText('Erro ao carregar mundos')).toBeInTheDocument()
  })
})
```

### Unit Coverage

| File                    | Tests  | Scenarios                                                                         |
| ----------------------- | ------ | --------------------------------------------------------------------------------- |
| ToastContainer.test.tsx | 20     | Stack, animations, progress, hover pause, action, persist                         |
| ToastContext.test.tsx   | 9      | Create, dismiss, dismissAll, types, options                                       |
| useToast.test.tsx       | 4      | Hook usage, provider check                                                        |
| tauriError.test.ts      | 10     | `{code, message}` extraction, payload never discarded, PT-BR map (spec 07, RF-04) |
| WorldList.test.tsx      | 2      | RF-05 regression: mapped message + raw payload as detail                          |
| ErrorBoundary.test.tsx  | 2      | RF-06: child throw → fallback with Reload; child passes through                   |
| **Total Unit**          | **47** |                                                                                   |

``` bash
cd app && bun run test         # 47 passed
cd app && bun run build        # TypeScript + Vite build OK
```

---

## Configuration

> **Files are the source of truth** — this doc doesn't copy configs (a copy rots):

| File                        | Defines                                                                    |
| --------------------------- | -------------------------------------------------------------------------- |
| `vite.config.ts`            | React/Tailwind plugins, `@/` alias (`fileURLToPath`), dev server port 1420 |
| `vitest.config.ts`          | jsdom, setup, `@/` alias, test glob                                        |
| `tsconfig.app.json`         | `verbatimModuleSyntax`, `moduleResolution: bundler`, strict                |
| `components.json`           | shadcn/ui (style new-york, baseColor slate, aliases `@/`)                  |
| `src-tauri/tauri.conf.json` | `frontendDist: ../app/dist`, `devUrl: http://localhost:1420`, bun hooks    |
| `package.json`              | Dependencies and scripts                                                   |

---

## Development Commands

``` bash
cd app && bun run dev         # Vite dev server (http://localhost:1420)
cargo tauri dev               # Rust + frontend + Tauri window
cd app && bun run build       # dist/ for Tauri
cargo tauri build             # Full bundle (MSI/EXE)

# Tests
cd app && bun run test        # Frontend (47 passed)
cargo test                    # Backend (237 passed)
```

---

## References

- [SDD Specs](specs/) — 01–04 screens, 05 NBT, 06 Toast, **07 Error Handling**
- [BDD Features](https://github.com/DandanLeinad/blockoria/tree/main/tests/features) — Gherkin scenarios
- [ADR-0001: Error taxonomy](../adr/0001-error-taxonomy.md)
- [Domain Docs](domain.md) · [Application Docs](application.md)
- [Tauri v2](https://tauri.app/v2/) · [React Router v7](https://reactrouter.com/) · [Tailwind v4](https://tailwindcss.com/docs) · [shadcn/ui](https://ui.shadcn.com/)
