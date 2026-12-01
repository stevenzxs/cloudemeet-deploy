# Single-Service Patch Uses GitHub Main Implementation Plan

> **For agentic workers:** implement task-by-task and run the specified tests after each task.

**Goal:** Make single-service patches build from the target source repository's GitHub `main`, while automatically binding the deployment configuration to the workflow's own commit.

**Architecture:** The workflow runs only from the deployment repository's `main` and uses `github.sha` as its deployment-material identity. It resolves the selected service repository from the source manifest, checks out that repository's `main`, records the resolved SHA in the patch allocation and build evidence, and builds from that exact checkout. Keep unrelated service source identities in the patch record unchanged.

**Tech Stack:** GitHub Actions YAML, Python, Bash, unittest, GitHub CLI.

## Global Constraints

- Do not compare a local service checkout with GitHub `main`.
- Keep exact resolved source SHA in patch records and build evidence for reproducibility.
- Preserve patch numbering, base-release proof, digest verification, and target-only deployment.
- Do not weaken publication artifact integrity or deployment health gates.
- Do not trigger a production build/deploy until the compatible workflow is available on deployment `main`.

## Review Focus

- Non-main workflow dispatch must stop before publication.
- Moving `main` between resolution and checkout must not change the built SHA.
- Allocation, build evidence, OCI revision label, and published image must all bind to the same resolved SHA.
- Only the selected service's source identity changes; all other identities remain as configured.
- Existing single-target publish/deploy scope and digest pinning remain intact.

---

### Task 1: Add source-resolution and material-identity contract tests

**Files:** `skills/single-build-deploy/tests/test_workflow_structure.py`, `skills/single-build-deploy/tests/test_patch_release.py`, `skills/single-build-deploy/tests/test_skill_contract.py`.

- [ ] Assert workflow runs from `refs/heads/main`, does not request `material_commit`, and resolves service repo `main` to a full SHA.
- [ ] Assert patch allocation accepts and records the resolved target source SHA.
- [ ] Assert build evidence and publish validation use that same SHA.
- [ ] Assert skill describes intent-as-authorization and no repeated confirmation for supplied values.
- [ ] Run focused tests and confirm the new expectations fail against the current implementation.

### Task 2: Resolve source main and deployment commit in workflow

**Files:** `.github/workflows/build-single.yml`.

- [ ] Remove manual `material_commit` input; use the checked-out workflow SHA as deployment configuration identity.
- [ ] Reject dispatch unless `github.ref == refs/heads/main`.
- [ ] Resolve the selected source repository from `sources.json`, fetch its `main`, checkout the fetched commit, and expose its full SHA as a job output.
- [ ] Feed that exact SHA to allocation and every service/client build path; do not re-resolve later.
- [ ] Keep publication controlled by `publish_images` derived from the user's explicit requested operation.

### Task 3: Bind patch allocation and service build to resolved main SHA

**Files:** `skills/single-build-deploy/tools/patch_release.py`, `skills/single-build-deploy/scripts/package.sh`, related tests.

- [ ] Add a required target-source SHA input to allocation and replace only the selected target in recorded source identities.
- [ ] Make the build script use the resolved target SHA rather than the checked-in source pin, while retaining the source manifest repository URL.
- [ ] Verify checkout HEAD, OCI revision label, build evidence, and patch record all equal the resolved SHA.
- [ ] Keep non-target source identities unchanged.
- [ ] Run focused Python tests and shell syntax checks.

### Task 4: Update skill guidance and verify end-to-end contracts

**Files:** `skills/single-build-deploy/SKILL.md`, installed skill copy if maintained from this repository, affected tests.

- [ ] Document GitHub `main` as source of truth and automatic workflow SHA binding.
- [ ] Treat explicit “build and publish” / “deploy to host” wording as authorization for those named actions.
- [ ] Ask once for all truly missing or ambiguous inputs; retrieve values from GitHub/current release/server config when possible.
- [ ] Run the full single-build test suite, YAML/workflow checks, `git diff --check`, and review deployment-only scope.
- [ ] Do not deploy until this workflow change is on deployment repository `main`; then resume the already-requested app-web patch using source main and the verified server target.
