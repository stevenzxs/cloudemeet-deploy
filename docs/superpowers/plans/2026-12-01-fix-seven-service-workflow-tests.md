# Fix Seven-Service Workflow Tests Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Align the server workflow tests with the intentionally retained seven-service contract so the full test suite passes.

**Architecture:** Remove the obsolete assertion that requires `jitsi-mgr` in the latest historical allocation record. Keep all assertions that verify the current build, source lock, and release exclude `jitsi-mgr`.

**Tech Stack:** Python `unittest`, JSON fixtures, Git.

**Spec:** `docs/superpowers/specs/2026-12-01-fix-seven-service-workflow-test-design.md`

## Global Constraints

- Keep the server workflow at seven services; do not restore `jitsi-mgr`.
- Do not modify workflow behavior, `sources.json`, or `version-policy.json`.
- Remove only assertions coupled to the deleted `jitsi-mgr` historical field; retain current seven-service contract assertions.
- Do not dispatch build/publish/deploy or alter remote Git state.

## Review Focus

- Current workflow remains exactly seven services: existing `test_build_matrix_covers_all_services` and `test_publish_gated_and_sync_upload`.
- No `jitsi-mgr` build/release artifacts return: existing `test_current_build_and_release_contract_has_no_jitsi_mgr_artifacts` and `test_release_stages_install_assets_before_checksums`.
- Historical allocator records may have seven-service source maps: the modified regression test must not require the removed `jitsi-mgr` key.
- Source pins remain consistent: existing `test_source_pins_derive_from_sources_lock`.
- Whole server build/deploy skill contract remains valid: run the complete unittest suite.

---

### Task 1: Remove the stale `jitsi-mgr` history expectation

**Files:**
- Modify: `skills/server-build-deploy/tests/test_server_workflow.py` in `test_current_build_and_release_contract_has_no_jitsi_mgr_artifacts`

**Interfaces:**
- Consumes: the existing seven-service workflow and historical `version-policy.json` record.
- Produces: the same current-contract assertions, without indexing the removed `jitsi-mgr` key in the historical allocation record.

- [ ] **Step 1: Reproduce the failure**

Run from `skills/server-build-deploy`:

```powershell
python -m unittest tests.test_server_workflow.ServerWorkflowStructureTests.test_current_build_and_release_contract_has_no_jitsi_mgr_artifacts -v
```

Expected before the fix: `KeyError: 'jitsi-mgr'` at the old historical pin assertion.

- [ ] **Step 2: Remove only the stale assertion**

Delete the two-line assertion that reads `policy['last_allocation']['record']['request']['sources']['jitsi-mgr']` and compares it with the removed service's old SHA. Keep the existing `assertNotIn('jitsi-mgr', ...)` checks and all other test assertions unchanged.

- [ ] **Step 3: Run focused and full tests**

Run the focused test above, then:

```powershell
python -m unittest discover -s tests -v
```

Expected: focused test passes and all 31 tests pass.

- [ ] **Step 4: Check diff and commit**

Run `git diff --check`; confirm the only source change is deletion of the obsolete assertion. Commit locally with a conventional message. Do not push or dispatch a workflow.
