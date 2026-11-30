# Host transfer and creator reclaim default-on Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Enable host transfer and creator reclaim by default for CloudMeet source and fresh standard deployments, then deliver and verify the complete installed Android/Electron flow, fixing defects until acceptance passes.

**Architecture:** Keep authority in API/Prosody and use Web/native clients only to initiate and securely receive/recover credentials. Stage source defaults and dependency gates first, then produce pinned artifacts and validate the installed pair in a disposable meeting. Existing instances and administrator recovery remain unchanged/off.

**Tech Stack:** Jitsi Meet Web JavaScript, Prosody Lua, CloudMeet deploy Python/shell/YAML, Android React Native/Java/Kotlin, Electron, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-11-30-host-transfer-reclaim-default-on-design.md`

## Global Constraints

- Server is authoritative; client role state/UI never grants authority.
- Transfer/reclaim require authenticated XMPP sessions, durable API fences, strict private TLS, independent creator capability, rotation and revocation.
- Missing secrets, TLS trust, plugin/configuration or client support fail closed.
- Administrator recovery remains disabled.
- No implicit migration or production deployment; no secrets in source or image layers.
- Only use and clean up an explicitly designated disposable test meeting.
- Preserve unrelated changes in every repository; work on feature branches and follow each repository's merge/publish authorization.

## Review Focus

- Partial private TLS/API/auth config must not silently enable functionality — deploy and Prosody missing-dependency tests.
- Generic Jitsi must not inherit CloudMeet defaults — Web and deployment profile tests.
- Creator reclaim must prove independent creator capability and cannot be triggered by ordinary moderator/participant — API/Prosody tests and paired-client negative acceptance.
- Old credentials must not regain authority after transfer/reclaim/recovery — API/native regression tests and installed-client acceptance.
- Interrupted persistence/ack/rejoin must not lose or falsely acknowledge authority — Android receipt storage tests and process-death acceptance.

---

### Task 1: Inventory repositories and establish isolated feature branches

**Files:** None initially; branch and worktree metadata only.

- [ ] Verify current branch/status for `jitsi-meet`, `jitsi-meet-prosody`, `jitsi-meet-api`, `jm`, `jitsi-meet-electron`, and `deploy`.
- [ ] Do not switch, stash, clean, or edit repositories with unrelated dirty work until their ownership/status is understood. Create feature branches/worktrees from the approved base per repository rules.
- [ ] Record each base commit and source pin location in the evidence/plan notes.

### Task 2: Enable Web UI default safely

**Files:**
- Modify: `D:\code\jitsi\jitsi-meet\config.js` and the owning tests/config surface discovered during inventory.
- Test: Web configuration/host-menu tests.

- [ ] Add tests proving CloudMeet product configuration exposes transfer UI by default while generic Jitsi remains disabled.
- [ ] Run the targeted test and observe it fail before implementation.
- [ ] Implement the smallest source-default change without bypassing server authorization or using runtime bundle/Redux injection.
- [ ] Run targeted tests, `npm test`, `npm run build`, and `npm run check:webview-syntax` as supported by the repository; record exact outcomes.
- [ ] Commit on the Web feature branch.

### Task 3: Enable versioned Prosody defaults with fail-closed dependencies

**Files:**
- Modify: `D:\code\jitsi\jitsi-meet-prosody\jitsi-plugins\cloudmeet\mod_muc_host_transfer.lua` and its module tests.
- Test: Prosody `tests/host-transfer.lua`, syntax validation.

- [ ] Add tests proving transfer and reclaim defaults activate only with complete CloudMeet private API/TLS/auth settings, and administrator recovery stays false.
- [ ] Run tests to observe the new default/dependency cases fail.
- [ ] Change the versioned module defaults while preserving existing authorization, fencing, rotation, revocation and acknowledgement contracts; fail module loading closed on incomplete security material.
- [ ] Run `lua tests/host-transfer.lua jitsi-plugins/cloudmeet/mod_muc_host_transfer.lua` and `luac -p ...`; run other relevant tests.
- [ ] Commit on the Prosody feature branch.

### Task 4: Enable defaults for fresh standard deployment packages

**Files:**
- Modify: standard package/Compose initialization defaults identified in `deploy` and its tests.
- Test: deploy package/default and fail-closed tests.

- [ ] Add tests proving fresh standard packages set transfer/reclaim on, admin recovery off, generic profiles remain opt-in, and missing dependency material fails.
- [ ] Run tests to observe expected failures.
- [ ] Change only fresh-package defaults; do not change historical repair/enable tools into implicit migration paths and do not alter existing instances.
- [ ] Run focused host-control tests and relevant package tests.
- [ ] Pin the Web and Prosody feature commit SHAs in the build inputs; reject moving/unpinned source references.
- [ ] Commit on the deploy feature branch.

### Task 5: Review API contract and establish client test baselines

**Files:** Only change API/client code if a demonstrated acceptance gap exists.

- [ ] Review existing API creator-capability, role-check, durable operation, ack, revocation, idempotence and recovery tests before assuming API changes are needed.
- [ ] Run Android `node --test scripts/test-host-transfer.cjs scripts/test-host-receipt-storage.cjs`, `npm run tsc:native`, lint and Android release build checks.
- [ ] Inspect Electron/WebView integration and tests; do not assume Electron must duplicate Web meeting code.
- [ ] If a concrete gap appears, add a failing regression test first, implement in a dedicated feature branch, and rerun affected tests. Otherwise record API/client source commits unchanged.

### Task 6: Build and inspect candidate artifacts

**Files:** Build outputs/evidence only; no source edits unless a build defect is found.

- [ ] Verify approved source pins and clean build inputs for each artifact.
- [ ] Build required service/package and both clients using their dedicated CloudMeet build workflows; release by the established authorized workflow.
- [ ] Inspect package contents, version identifiers, source pins, signatures and hashes; ensure no secrets are embedded.
- [ ] If build/package checks fail, fix the owning source with a regression test and repeat the build.

### Task 7: Install and verify paired clients

**Files:** No repository edits unless a verified defect is found.

- [ ] Install Android APK with data preserved and install the candidate Electron MSI; verify package/product versions and launch both.
- [ ] Before any meeting action, confirm the user-provided meeting ID is dedicated, disposable and safe to end; otherwise stop before live acceptance.
- [ ] Run both host-transfer directions, creator reclaim, persist-before-ack, API completion, old key/JWT rejection, process-death recovery, wrong-member/forgery rejection, duplicate operation, target departure and lost credential/ack recovery.
- [ ] Confirm exactly one business owner throughout terminal states; clean up only the designated test meeting and verify no participants/conference remain.
- [ ] Save sanitized evidence (versions, commit pins, steps, outcomes, hashes); redact tokens, keys and private credentials.

### Task 8: Iterate on failures and close out

**Files:** Exact source/test files owning each observed failure.

- [ ] For each failed acceptance case, capture a reproducible symptom and identify its owning layer before changing code.
- [ ] Add/run a failing regression test, implement one minimal fix, then run targeted and relevant suite tests.
- [ ] Rebuild/reinstall the affected artifact and repeat the failed case plus adjacent security regressions; repeat full acceptance after changes affecting shared protocol/configuration.
- [ ] Stop and report if a required dependency, safe test meeting, signing credential, authorized release path, or device is unavailable; do not weaken security gates to force a pass.
- [ ] When all criteria pass, record final evidence and report branch/commit state. Merge/delete branches only per project workflow and explicit stage authorization; do not deploy production.
