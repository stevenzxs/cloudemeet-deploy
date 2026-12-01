# SDD ledger — plan: docs/superpowers/plans/2026-12-01-remove-jitsi-mgr-from-server-install-skills.md

- Ruling: Update `.github/workflows/build-server.yml` although it is outside the two skill directories — it is the live build/release entrypoint those skills describe; leaving its eight-item matrix would still checkout/build the removed service and publish an inconsistent bundle. Cost if wrong: scope includes the current workflow file, but no unrelated workflow or historical artifact.
- Ruling: Preserve the old `jitsi-mgr` pin under `skills/server-build-deploy/config/version-policy.json:last_allocation.record.request.sources` — it is immutable allocation audit evidence, not the current source lock; current inventory is `sources.json`. Cost if wrong: a broad text search still sees this historical identifier.
- Task 1: implementation and focused tests complete; final full suite pending.
- Task 2: implementation and focused tests complete; final full suite pending.
- Task 3: in progress.
