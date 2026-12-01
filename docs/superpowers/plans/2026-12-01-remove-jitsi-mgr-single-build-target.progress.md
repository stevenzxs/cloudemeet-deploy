# SDD ledger — plan: docs/superpowers/plans/2026-12-01-remove-jitsi-mgr-single-build-target.md

- Ruling: Extend the plan to include `config/docker-compose.yml` and its contract test — user explicitly added this runtime Compose file, and it held the same retired service/database/UI dependencies; API PostgreSQL remains required. Cost if wrong: runtime Compose is now in scope beyond the original skill-package file list.
- Ruling: Do not use the provided SDD Bash helper — it is not executable through the current Windows Bash path convention (`D:/...` is not found); maintain this ledger directly. Cost if wrong: helper-managed task briefs and automatic ledger validation are unavailable.
- Task 1: completed inline; target inventory is seven server services plus electron/android; targeted tests green.
- Task 2: completed inline; manager artifact branch removed and unsupported targets rejected before publication; full suite green.
- Task 3: final verification in progress.
