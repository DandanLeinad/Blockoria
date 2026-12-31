<!-- markdownlint-disable-file MD033 MD041 -->
<div align="center">

# Blockoria

**Faça backup e restaure seus mundos do Minecraft Bedrock no Windows.**

[English](README.md) · **Português** · [Documentação (pt-BR)](https://dandanleinad.github.io/Blockoria/pt-br/)

[![CI](https://github.com/DandanLeinad/Blockoria/actions/workflows/ci.yml/badge.svg)](https://github.com/DandanLeinad/Blockoria/actions/workflows/ci.yml)
[![License: AGPL-3.0-or-later](https://img.shields.io/badge/license-AGPL--3.0--or--later-blue)](LICENSE)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078d6)

</div>

> [!CAUTION]
> NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.

![Lista de mundos no Blockoria](docs/assets/screenshots/worlds.png)

> [!WARNING]
> O Blockoria está em desenvolvimento inicial. Restaurar **sobrescreve** os arquivos do mundo e não cria uma cópia de segurança antes.
> Feche o Minecraft e copie a pasta do mundo para outro lugar antes de restaurar.

## O que ele faz

- Encontra seus mundos, das contas Microsoft e da pasta compartilhada
- Cria backups identificados por data e hora
- Lista, restaura e apaga backups
- Temas claro, escuro e do sistema

A interface do app está, por enquanto, **apenas em português do Brasil**.

## Como funciona

O backup é uma cópia simples da pasta do mundo, sem compactação. Restaurar copia esses arquivos de volta por cima do mundo. Arquivos criados depois do backup não são removidos.

## Como usar

Ainda não há instalador, então é preciso compilar a partir do código.

**Requisitos:** Windows 10/11, [Rust](https://rustup.rs) (stable), [Bun](https://bun.sh),
[pré-requisitos do Tauri](https://tauri.app/start/prerequisites/) e a CLI do Tauri (`cargo install tauri-cli`).

```powershell
git clone https://github.com/DandanLeinad/Blockoria.git
cd Blockoria
bun install --cwd app
cargo tauri dev
```

## Onde ficam os arquivos

| O quê                | Pasta                                |
| -------------------- | ------------------------------------ |
| Mundos do Minecraft  | `%APPDATA%\Minecraft Bedrock\Users\` |
| Backups do Blockoria | `%APPDATA%\Blockoria\backups\`       |

## Para desenvolvedores

Núcleo em Rust dividido em camadas (domínio, aplicação, infraestrutura), com Tauri 2 e React por cima.

```text
app/         interface em React + TypeScript
src-tauri/   comandos do Tauri
crates/      domínio, aplicação, infraestrutura
docs/        documentação, specs e ADRs
tests/       cenários BDD (Gherkin)
```

```powershell
cargo test --workspace     # backend
bun run --cwd app test     # frontend
```

Veja mais na [documentação (pt-BR)](https://dandanleinad.github.io/Blockoria/pt-br/) e no [changelog](CHANGELOG.md).

## Licença

[AGPL-3.0-or-later](LICENSE).

> [!CAUTION]
> NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.
