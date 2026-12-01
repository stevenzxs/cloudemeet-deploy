# CloudMeet Single Build Deploy Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restore the self-contained `skills/single-build-deploy` implementation required by `build-single.yml`, and document its build, publication, and separately authorized single-service deployment.

**Architecture:** Restore the self-contained single-build toolchain from its last complete repository implementation, then reconcile its inputs and contracts with the current `.github/workflows/build-single.yml`. Keep client helper files only where the unchanged workflow references them; do not widen the skill's service-only operating scope. The server build workflow and `server-build-deploy` subtree are protected and must remain byte-for-byte unchanged.

**Tech Stack:** Markdown, Python 3, Node.js 22, Bash, GitHub Actions, Docker/GHCR, GitHub CLI, SSH, Docker Compose.

**Spec:** `docs/superpowers/specs/2026-12-01-single-service-patch-build-deploy-design.md`

## Global Constraints

- Reuse `.github/workflows/build-single.yml` for one server target and its `patch.N` identity; do not consume a new joint `rN` revision.
- Use the selected destination `skills/single-build-deploy`; the skill frontmatter name is `cloudmeet-single-build-deploy`.
- Do not modify `.github/workflows/build-server.yml` or any file under `skills/server-build-deploy/`.
- Reconcile restored files with current `build-single.yml`; do not assume historical versions remain compatible without tests.
- Do not cover electron/android patch delivery, rebuild all services, change the server baseline, clean up resources, or perform unrelated upgrades.
- Require separate explicit authorization for publishing and for server deployment.
- Deploy using the verified patch digest and existing Compose project; do not update other services or delete data/volumes.
- Stop on mismatches or health failures; do not clean volumes or roll back automatically.

## Review Focus

- Invalid or non-server `target`: skill must restrict selection to the eight server targets and stop before publication.
- Missing/mismatched base revision, `material_commit`, or source pin: skill must stop rather than guess or build.
- Publication not explicitly authorized: workflow must remain non-publishing.
- Unverified run, architecture, Release, image digest, or artifact: do not proceed to deployment.
- Missing deployment authorization, ambiguous server/instance, or failed health check: do not change other services or perform destructive recovery.

---

### Task 1: Restore and reconcile single-build implementation

**Files:**
- Restore: `skills/single-build-deploy/**` from commit `c771d4f` where required by current workflow references (including legacy client helper files because the unchanged workflow still exposes client targets).
- Modify only if required: files under `skills/single-build-deploy/` and `.github/workflows/build-single.yml`.
- Protected: `.github/workflows/build-server.yml`, `skills/server-build-deploy/**`.

**Interfaces:**
- Consumes: `.github/workflows/build-single.yml` inputs and output contracts; the approved design.
- Produces: runnable self-contained workflow dependencies for the existing single-target build/publish workflow.

- [ ] **Step 1: Write failing workflow dependency checks**

Restore and run the committed `test_patch_release.py`, `test_workflow_structure.py`, and client tests as the contract suite; add any regression assertion required by differences between current workflow and that last complete resource snapshot. Assert that the protected server workflow subtree is unchanged.

- [ ] **Step 2: Run it to verify it fails**

Run the focused single-build tests before restoring files.
Expected: FAIL because the referenced single-build toolchain is absent.

- [ ] **Step 3: Restore missing single-build resources**

Restore the required self-contained scripts, configs, pinned sources, Dockerfiles/templates, and tests from `c771d4f`; preserve the historical `patch_release.py` implementation and reconcile only demonstrated incompatibilities with current workflow. Client helpers remain only because current workflow still routes client targets to them; this skill's documented operating scope remains server services. Do not copy or alter `server-build-deploy` files.

- [ ] **Step 4: Run focused tests**

Run the single-build Python tests, Node client tests, and shell syntax check.
Expected: PASS; every workflow dependency exists and behavior agrees with its contract.

- [ ] **Step 5: Verify protected server workflow boundary**

Compare `.github/workflows/build-server.yml` and `skills/server-build-deploy/**` with `HEAD`.
Expected: no differences.

### Task 2: Add the operational skill and deployment procedure

**Files:**
- Create: `skills/single-build-deploy/SKILL.md`

**Interfaces:**
- Consumes: current `build-single.yml` and the tested single-build resource contracts.
- Produces: skill frontmatter `name: cloudmeet-single-build-deploy`; server-only `patch.N` workflow and separately authorized, digest-pinned deployment instructions.

- [ ] **Step 1: Add contract assertions** for skill name, server-only scope, patch allocation, distinct publish/deploy authorization, image digest verification, target-only Compose update, health gate, and non-destructive stop conditions.
- [ ] **Step 2: Run the assertions before writing the skill**; Expected: FAIL because `SKILL.md` is absent.
- [ ] **Step 3: Write the skill** with exact workflow inputs, eight server targets, base/source/architecture/run verification, required server profile and instance confirmation, read-only preflight, explicit deployment authorization, digest-pinned update of only the requested Compose service, and health/report gates. No client publishing, volume deletion, or automatic rollback.
- [ ] **Step 4: Run focused skill and workflow tests**; Expected: PASS.
- [ ] **Step 5: Confirm no Actions run, publication, SSH session, commit, or push occurred; confirm protected server files remain unchanged.**
