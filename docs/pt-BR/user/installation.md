---
icon: lucide/download
---

# Instalação

> Guia para usuários finais: como baixar, instalar e executar o Blockoria pela primeira vez.

## Requisitos

- Windows 10 (versão 1903 ou superior) ou Windows 11
- Minecraft Bedrock Edition instalado (pela Microsoft Store)
- Pelo menos um mundo criado no Minecraft

## Baixar

1. Acesse a página de [Releases no GitHub](https://github.com/DandanLeinad/blockoria/releases)
2. Baixe o arquivo `Blockoria_<versao>_x64_en-US.msi` (ou `.exe` se disponível)
3. Execute o instalador e siga as telas padrão

!!! note "Sem instalador assinado"
    O Blockoria é um projeto open-source sem certificado de assinatura de código. O Windows SmartScreen pode avisar "O Windows protegeu o seu PC". Clique em "Mais informações" → "Executar mesmo assim".

## Primeiro uso

1. Abra o Blockoria pelo menu Iniciar ou atalho na área de trabalho
2. Na tela inicial, a lista de mundos será carregada automaticamente
3. Se nenhum mundo aparecer:
   - Verifique se o Minecraft Bedrock está instalado
   - Confira se existem mundos criados no jogo
   - Clique em **Atualizar** (ícone de seta circular) no canto superior direito

## Onde ficam os arquivos

| Item | Localização |
|------|-------------|
| Executável | `%LOCALAPPDATA%\Blockoria\` (instalação por usuário) |
| Configuração | `%APPDATA%\Blockoria\config.toml` |
| Backups | `%APPDATA%\Blockoria\backups\` |
| Logs | Console (não há arquivo de log persistente) |

## Desinstalação

Use "Adicionar ou remover programas" do Windows e procure por "Blockoria". A desinstalação **não remove** seus backups nem a configuração — eles ficam em `%APPDATA%\Blockoria\`.

---

**Próximo:** [Backup e restauração](backup-and-restore.md) — criar, listar, restaurar, apagar, abrir pasta.
