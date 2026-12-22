---
icon: lucide/hard-drive
---

# Backup e restauração

> Guia para usuários finais: como criar, listar, restaurar e apagar backups dos seus mundos.

## Visão geral

O Blockoria cria backups **versionados**: cada backup é uma cópia completa da pasta do mundo em um diretório próprio com timestamp. A estrutura no disco:

```
%APPDATA%\Blockoria\backups\
  <account_id ou "Shared">\
    <folder_name_do_mundo>_\
      2025-01-15T14-30-00Z\
        level.dat
        levelname.txt
        world_icon.jpeg
        db\ ...
      2025-01-16T09-15-00Z\
        ...
```

## Criar backup

1. Na tela inicial (**Mundos**), localize o mundo desejado
2. Clique em **Criar backup** (ícone `+` no card do mundo)
3. Confira o mundo, o tipo (Conta/Compartilhado) e a versão
4. O caminho do backup é mostrado — clique em **Criar Backup**
5. Aguarde a conclusão; ao terminar, aparecem:
   - Pasta do backup (clicável para abrir no Explorer)
   - Data/hora formatada
   - Botões: **Ver backups** / **Criar outro**

!!! note "Backup é cópia completa"
    Cada backup copia **todos os arquivos** da pasta do mundo (`level.dat`, `db/`, `world_icon.jpeg`, etc.). Backups antigos não são alterados nem removidos automaticamente.

## Listar backups

1. Na tela de backup (após criar) ou clicando **Ver backups** no card do mundo
2. A lista mostra cards ordenados por data (mais recente primeiro)
3. Cada card exibe:
   - Ícone do mundo (ou placeholder)
   - Data/hora formatada (pt-BR)
   - Versão do mundo no momento do backup
   - Botão **Abrir pasta** (ícone de link externo) — abre no Explorer
   - Botão **Restaurar** (ícone de seta circular)
   - Botão **Deletar** (ícone de lixeira)

## Restaurar backup

!!! danger "Restauração sobrescreve"
    A restauração **copia os arquivos do backup por cima dos arquivos atuais do mundo**.
    - **Não cria cópia de segurança** do estado atual antes de restaurar
    - **Não remove arquivos novos** que existam na pasta do mundo e não estavam no backup
    - A ação **não pode ser desfeita** pelo Blockoria

Fluxo:
1. Na lista de backups, clique em **Restaurar** no backup desejado
2. Leia o modal de confirmação:
   - Mostra o nome do mundo e a data do backup
   - Aviso: "Esta ação **NÃO PODE** ser desfeita"
3. Confirme clicando em **Restaurar** (botão vermelho)
4. Aguarde; ao terminar, aparece toast "Backup restaurado com sucesso!" e a tela fecha

## Apagar backup

1. Na lista de backups, clique no ícone de **lixeira** no card do backup
2. Confirme no modal: "Tem certeza que deseja deletar o backup de <data>?"
3. Confirme em **Deletar** (botão vermelho)
4. O backup some da lista e o toast "Backup deletado com sucesso!" aparece

!!! note "Exclusão é permanente"
    Backups deletados **não vão para a Lixeira do Windows** e não podem ser recuperados pelo Blockoria.

## Abrir pasta do backup

- Na lista de backups, clique no ícone de **link externo** (seta saindo de caixa) no canto do card
- Abre o Explorer do Windows direto na pasta daquele backup (`.../backups/<conta>/<mundo>_<timestamp>/`)
- Útil para copiar arquivos manualmente ou inspecionar o conteúdo

## Tema (claro/escuro/sistema)

1. No menu lateral, clique em **Configurações** (ícone de engrenagem)
2. Em **Tema**, escolha:
   - **Claro** — sempre claro
   - **Escuro** — sempre escuro
   - **Sistema** — segue a configuração do Windows
3. A mudança é imediata e salva automaticamente em `%APPDATA%\Blockoria\config.toml`

## Onde ficam os backups

Padrão: `%APPDATA%\Blockoria\backups\`

Estrutura por conta/mundo:
```
backups\
  123456789012345678\          ← ID da conta Microsoft (ou "Shared")
    aaaaaaaaaaa_\
      2025-01-15T14-30-00Z\    ← timestamp ISO 8601 (UTC)
        level.dat
        levelname.txt
        world_icon.jpeg
        db\
```

O caminho exato é mostrado na tela de **Criar backup** antes de confirmar.

---

**Anterior:** [Instalação](installation.md) | **Próximo:** [Problemas comuns](troubleshooting.md)
