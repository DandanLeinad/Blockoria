---
icon: lucide/file-text
---

# Specifications (SDD)

List of specifications by feature, numbered in order of implementation.

| Spec                            | Title                                           | Status         | Implemented in                                          |
| ------------------------------- | ----------------------------------------------- | -------------- | ------------------------------------------------------- |
| [01](01-list-worlds.md)         | List Worlds (Screen 1 of 3)                     | ✅ Implemented | `WorldListPage`                                         |
| [02](02-create-backup.md)       | Create Backup (Screen 2 of 3)                   | ✅ Implemented | `CreateBackupPage`                                      |
| [03](03-restore-backup.md)      | Restore Backup (Screen 3 of 3)                  | ✅ Implemented | `ListBackupsPage`                                       |
| [04](04-delete-backup.md)       | Delete Backup (Extra Operation)                 | ✅ Implemented | `ListBackupsPage`                                       |
| [05](05-nbt-leveldat-parser.md) | LE-NBT Parser for level.dat (Minecraft Bedrock) | ✅ Implemented | `blockoria-infrastructure/src/nbt/`                     |
| [06](06-toast-notifications.md) | Toast Notifications System (v2)                 | ✅ Implemented | `ToastContext` + `ToastContainer`                       |
| [07](07-error-handling.md)      | Error Handling — Taxonomy, IPC Contract and UX  | ✅ Implemented | `ApplicationError`, `CommandError`, `tauriError.ts`     |
| [08](08-feature-flags.md)       | Feature Flags — Mechanism and Lifecycle         | ✅ Implemented | `FeatureFlags`, `CodeFeatureFlags`, `cmd_feature_flags` |

> **Convention:** NN-<kebab-name>.md ↔ [`tests/features/NN-<kebab-name>.feature`](https://github.com/DandanLeinad/blockoria/tree/main/tests/features) (BDD).
> Status: ✅ Implemented | 🔄 In progress | 📋 Proposed | ❌ Superseded.
