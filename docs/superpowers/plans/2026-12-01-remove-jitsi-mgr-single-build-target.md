# Remove jitsi-mgr from Single-Build Target Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Remove the retired `jitsi-mgr` server target from the current single-build workflow while preserving the seven active server targets and Electron/Android targets.

**Architecture:** Update the single-build skill's current service inventory, locked source map, target validation, and patch release artifact handling to support image-based active server targets only. Update tests to assert the retired target is rejected while active server/client target contracts remain unchanged. Preserve historical records outside the current skill contract.

**Tech Stack:** Python, Bash, GitHub Actions YAML, JSON, unittest.

**Spec:** Approved in conversation: remove jitsi-mgr from the current single-build skill, source map, target validation, patch release logic, and tests; retain seven server services, Electron/Android targets, and historical release records.

## Global Constraints

- Active server targets are `gateway`, `app-web`, `api`, `web`, `prosody`, `jicofo`, and `jvb`.
- Preserve `electron` and `android` client targets.
- Remove only the current single-build jitsi-mgr JAR/UI artifact path; preserve unrelated historical records.
- Do not build, publish, or deploy.

## Review Focus

- Target validation rejects `jitsi-mgr` while accepting every active server/client target; pin in workflow and skill contract tests.
- Patch request source pin validation requires only active server source identities; pin in patch-release tests.
- Active server publication remains image archive + evidence and client release behavior remains unchanged; run existing patch release tests.
- Unsupported jitsi-mgr artifact bundles fail safely without publishing; pin with a negative publish test.

---

### Task 1: Remove jitsi-mgr from target and source contracts

**Files:**
- Modify: `skills/single-build-deploy/SKILL.md`
- Modify: `skills/single-build-deploy/sources.json`
- Modify: `.github/workflows/build-single.yml`
- Test: `skills/single-build-deploy/tests/test_workflow_structure.py`
- Test: `skills/single-build-deploy/tests/test_skill_contract.py`

**Interfaces:**
- Consumes the existing workflow target list and source-lock JSON.
- Produces the seven active server targets plus unchanged `electron` and `android` client targets.

- [ ] **Step 1: Add failing assertions** for exact target inventory, absent jitsi-mgr source pin/target, and unchanged client targets.
- [ ] **Step 2: Run focused tests** and verify they fail against the current eight-server-target contract.
- [ ] **Step 3: Update skill documentation, source lock, and workflow dispatch/build conditions** to remove only the jitsi-mgr target.
- [ ] **Step 4: Run focused target/skill tests** and verify they pass.

### Task 2: Remove jitsi-mgr patch artifact branch

**Files:**
- Modify: `skills/single-build-deploy/tools/patch_release.py`
- Modify: `skills/single-build-deploy/scripts/package.sh`
- Test: `skills/single-build-deploy/tests/test_patch_release.py`
- Test: `skills/single-build-deploy/tests/test_skill_contract.py`

**Interfaces:**
- Consumes patch requests validated against Task 1's active service inventory.
- Produces only existing image-target publishing behavior for active server services; client publishing remains unchanged.

- [ ] **Step 1: Add failing tests** asserting jitsi-mgr is unsupported, active server artifact contracts remain image-based, and a fabricated JAR/UI bundle cannot be published.
- [ ] **Step 2: Run focused patch-release tests** and verify they expose the current jitsi-mgr branch.
- [ ] **Step 3: Remove the manager-only packaging/publish path and set server service validation to the seven active image services.**
- [ ] **Step 4: Run all single-build tests** and verify active server and client publication tests pass.

### Task 3: Final contract audit

**Files:**
- Verify: `skills/single-build-deploy/**`

**Interfaces:**
- Consumes the active target contract and image-only server patch release behavior from Tasks 1–2.

- [ ] **Step 1: Search current skill files for jitsi-mgr** and confirm remaining occurrences are only negative tests, or remove stale operational references.
- [ ] **Step 2: Run the full single-build test suite, syntax checks, and `git diff --check`.**
- [ ] **Step 3: Review the final diff and report test evidence; do not trigger workflows or remote operations.**
