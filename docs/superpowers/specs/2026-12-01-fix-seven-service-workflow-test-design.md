# Design: Keep server workflow tests aligned with seven-service scope

## Intent

Make the server workflow test suite pass for the intentionally reduced seven-service contract, without reintroducing `jitsi-mgr` into source pins, build artifacts, install templates, or publication.

## Evidence and constraints

- Commit `ea9fc03` intentionally removed `jitsi-mgr` from server build and install workflows.
- The current workflow and `sources.json` both define seven services.
- The test `test_current_build_and_release_contract_has_no_jitsi_mgr_artifacts` correctly checks the present seven-service contract, but also incorrectly asserts a historical `jitsi-mgr` pin exists in `version-policy.json`'s last-allocation record.
- Preserve existing test coverage for the seven-service contract; remove only obsolete assertions coupled to the deleted service/history field.
- Do not edit workflow behavior, restore `jitsi-mgr`, alter version policy/history, or dispatch build/publish/deploy.

## Approaches

1. **Remove stale `jitsi-mgr` historical assertion only (selected):** Keep assertions that workflow, builder, sources, and release have no `jitsi-mgr`; remove the impossible requirement that the last allocation's source map contains `jitsi-mgr`. Smallest change and preserves current contract coverage.
2. Rewrite the whole test around dynamically derived history: broader refactor with no added value for this stale assertion; rejected as unnecessary.
3. Restore an eight-service workflow: contradicts the explicit current seven-service scope; rejected.

## Design

Delete the single obsolete assertion that indexes `policy['last_allocation']['record']['request']['sources']['jitsi-mgr']` and expects the old commit. Retain the remaining test checks that explicitly ensure the current workflow has no `jitsi-mgr` artifacts. Run the full server-build-deploy unittest suite and `git diff --check`.

## Non-goals

No changes to build/publish workflow, source pins, version allocation policy, any service set, remote git state, or GitHub Actions runs.
