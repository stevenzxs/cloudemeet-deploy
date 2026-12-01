# Single-Service Patch Build and Deploy Skill

## Intent

Add the `cloudmeet-single-build-deploy` skill under `skills/single-build-deploy` and restore the self-contained resources required by the existing `build-single.yml`. The skill rebuilds and publishes one CloudMeet server service as a patch release, then deploys only that service to an explicitly authorized server.

## Goals

- Store the skill at `skills/single-build-deploy/SKILL.md` with frontmatter name `cloudmeet-single-build-deploy`.
- Restore the historical self-contained toolchain/resources removed while the existing workflow references remained.
- Reuse `.github/workflows/build-single.yml` for a single server target and its `patch.N` identity; do not consume a new joint `rN` revision.
- After successful publication and asset verification, use this skill's own SSH/Compose procedure to update only the requested service.
- Make build/publish authorization distinct from server deployment authorization.

## Non-goals

- Keep the existing build workflow and patch numbering/version formulas unchanged unless a failing workflow-contract test proves a necessary, isolated correction.
- Do not modify `.github/workflows/build-server.yml` or any file under `skills/server-build-deploy/`.
- The skill's operational scope is server-only; client helper resources required solely because the unchanged workflow still exposes client branches are not authorization to run client targets.
- Do not rebuild all services, change the server baseline, clean up resources, or perform unrelated upgrades.

## Approaches

1. **Reuse the existing build workflow and document deployment in this skill (selected):** keep the implementation small, reuse `build-single.yml`, and describe required inputs, verification gates, authorization boundaries, and a narrowly scoped SSH/Compose update.
2. Add a new workflow or wrapper for this skill: rejected because `build-single.yml` already supports a server-only target and extra orchestration would duplicate release logic.
3. Extend `build-single.yml` to deploy: rejected because build/publish and production deployment require separate authorization and failure boundaries.

## Constraints and flow

- Require an already-published joint base revision and the matching `material_commit` containing the selected service's reviewed source pin.
- Read the live joint counter from `skills/server-build-deploy/config/version-policy.json`; never modify that file or any other content under `skills/server-build-deploy/`.
- Validate the workflow's existing inputs: `base_revision`, server `target`, `expected_tls_mode`, `expected_origin`, `material_commit`, `architecture`, and `publish_images=true` when release is explicitly authorized.
- Let the workflow derive `patch.N`; never manually choose a patch number or overwrite the base Release/tag.
- Verify the run, target, source commit, architecture, published patch Release, and immutable image digest/artifact before deployment.
- Only then connect to the explicitly named server, inspect host/instance/current service state read-only, and require separate authorization before changing that service. Use the verified patch digest and existing Compose project; do not update other services or delete data/volumes.
- Report build/publish and deployment outcomes separately; stop on any mismatch or health failure, without cleaning volumes or rolling back automatically.

## Validation and protected boundary

- Restore only under `skills/single-build-deploy/`; any workflow edit requires a demonstrated test failure and must be limited to `.github/workflows/build-single.yml`.
- Run the single-build Python suite, workflow structure contract, client-helper suite needed to validate still-referenced workflow branches, and Bash syntax validation.
- Compare `.github/workflows/build-server.yml` and `skills/server-build-deploy/**` to `HEAD`; there must be no changes.
- Do not run GitHub Actions, publish artifacts, connect to or modify a server, commit, or push as part of this task.

## Approval

This change restores the missing single-build resources and adds an operational skill. It does not change the server-wide workflow or deployment skill, and does not run a remote build, publication, or server update.
