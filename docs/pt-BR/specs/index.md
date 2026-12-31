---
icon: lucide/file-text
---

# Especificações (SDD)

Lista de especificações por feature, numeradas na ordem de implementação.

| Spec                            | Título                                             | Status          | Implementada em                                         |
| ------------------------------- | -------------------------------------------------- | --------------- | ------------------------------------------------------- |
| [01](01-list-worlds.md)         | Listar Mundos (Tela 1 de 3)                        | ✅ Implementada | `WorldListPage`                                         |
| [02](02-create-backup.md)       | Criar Backup (Tela 2 de 3)                         | ✅ Implementada | `CreateBackupPage`                                      |
| [03](03-restore-backup.md)      | Restaurar Backup (Tela 3 de 3)                     | ✅ Implementada | `ListBackupsPage`                                       |
| [04](04-delete-backup.md)       | Deletar Backup (Operação extra)                    | ✅ Implementada | `ListBackupsPage`                                       |
| [05](05-nbt-leveldat-parser.md) | LE-NBT Parser para level.dat (Minecraft Bedrock)   | ✅ Implementada | `blockoria-infrastructure/src/nbt/`                     |
| [06](06-toast-notifications.md) | Toast Notifications System (v2)                    | ✅ Implementada | `ToastContext` + `ToastContainer`                       |
| [07](07-error-handling.md)      | Tratamento de Erros — Taxonomia, Contrato IPC e UX | ✅ Implementada | `ApplicationError`, `CommandError`, `tauriError.ts`     |
| [08](08-feature-flags.md)       | Feature Flags — Mecanismo e Ciclo de Vida          | ✅ Implementada | `FeatureFlags`, `CodeFeatureFlags`, `cmd_feature_flags` |

> **Convenção:** NN-<kebab-name>.md ↔ [`tests/features/NN-<kebab-name>.feature`](https://github.com/DandanLeinad/blockoria/tree/main/tests/features) (BDD).
> Status: ✅ Implementada | 🔄 Em progresso | 📋 Proposta | ❌ Substituída.
