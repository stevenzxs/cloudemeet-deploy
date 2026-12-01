# Remove jitsi-mgr from Server Build and First-Install Skills Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the current server-build and first-install skill packages consistently build, publish, and install the seven remaining CloudMeet services without jitsi-mgr dependencies.

**Architecture:** Update the existing `server-build-deploy` operational package and its tests to produce a seven-image release with no manager UI/database/key requirements. Update `first-install` bundle contracts and validation to consume that seven-service release. Preserve historical documents and unrelated skills/workflows.

**Tech Stack:** Bash, Python, GitHub Actions YAML, Docker Compose, Markdown, Python unittest/pytest as used by the repository.

**Spec:** `docs/superpowers/specs/2026-12-01-remove-jitsi-mgr-from-server-install-skills-design.md`

## Global Constraints

- Current service inventory is `gateway`, `app-web`, `api`, `web`, `prosody`, `jicofo`, and `jvb`.
- Update only current operational content and tests in `skills/server-build-deploy` and `skills/first-install`.
- Preserve historical design/release records and unrelated skills/workflows.
- Do not build, publish, deploy, or operate a server.

## Review Focus

- Source pins, version policy and build matrices contain exactly seven services; assert inventory equality and no `jitsi-mgr` target in current contracts.
- Release assets include no manager UI/JAR and still include all seven image evidence records; assert expected asset set.
- Compose has exactly seven application services plus only their required infrastructure (e.g. API PostgreSQL); test exact app-service set and remove the manager database/volume.
- First-install accepts valid seven-service bundles and rejects manager-dependent/eight-service assumptions; test bundle and rendered Compose validation.
- Generic reachability/acceptance checks remain complete without management-UI-specific probes; assert retained web/API, TLS, signaling and media checks.

---

### Task 1: Update server-build-deploy inventory and build/release contract

**Files:**
- Modify: `skills/server-build-deploy/SKILL.md`
- Modify: `skills/server-build-deploy/sources.json`
- Modify: `skills/server-build-deploy/config/version-policy.json`
- Modify: `skills/server-build-deploy/tools/build-service.sh`
- Modify: `skills/server-build-deploy/templates/compose.yaml`
- Modify: `skills/server-build-deploy/INSTALL.md`
- Modify: related release templates, workflow and package-generation files identified by tests/search
- Test: `skills/server-build-deploy/tests/test_server_workflow.py`

**Interfaces:**
- Consumes the current seven service source pins and server workflow inputs.
- Produces a release inventory and artifact manifest containing exactly the seven server images, with no jitsi-mgr UI/JAR/database/key assets.

- [ ] **Step 1: Add failing contract assertions** for exact seven-image inventory, no manager target/source pin, no manager UI release asset, and no manager service/database/volume in Compose or install instructions.
- [ ] **Step 2: Run focused server workflow tests** and verify they fail on the current eight-service assumptions.
- [ ] **Step 3: Update current operational files and generators** to remove jitsi-mgr build, publication, static UI, DB, key, and asset requirements; retain the API's independent PostgreSQL service/volume.
- [ ] **Step 4: Run focused server-build tests** and verify all expected seven-service contracts pass.

### Task 2: Update first-install seven-service bundle contract

**Files:**
- Modify: `skills/first-install/SKILL.md`
- Modify: `skills/first-install` bundle verification/install scripts and templates identified by inspection
- Test: `skills/first-install/tests/test_skill_boundary.py`
- Test: other first-install contract tests found during inspection

**Interfaces:**
- Consumes the seven-service release bundle from Task 1: seven image identities, Compose configuration and checksums.
- Produces installation preflight and startup validation for exactly the seven services.

- [ ] **Step 1: Add failing tests** that a seven-service inventory is accepted, an obsolete manager dependency is not required, rendered Compose matches the seven apps, and retained TLS/web/API/signaling/media checks remain required.
- [ ] **Step 2: Run focused first-install tests** and verify they fail against the current eight-service assumptions.
- [ ] **Step 3: Update first-install instructions and validators** to remove manager artifacts, manager DB/key setup and management UI reachability, without weakening unrelated installation authorization or safety gates.
- [ ] **Step 4: Run focused first-install tests** and verify the seven-service contract passes.

### Task 3: Cross-package verification and reference audit

**Files:**
- Verify: `skills/server-build-deploy/**`
- Verify: `skills/first-install/**`

**Interfaces:**
- Consumes the seven-service release/install contracts from Tasks 1 and 2.
- Historical and unrelated references are allowed only outside the two current operational packages, or where explicitly identified as non-operative compatibility notes.

- [ ] **Step 1: Run both complete test suites** using the repository-documented commands and record summaries.
- [ ] **Step 2: Search current files in both skill packages** for `jitsi-mgr`; inspect each match and remove stale operational dependencies while preserving any explicitly justified historical note.
- [ ] **Step 3: Run formatting/syntax checks and `git diff --check`**; verify no workflow, image build, release, deployment or server operation was triggered.
- [ ] **Step 4: Review final diff** against the spec and report intentionally retained references and test evidence.
