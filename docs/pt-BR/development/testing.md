---
icon: lucide/flask-conical
---

# Testes

> Comandos de teste do projeto.

## Backend (Rust)

``` bash
# Todos os testes do workspace
cargo test --workspace

# Por crate
cargo test -p blockoria-domain        # 66 unit + 12 doctests = 78
cargo test -p blockoria-application   # 21
cargo test -p blockoria-infrastructure # 141 (unit + integration + contract)

# Integração (filesystem real)
cargo test -p blockoria-infrastructure --test integration_tests

# Doctests
cargo test --workspace --doc
```

## Frontend (TypeScript)

``` bash
cd app

# Unit tests (Vitest + React Testing Library)
bun run test            # 47 passed

# Type check
bun run typecheck       # tsc -b

# Lint
bun run lint
```

## CI (GitHub Actions)

O workflow `ci.yml` roda em `push` e `pull_request` para `main`:

| Job          | Comando                                                                                                                                   |
| ------------ | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `quality`    | `cargo fmt --all --check`, `cargo clippy --workspace --all-targets --features rfd/gtk3 -- -D warnings`, `cargo doc --workspace --no-deps` |
| `tests`      | `cargo test --workspace --all-targets`, `cargo test --workspace --doc`                                                                    |
| `pre-commit` | `pip install zensical && zensical build --clean --strict`                                                                                 |

### Pre-commit hooks (`.pre-commit-config.yaml`)

| Hook         | Comando                                                                     |
| ------------ | --------------------------------------------------------------------------- |
| `rustfmt`    | `cargo fmt --all --check`                                                   |
| `clippy`     | `cargo clippy --workspace --all-targets --features rfd/gtk3 -- -D warnings` |
| `yamllint`   | `yamllint .`                                                                |
| `typescript` | `bun run --cwd app typecheck`                                               |

---

**Anterior:** [Infraestrutura](infrastructure.md) | **Início:** [Arquitetura](architecture.md)
