---
icon: lucide/download
---

# Instalação

> Guia para usuários finais: como baixar, instalar e executar o Blockoria pela primeira vez.

!!! warning "Projeto em desenvolvimento"
    O Blockoria **ainda não possui releases/binários prontos** (`.msi`, `.exe`, `.zip`).
    Está em desenvolvimento ativo — para usar, compile e rode localmente (veja abaixo).
    Não há releases na página do GitHub; ignore links de download por enquanto.

## Requisitos

- Windows 10 (versão 1903 ou superior) ou Windows 11
- Minecraft Bedrock Edition instalado (pela Microsoft Store)
- Pelo menos um mundo criado no Minecraft
- **Rust toolchain** (stable) + **Bun** — veja [Configuração de desenvolvimento](../development/testing.md#frontend-typescript)

## Como rodar (desenvolvimento)

```bash
# 1. Clone o repositório
git clone https://github.com/DandanLeinad/blockoria.git
cd blockoria

# 2. Instale dependências do frontend
cd app && bun install && cd ..

# 3. Rode em modo desenvolvimento (compila Rust + sobe frontend Vite + abre janela Tauri)
cargo tauri dev
```

> O comando `cargo tauri dev` compila o backend Rust, sobe o Vite dev server (porta 1420) e abre a janela Tauri com hot-reload no frontend.

## Build de produção (gera binários)

```bash
# Gera instalador .msi / .exe em src-tauri/target/release/bundle/
cargo tauri build
```

> O build de produção gera instalador `.msi` (Windows) em `src-tauri/target/release/bundle/msi/`.
> **Ainda não há releases publicados** — rode `cargo tauri build` localmente se quiser testar o instalador.

## Primeiro uso

1. Abra o Blockoria (via `cargo tauri dev` ou instalador `.msi` gerado)
2. Na tela inicial, a lista de mundos será carregada automaticamente
3. Se nenhum mundo aparecer:
   - Verifique se o Minecraft Bedrock está instalado
   - Confira se existem mundos criados no jogo
   - Clique em **Atualizar** (ícone de seta circular) no canto superior direito

## Onde ficam os arquivos (durante desenvolvimento)

> **Atualmente (desenvolvimento):** o app roda via `cargo tauri dev` e armazena dados em:
> `C:\Users\<seu_usuario>\AppData\Roaming\Blockoria\` (ou `%APPDATA%\Blockoria\`)
> - `config.toml` — configuração (tema, etc.)
> - `backups/` — backups dos mundos

> **Executável (dev `cargo tauri dev`):** `src-tauri/target/debug/blockoria-tauri.exe`

> **No futuro (instalador .msi):** o executável instalado vai para `%LOCALAPPDATA%\Programs\Blockoria\` (padrão Tauri/MSI).
> Configuração e backups **sempre** vão em `%APPDATA%\Blockoria\` (Roaming), independente de como o app foi instalado.

## Desinstalação

Use "Adicionar ou remover programas" do Windows e procure por "Blockoria". A desinstalação **não remove** seus backups nem a configuração — eles ficam em `%APPDATA%\Blockoria\`.

---

**Próximo:** [Backup e restauração](backup-and-restore.md) — criar, listar, restaurar, apagar, abrir pasta.
