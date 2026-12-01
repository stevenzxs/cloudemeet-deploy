# Remove jitsi-mgr from Server Build and First-Install Skills

## Intent

Synchronize the `server-build-deploy` and `first-install` skill packages with the
CloudMeet server inventory after `jitsi-mgr` was removed, so current builds and
fresh installs no longer require or start it.

## Goals and boundaries

- Update current operational documentation, scripts, templates/assets and
  contract tests within those two skill packages to describe the seven
  remaining services.
- Remove current release/install dependencies on the jitsi-mgr image, UI,
  database and key material.
- Preserve historical design/release records and references in unrelated skills
  or workflows; this is not a repository-wide historical rewrite.
- Do not build, publish, deploy, or operate a server as part of this change.

## Approaches

1. **Update only the two SKILL.md files:** smallest diff, but leaves executable
   scripts, Compose templates and tests requiring the removed service. Rejected
   because the skill would become internally inconsistent.
2. **Update the two skill packages end-to-end (recommended):** adjust their
   current instructions, bundled workflow/build/install assets and tests so the
   seven-service contract is consistent. Leave historical records and other
   skills untouched. This matches the requested scope and prevents false
   references from remaining operational.
3. **Remove every jitsi-mgr reference repository-wide:** maximally broad, but
   would rewrite historical evidence and unrelated workflows. Rejected as
   unnecessary and risky.

## Design

Use approach 2. Treat the remaining server inventory as `gateway`, `app-web`,
`api`, `web`, `prosody`, `jicofo`, and `jvb`. In `server-build-deploy`, remove
jitsi-mgr from source/version inventories, build/publish matrices, packaging,
Compose, release assets, installation instructions, and associated tests. In
`first-install`, update the seven-service bundle and rendered Compose contracts,
and remove management-UI-specific installation/reachability checks while
retaining applicable web/API, TLS, signaling, and media checks.

The builder should inspect actual package contents and test contracts before
editing, run focused and full tests for both packages, and report any
jitsi-mgr references that are intentionally retained as historical or external.
