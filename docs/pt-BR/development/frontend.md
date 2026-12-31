---
icon: lucide/monitor
---

# Front-end (Tauri + React + TypeScript)

> Documentação técnica da interface gráfica do Blockoria para desenvolvedores.

## Arquitetura

O frontend é um **driving adapter** na arquitetura hexagonal:

``` mermaid
flowchart TB
    subgraph Frontend["React + TypeScript"]
        subgraph Screens["Screens"]
            WL["WorldList<br/>(Tela 1)"]
            CB["CreateBackup<br/>(Tela 2)"]
            LB["ListBackups<br/>(Tela 3)"]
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

9 comandos IPC (`cmd_list_worlds`, `cmd_create_backup`, `cmd_list_backups`, `cmd_restore_backup`, `cmd_delete_backup`, `cmd_get_backup_root`, `cmd_get_config`, `cmd_save_config`, `cmd_feature_flags`) — contratos completos na seção [Integração Tauri](#integração-tauri-ipc).

---

## Estrutura

```
app/
├── vite.config.ts          # Vite + React + Tailwind v4 (alias @/ via fileURLToPath)
├── vitest.config.ts        # Vitest + jsdom + RTL (mesmo alias)
├── components.json         # shadcn/ui config
└── src/
    ├── main.tsx            # Entry: ErrorBoundary → App
    ├── App.tsx             # ToastProvider (custom) → RouterProvider
    ├── router.tsx          # Rotas + errorElement (RouteError)
    ├── index.css           # Tailwind v4 theme (@theme) — fonte da verdade dos tokens
    ├── lib/utils.ts        # cn() = clsx + tailwind-merge
    ├── components/         # WorldList, CreateBackup, ListBackups, useToast,
    │   │                   # ToastContext, ToastContainer, Theme(.tsx/-Context),
    │   │                   # AppLayout, ErrorBoundary, ErrorScreen, RouteError
    │   └── ui/             # shadcn/ui: button, card, dialog, toast, switch,
    │                       # label, separator, Icons (Lucide), Toaster (sonner)
    ├── pages/              # WorldListPage, CreateBackupPage, ListBackupsPage, SettingsPage
    ├── test/setup.ts       # Vitest setup (mocka invoke + plugins Tauri)
    └── utils/
        ├── format.ts       # formatDate, formatVersion
        └── tauriError.ts   # getTauriError + humanMessage (spec 07)
```

---

## Toast Notifications — Uso Misto (Dead Code Parcial)

> **Atenção:** o projeto usa **dois sistemas de toast simultaneamente**. Isso é dead code parcial.

| Sistema                                | Onde é usado                           | Arquivo principal                                                      |
| -------------------------------------- | -------------------------------------- | ---------------------------------------------------------------------- |
| **Custom ToastContainer/ToastContext** | WorldList, CreateBackup, ErrorBoundary | `src/components/ToastContainer.tsx`, `src/components/ToastContext.tsx` |
| **Sonner** (via `toast` de `"sonner"`) | ListBackups, SettingsPage              | `src/components/ui/toast.tsx` (wrapper do Sonner)                      |

> **Dead code parcial:** existem dois sistemas de toast coexistindo. O custom (`ToastProvider` em `App.tsx`) é usado nas telas antigas; o Sonner (wrapper em `src/components/ui/toast.tsx`) é usado nas telas novas. Não há plano documentado de unificação.

---

## Roteamento (React Router v7)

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

Não usamos loaders — cada tela carrega seus dados no próprio componente (`useEffect` + `invoke`), com estados loading/error/empty. Crashes de rota/render são capturados pelo `errorElement`.

**Layout** (`AppLayout.tsx`): sidebar fixa (desktop) + header mobile, `NavLink` com estado ativo, `<Outlet />` no main.

---

## Telas (MVP)

| Tela         | Rota                               | Arquivos                                    | Command Tauri                                                 |
| ------------ | ---------------------------------- | ------------------------------------------- | ------------------------------------------------------------- |
| WorldList    | `/`                                | `WorldList.tsx` / `WorldListPage.tsx`       | `cmd_list_worlds`                                             |
| CreateBackup | `/world/:folderName/backup/create` | `CreateBackup.tsx` / `CreateBackupPage.tsx` | `cmd_list_worlds`, `cmd_get_backup_root`, `cmd_create_backup` |
| ListBackups  | `/world/:folderName/backups`       | `ListBackups.tsx` / `ListBackupsPage.tsx`   | `cmd_list_backups`, `cmd_restore_backup`, `cmd_delete_backup` |
| Settings     | `/settings`                        | `SettingsPage.tsx` + `Theme.tsx`            | `cmd_get_config`, `cmd_save_config`                           |

Comportamentos comuns: estados loading/empty/error com retry, navegação por teclado (`Escape` fecha modal/tela), toasts de sucesso/erro, mensagens de erro via `humanMessage(getTauriError(err))`.

---

## Integração Tauri (IPC) { #integração-tauri-ipc }

### Contrato de Erros (`CommandError`, spec 07 RF-03)

Todo command que falha **rejeita com um objeto** (não mais string de debug):

``` json
{ "code": "not_found", "message": "not found: backup" }
```

| Code         | Quando                                     | Mapeia de                                      |
| ------------ | ------------------------------------------ | ---------------------------------------------- |
| `not_found`  | Agregado procurado não existe              | `ApplicationError::NotFound`                   |
| `validation` | Regra de domínio violada                   | `ApplicationError::Validation` / `DomainError` |
| `storage`    | Falha de I/O real (permissão, disco, path) | `ApplicationError::Storage` / `io::Error`      |
| `config`     | Ler/gravar `config.toml`                   | `ApplicationError::Config`                     |
| `unknown`    | Fora da taxonomia (ex.: lock envenenado)   | `CommandError::unknown()`                      |

`message` permanece técnica (inglês, para log/debug). A tradução PT-BR é do frontend.

### Extração e Tradução (`src/utils/tauriError.ts`, RF-04)

``` typescript
export function getTauriError(error: unknown): TauriError
// Extrai { code, message } de qualquer rejeição do invoke() — NUNCA
// descarta o payload: shapes desconhecidos viram { code: 'unknown',
// message: <payload bruto> }.

export function humanMessage(error: TauriError): string
// Mapa PT-BR por code:
// not_found   → "Mundo ou backup não encontrado"
// validation  → "Dados inválidos"
// storage     → "Erro ao acessar arquivos (permissões ou disco)"
// config      → "Erro nas configurações"
// unknown     → "Erro desconhecido" (+ payload bruto como detalhe)
```

Uso: `humanMessage(getTauriError(err))` — padrão em toasts, banners e telas de erro. **Bugfix RF-05**: o WorldList usava `err instanceof Error` (sempre falso para a string do Tauri) e mostrava "Erro desconhecido" fixo — agora mostra a mensagem mapeada, com o payload bruto como linha de detalhe quando `unknown`.

### Crash de Render (RF-06)

- **`ErrorBoundary`** (classe) envolve o app no `main.tsx` — última linha de defesa para crashes fora do router
- **`RouteError`** é o `errorElement` da rota raiz — o React Router captura erros de rota/render primeiro
- Ambos renderizam o **`ErrorScreen`** compartilhado ("Algo deu errado" + Recarregar); o RouteError inclui o detalhe bruto do erro
- **Tela branca extinta**

### DTOs TypeScript (contrato do frontend)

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

// src-tauri/src/lib.rs (serializado para o frontend)
interface ConfigDto {
  theme: string  // 'light' | 'dark' | 'system'
}
```

### Invocação

``` typescript
import { invoke } from '@tauri-apps/api/core'

const worlds = await invoke<WorldSummaryDto[]>('cmd_list_worlds')

const result = await invoke<CreateBackupResponseDto>('cmd_create_backup', {
  worldFolderName: world.folder_name,   // camelCase → snake_case automático
  accountId: world.account_id,
})

await invoke('cmd_save_config', { config: { theme: 'dark' } })
```

> **Atenção**: os argumentos chegam ao Rust em **camelCase** (conversão automática do Tauri para `snake_case`).

---

## Comandos IPC (9 no total)

Contados em `src-tauri/src/lib.rs`:

| #   | Command               | Descrição                                                       |
| --- | --------------------- | --------------------------------------------------------------- |
| 1   | `cmd_list_worlds`     | Lista mundos → `WorldSummaryDto[]`                              |
| 2   | `cmd_create_backup`   | Cria backup → `CreateBackupResponseDto`                         |
| 3   | `cmd_list_backups`    | Lista backups → `BackupSummaryDto[]`                            |
| 4   | `cmd_restore_backup`  | Restaura backup → `RestoreBackupResponseDto`                    |
| 5   | `cmd_delete_backup`   | Deleta backup → `DeleteBackupResponseDto`                       |
| 6   | `cmd_get_backup_root` | Retorna backup_root configurado → `String`                      |
| 7   | `cmd_get_config`      | Retorna config (theme) → `ConfigDto`                            |
| 8   | `cmd_save_config`     | Salva config (theme) → `()`                                     |
| 9   | `cmd_feature_flags`   | Mapa resolvido de feature flags → `{ name: enabled }` (spec 08) |

---

## Testes

Vitest + React Testing Library + jsdom. Setup em `src/test/setup.ts` (mocka `@tauri-apps/api/core` e os plugins Tauri). O alias `@/` está configurado no `vitest.config.ts` via `fileURLToPath`.

Padrão obrigatório — blocos Given/When/Then comentados:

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

### Cobertura Unit

| Arquivo                 | Testes | Cenários                                                                          |
| ----------------------- | ------ | --------------------------------------------------------------------------------- |
| ToastContainer.test.tsx | 20     | Stack, animações, progress, hover pause, action, persist                          |
| ToastContext.test.tsx   | 9      | Create, dismiss, dismissAll, types, options                                       |
| useToast.test.tsx       | 4      | Hook usage, provider check                                                        |
| tauriError.test.ts      | 10     | Extração `{code, message}`, payload nunca descartado, mapa PT-BR (spec 07, RF-04) |
| WorldList.test.tsx      | 2      | Regressão RF-05: mensagem mapeada + payload bruto como detalhe                    |
| ErrorBoundary.test.tsx  | 2      | RF-06: throw de filho → fallback com Recarregar; filho são passa                  |
| **Total Unit**          | **47** |                                                                                   |

``` bash
cd app && bun run test         # 47 passed
cd app && bun run build        # TypeScript + Vite build OK
```

---

## Configuração

> **Fonte da verdade são os arquivos** — este doc não copia configs (cópia apodrece):

| Arquivo                     | O que define                                                                |
| --------------------------- | --------------------------------------------------------------------------- |
| `vite.config.ts`            | Plugins React/Tailwind, alias `@/` (`fileURLToPath`), dev server porta 1420 |
| `vitest.config.ts`          | jsdom, setup, alias `@/`, glob de testes                                    |
| `tsconfig.app.json`         | `verbatimModuleSyntax`, `moduleResolution: bundler`, strict                 |
| `components.json`           | shadcn/ui (style new-york, baseColor slate, aliases `@/`)                   |
| `src-tauri/tauri.conf.json` | `frontendDist: ../app/dist`, `devUrl: http://localhost:1420`, hooks bun     |
| `package.json`              | Dependências e scripts                                                      |

---

## Comandos de Desenvolvimento

``` bash
cd app && bun run dev         # Vite dev server (http://localhost:1420)
cargo tauri dev               # Rust + frontend + janela Tauri
cd app && bun run build       # dist/ para Tauri
cargo tauri build             # Bundle completo (MSI/EXE)

# Testes
cd app && bun run test        # Frontend (47 passed)
cargo test                    # Backend (237 passed)
```

---

## Referências

- [SDD Specs](specs/) — 01–04 telas, 05 NBT, 06 Toast, **07 Tratamento de Erros**
- [BDD Features](https://github.com/DandanLeinad/blockoria/tree/main/tests/features) — Cenários Gherkin
- [ADR-0001: Taxonomia de erros](../adr/0001-error-taxonomy.md)
- [Domain Docs](../development/domain.md) · [Application Docs](../development/application.md)
- [Tauri v2](https://tauri.app/v2/) · [React Router v7](https://reactrouter.com/) · [Tailwind v4](https://tailwindcss.com/docs) · [shadcn/ui](https://ui.shadcn.com/)
