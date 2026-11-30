# Jitsi Meet main build source migration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Merge the CloudMeet host-transfer feature into `release-11248`, promote the result to `main`, and pin server-build Actions to the resulting immutable source commit.

**Architecture:** Preserve history with a normal merge and create `main` at the exact merge SHA without force-push. Update only `web.commit` in the deploy repository's `sources.json`, then verify source-lock tests, default branch and workflow before deleting obsolete origin branches.

**Tech Stack:** Git, GitHub CLI/API, GitHub Actions, Python unittest.

**Spec:** `docs/superpowers/specs/2026-11-30-jitsi-meet-main-build-source-design.md`

## Global Constraints

- Never force-push, rewrite history, or bypass branch protections.
- Do not delete or modify official `upstream` branches or tracking refs.
- Do not alter unrelated origin branches, tags, or other service pins.
- Preserve the server build's immutable SHA checkout and identity assertions.
- Do not build/publish images or deploy servers in this task.
- Delete old origin branches only after main/default/workflow/source-pin verification.

## Review Focus

- The feature commit must be a descendant of the exact `release-11248` base before merge; verify graph ancestry before operating.
- `main` must not exist with unrelated history; verify remote refs before creating, and never force update.
- Workflow changes on main must remain valid and enabled; inspect `.github/workflows` in the merged tree and verify GitHub Actions recognizes it.
- The deploy `sources.json` update must change only `services.web.commit` to the exact merge SHA; test all other service pins remain unchanged.
- Old branches must remain until GitHub default branch is main and both remote main and deploy pin are verified; confirm exact refs immediately before deletion.

---

### Task 1: Merge feature into release line and create main

**Files:** None.

- [ ] Inspect `jitsi-meet` status, local/remote branch SHAs, GitHub default branch, ancestry, branch protections, and existing origin refs. Preserve any dirty/untracked user files and stop if affected state is unexpected.
- [ ] Create an isolated worktree at `origin/release-11248` on a new integration branch. Confirm feature commit `e92f3b2050de8e19886ab95ffa1fa723c4177ee3` is based on the release tip and contains the intended change.
- [ ] Merge the feature branch with a normal non-fast-forward merge; inspect diff and run targeted config tests/lint available in `jitsi-meet`.
- [ ] Push the merged release branch without force. Create `main` at that exact merge SHA only if `origin/main` does not exist; push without force. If it exists, require it to be an ancestor or stop for a decision.
- [ ] Verify `origin/release-11248` and `origin/main` point to the intended merge SHA and workflow file is present on main.

### Task 2: Update deploy source lock

**Files:**
- Modify: `skills/server-build-deploy/sources.json`
- Test: `skills/server-build-deploy/tests/test_server_workflow.py`

- [ ] In an isolated deploy worktree based on current `origin/main`, add/update a focused test asserting `services.web.commit` equals the exact Task 1 merge SHA and all other source pins are unchanged.
- [ ] Run `python -m unittest skills.server-build-deploy.tests.test_server_workflow` and confirm the new assertion fails against the prior SHA.
- [ ] Change only `services.web.commit` to the verified merge SHA.
- [ ] Re-run `python -m unittest skills.server-build-deploy.tests.test_server_workflow` and full `python -m unittest discover -s skills/server-build-deploy/tests -p 'test_*.py'`; require all pass.
- [ ] Inspect `git diff --check` and JSON diff, commit, and push deploy `main` following repository process. Do not run `build-server.yml` or publish images.

### Task 3: Switch default branch and clean obsolete refs

**Files:** None.

- [ ] Set `stevenzxs/jitsi-meet` GitHub default branch to `main` using authenticated GitHub tooling. If unavailable or blocked, stop; do not delete old branches.
- [ ] Verify GitHub reports default `main`, main points at the intended merge SHA, and Actions workflow is available/recognized on main. Verify deploy `origin/main` source lock matches that SHA.
- [ ] Immediately re-check exact refs, then delete only `origin/release-11248` and `origin/feat/host-transfer-reclaim-default-on`. Preserve other origin refs and all upstream refs.
- [ ] Delete matching local branches only if not checked out and fully merged; otherwise leave them and report.
- [ ] Verify remote/local branch inventory, default branch, source pin, clean worktree state, and no unintended ref changes.
