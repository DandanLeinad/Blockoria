---
icon: lucide/alert-triangle
---

# Problemas comuns

> Soluções para erros frequentes ao usar o Blockoria.

## "Erro ao carregar mundos"

| Causa                           | Solução                                  |
| ------------------------------- | ---------------------------------------- |
| Minecraft Bedrock não instalado | Instale pela Microsoft Store             |
| Nenhum mundo criado             | Crie um mundo no jogo e tente novamente  |
| Caminho do AppData alterado     | Rare; reinstale o Minecraft              |
| Permissão negada                | Execute como administrador (último caso) |

**Ação:** Clique em **Tentar novamente** (botão na tela de erro) após corrigir.

---

## "Mundo não encontrado" ao criar backup

O mundo pode ter sido:
- Movido ou renomeado fora do Blockoria
- Excluído no Minecraft
- Corrompido (pasta existe mas `level.dat` ausente)

**Ação:** Verifique no Minecraft se o mundo ainda existe. Clique **Atualizar** na tela principal.

---

## "Sem permissão para escrever no diretório de backup"

O Blockoria grava em `%APPDATA%\Blockoria\backups\`. Causas comuns:
- Antivírus bloqueando gravação
- Pasta `%APPDATA%` com permissões restritas
- Disco cheio

**Soluções:**
1. Adicione exceção no antivírus para `%APPDATA%\Blockoria\`
2. Verifique espaço em disco: `Win+R` → `cleanmgr`
3. Tente executar como administrador (último recurso)

---

## "Espaço insuficiente em disco"

Cada backup copia a pasta completa do mundo (pode ser centenas de MB).
**Soluções:**
- Delete backups antigos na tela **Backups**
- Libere espaço no disco onde `%APPDATA%` reside
- Mova a pasta de backups (não suportado nativamente; edite `config.toml` manualmente)

---

## Restauração não voltou ao estado esperado

Lembre-se: **a restauração sobrescreve arquivos**, não substitui a pasta inteira.
- Arquivos **novos** criados após o backup **permanecem** na pasta do mundo
- Arquivos **modificados** voltam à versão do backup
- Arquivos **excluídos** após o backup **não voltam** (o backup não apaga nada)

!!! warning "Faça backup manual antes de restaurar"

    Copie a pasta do mundo (`%APPDATA%\Minecraft Bedrock\Users\<id>\games\com.mojang\minecraftWorlds\<pasta>`) para outro local antes de restaurar.

---

## Tela branca / app não abre

1. Reinicie o PC
2. Reinstale o Blockoria (desinstale pelo Windows e instale o `.msi` mais recente)
3. Se persistir, abra uma [issue no GitHub](https://github.com/DandanLeinad/blockoria/issues/new?template=bug_report.md) com:
4. Versão do Windows (`Win+R` → `winver`)
5. Versão do Blockoria (rodapé da tela Settings)
6. Print do erro (se houver)

---

## Backups não aparecem na lista

- Verifique se está na conta correta (Conta vs Shared)
- Clique no botão **Atualizar** (ícone de seta circular) na tela de backups
- Confira se a pasta `backups/` existe em `%APPDATA%\Blockoria\`

---

## Tema não muda / não salva

- Verifique se `%APPDATA%\Blockoria\config.toml` é gravável
- Tente alternar: Claro → Escuro → Sistema → Claro
- Reinicie o app

---

## "Versão do mundo" mostra zeros `[0, 0, 0, 0, 0]`

O parser NBT não conseguiu ler o `level.dat` (corrompido ou formato inesperado).
- O mundo funciona no Minecraft? Se sim, é apenas exibição.
- Se o mundo não abre no jogo, pode estar corrompido.

---

## Erro não listado aqui

1. Copie a mensagem de erro completa (clique em "Tentar novamente" para ver detalhes)
2. Abra uma [issue no GitHub](https://github.com/DandanLeinad/blockoria/issues/new?template=bug_report.md) com:
3. Mensagem de erro
4. O que estava fazendo quando ocorreu
5. Versão do Windows e do Blockoria
6. Se possível, anexe o `level.dat` do mundo (sem dados pessoais)

---

**Anterior:** [Backup e restauração](backup-and-restore.md) | **Início:** [Instalação](installation.md)
