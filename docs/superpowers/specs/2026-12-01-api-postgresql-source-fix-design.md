# API PostgreSQL Source Fix

## Intent

Ensure the next CloudMeet server release builds the API from source that uses PostgreSQL, matching the release Compose contract and the intended runtime architecture.

## Goals

- Verify API source configuration and runtime dependencies support PostgreSQL in the packaged executable JAR.
- Add or update focused regression checks so the API image cannot silently ship with SQLite configuration or without the PostgreSQL driver.
- Advance the server delivery source pin for `api` to the verified source commit.
- Preserve immutable per-service source pins and release provenance.

## Non-goals and safety boundaries

- Do not trigger a build, publish a release, deploy, or change the production host in this task.
- Do not migrate or delete the currently created SQLite database/volume. PostgreSQL migration needs its own data-preserving plan.
- Do not change unrelated services, API behavior, schema, credentials, or server firewall.

## Approaches considered

1. **Fix source and advance the delivery pin (selected):** verify PostgreSQL config/dependency in API source, add regression coverage, then update the server delivery source pin to the verified API commit. This makes future published images consistent while preserving provenance.
2. **Compose-only driver override:** rejected because the deployed image contains SQLite config/driver and lacks the PostgreSQL driver; runtime environment overrides cannot provide the missing JDBC implementation.
3. **Patch only API source:** rejected as incomplete because the server workflow builds from the immutable commit in `sources.json`; it would continue producing the old image until that pin advances.

## Design

Inspect the API repository history, Docker build context, packaged application configuration, and tests. Ensure the production JAR resolves `JITSI_MEET_DB_URL` to PostgreSQL by default (with `org.postgresql.Driver`) and packages the PostgreSQL JDBC runtime driver and required migration support. Add a focused test/build assertion against the produced artifact or source contract. Update only the API source commit in `deploy/skills/server-build-deploy/sources.json` after verifying the target commit. Run targeted API tests/package checks and deployment source-pin validation.

The existing production host remains on its current SQLite-backed API until a separately authorized release and migration plan is executed. Its anonymous volume and SQLite file must be preserved.

## Approval needed

Approve this design before implementation. The API source and delivery pin are separate repositories/worktrees; implementation must keep each repository's existing changes intact and must not commit or push without separate instruction.
