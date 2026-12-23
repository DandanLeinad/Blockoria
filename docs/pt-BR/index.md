---
icon: lucide/database-backup
hide:
  - toc
  - navigation
---

# Blockoria

> Gerenciador de backups de mundos **Minecraft Bedrock Edition** para Windows 10/11.
> Interface gráfica nativa, backups versionados, restauração direta.

!!! warning "Aviso Legal"
    **NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.**
    Este é um projeto open-source independente, desenvolvido como hobby/estudo.

!!! warning "⚠️ Desenvolvimento Inicial — Risco na Restauração"
    O Blockoria está em desenvolvimento ativo. A **restauração sobrescreve os arquivos do mundo** sem criar cópia de segurança prévia e **não remove arquivos novos** que existam no destino. Faça seus próprios backups manuais antes de restaurar.

## O que faz

- **Lista mundos** detectados automaticamente em `%APPDATA%\Minecraft Bedrock\`
- **Cria backups** versionados com timestamp (pasta por mundo + data/hora)
- **Restaura** copiando os arquivos do backup para a pasta do mundo (sobrescreve)
- **Apaga backups** antigos
- **Abre a pasta do backup** no Explorer
- **Tema** claro/escuro/sistema, persistido

## Primeiros passos

- [Instalação](user/installation.md) — baixar, requisitos e primeiro uso
- [Backup e restauração](user/backup-and-restore.md) — criar, listar, restaurar, apagar, abrir pasta
- [Desenvolver](development/architecture.md) — arquitetura, domínio, aplicação, frontend

---

**Licença:** AGPL-3.0-or-later — [Código no GitHub](https://github.com/DandanLeinad/blockoria)

**Mantenedor:** Daniel Silva — [danielcontato.dev@gmail.com](mailto:danielcontato.dev@gmail.com)
