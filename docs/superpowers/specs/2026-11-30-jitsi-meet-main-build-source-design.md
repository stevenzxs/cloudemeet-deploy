# Jitsi Meet main build source migration

## Intent

Promote the CloudMeet host-transfer change currently on
`stevenzxs/jitsi-meet:feat/host-transfer-reclaim-default-on` into the existing
`release-11248` line, make the resulting code available as the canonical
`stevenzxs/jitsi-meet:main` branch, and have the server build workflow pin that
resulting source commit.

## Goals

- Preserve the `release-11248` history and merge the feature commit
  `e92f3b2050de8e19886ab95ffa1fa723c4177ee3` into it.
- Create `main` at the exact resulting merge commit without force-pushing or
  rewriting history.
- Switch the `stevenzxs/jitsi-meet` GitHub default branch to `main` after the
  new branch and workflow source pin have been verified.
- Update `deploy/skills/server-build-deploy/sources.json` web source SHA to the
  verified merge commit. The workflow continues to check out and assert the
  immutable SHA; it does not float to whatever `main` points to in the future.
- Delete the old feature and `release-11248` branches only after `main` is
  verified as the default and the workflow pin has been delivered.

## Non-goals and safety boundaries

- Do not delete or modify official `upstream` branches or remote-tracking refs.
- Do not alter unrelated `origin` branches, release tags, or other services' pins.
- Do not force-push, rewrite commits, or build/publish/release images as part of
  this repository migration.
- Do not deploy to any server.
- Do not change the reproducible-build contract from pinned SHA to a floating
  branch reference.

## Approaches considered

1. Merge the feature into `release-11248`, promote the resulting commit to
   `main`, and move the server-build pin to that SHA. Chosen: it keeps the
   existing release history, provides the requested canonical name, and keeps
   builds reproducible.
2. Keep `release-11248` and create `main` as an additional alias at the same
   commit. Lower migration risk, but leaves the old branch in place and does
   not fully replace the requested release branch.
3. Make Actions dynamically build the latest `main` HEAD. Rejected because it
   breaks the established immutable source-lock and material identity checks.

## Proposed sequence

1. Inspect clean status, ancestry, branch protections, current GitHub default,
   and all remote refs in both repositories. Stop on unexpected/unrelated
   history or dirty work that could be affected.
2. In an isolated `jitsi-meet` worktree, merge the feature commit into
   `release-11248`, verify the change and tests, and push without rewriting the
   branch.
3. Create and push `main` at that exact merge commit. Verify remote refs and
   the workflow config on the new branch.
4. In an isolated deploy worktree, update only the `web.commit` in
   `skills/server-build-deploy/sources.json` to the merge commit; run relevant
   source-lock/workflow tests, commit, and push to deploy `main`.
5. Change `stevenzxs/jitsi-meet` default branch to `main`; verify the default,
   intended `main` commit, and Actions workflow availability/run.
6. After verification, remove only the old `origin/release-11248` and
   `origin/feat/host-transfer-reclaim-default-on` branch refs, plus matching
   local branches when safely unoccupied. Preserve upstream and unrelated
   origin refs.

## Stop conditions

- Stop if current branch tips or ancestry differ from the inspected state, if
  the merge is not a clean fast-forwardable history merge, or if required
  branch protections block the non-force push.
- Stop if GitHub default-branch or branch deletion permissions are unavailable;
  do not bypass repository protections.
- Stop before deleting old branches if `main` default status, exact commit
  identity, deploy source pin, or GitHub Actions recognition cannot be verified.
