# App Web Runtime Vite Configuration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make all five existing App Web `VITE_*` Docker build parameters runtime-configurable so a single published image can be reused across deployments.

**Architecture:** The App Web container startup generates a browser-readable configuration file from environment variables, and the HTML loads it before the app bundle. Frontend configuration access moves to a typed runtime interface with development defaults. Compose passes all five values to `cloudmeet-app-web`; the release workflow adds/publishes a reusable image while retaining existing release assets and versioning.

**Tech Stack:** Vue 3, TypeScript, Vite, Node.js tests, Docker/Nginx, GitHub Actions, Docker Compose.

**Spec:** `docs/superpowers/specs/2026-12-05-app-web-runtime-vite-config-design.md`

## Global Constraints

- Runtime-configure exactly `VITE_JITSI_SERVER`, `VITE_API_BASE_URL`, `VITE_API_PREFIX`, `VITE_PREJOIN_ENABLED`, and `VITE_DESKTOP_PROTOCOL`.
- Do not pass those five settings as Docker build args or build-stage environment variables.
- Keep browser-visible configuration free of secrets.
- Preserve existing effective defaults, including `same-origin` Jitsi behavior and `/mapi` API prefix.
- Keep existing App Web release archives/checksum assets and versioning behavior.
- Keep Compose service names and internal DNS names unchanged.
- Do not trigger a release, deploy to a server, or modify unrelated service repositories.

## Review Focus

- Runtime values containing quotes, backslashes, newlines, or `</script>` cannot break or inject into the generated config; test serialization/escaping in the runtime-config generator.
- Missing/empty environment values preserve documented defaults; test defaults in the generator and development fallback.
- Runtime config loads before the frontend module; test generated HTML order or an equivalent build artifact assertion.
- Every frontend access to the five settings uses the runtime interface; regression tests/build catch residual direct `import.meta.env` reads.
- Release image stays domain-independent and current archive assets remain published; validate workflow inputs/outputs and retain archive steps.

---

### Task 1: Add runtime config generation and frontend interface

**Repository:** `cloudmeet-app-web`

**Files:**
- Modify: `Dockerfile`
- Modify: `index.html`
- Modify: frontend source files currently reading the five `import.meta.env` values
- Create or modify: focused runtime-config generator/startup script, following repository conventions
- Test: existing regression test harness and focused runtime-config tests

**Interfaces:**
- Runtime browser config exposes string values `jitsiServer`, `apiBaseUrl`, `apiPrefix`, `desktopProtocol` and boolean `prejoinEnabled`.
- Container environment names remain the five existing `VITE_*` names.

- [ ] **Step 1: Add failing tests for runtime config behavior**

Test default values, non-default environment values, boolean parsing for `VITE_PREJOIN_ENABLED`, and safe serialization of hostile string characters including quotes, backslashes, newline, and `</script>`.

- [ ] **Step 2: Run focused tests and confirm they fail for the missing runtime-config behavior**

Run the repository's focused Node test command or `npm test` if tests are integrated through `scripts/run-regression.cjs`. Confirm failure is due to missing runtime config, not test setup.

- [ ] **Step 3: Implement runtime config generation and loading**

Generate the config on container startup using JSON-safe serialization, serve it with the static app, and load it before the module entry in `index.html`. Keep local development functional with the same defaults when the generated file is unavailable.

- [ ] **Step 4: Migrate frontend reads and Docker build configuration**

Replace direct reads of all five values from `import.meta.env` with the runtime interface. Remove these five Docker `ARG`/`ENV` declarations while leaving unrelated build settings unchanged. Preserve defaults: Jitsi `same-origin`, API base URL empty, API prefix `/mapi`, prejoin disabled, desktop protocol `cloudmeet`.

- [ ] **Step 5: Run tests, production build, and static contract checks**

Run `npm test`, `npm run build`, and `npm run check:webview-syntax`. Also verify no Docker `ARG`/`ENV` for the five names remains and no frontend direct `import.meta.env` reads remain for them.

### Task 2: Wire runtime values into deployment Compose

**Repository:** `cloudmeet-deploy`

**Files:**
- Modify: `deploy/compose.yaml`
- Reference: `config/.env.example`

**Interfaces:**
- `cloudmeet-app-web.environment` passes the five existing environment names to the container.
- Deployment-specific Jitsi/API endpoints use the existing deployment variables where available; prejoin and desktop protocol use the approved defaults unless existing configuration establishes otherwise.

- [ ] **Step 1: Add a Compose contract check for all five App Web environment entries**

Assert `cloudmeet-app-web` receives all five values, with defaults matching Task 1. Confirm this check fails before the Compose change.

- [ ] **Step 2: Add the five runtime environment mappings**

Map Jitsi address, API base URL/prefix, prejoin flag, and desktop protocol into `cloudmeet-app-web.environment`. Do not alter service names, networks, ports, volumes, or other services.

- [ ] **Step 3: Validate Compose resolution**

Run `docker compose -f deploy/compose.yaml config --quiet` using temporary local values for required images/secrets, then inspect the resolved `cloudmeet-app-web.environment` to verify all five values and defaults.

### Task 3: Publish the reusable image from the existing App Web release

**Repository:** `cloudmeet-app-web`

**Files:**
- Modify: `.github/workflows/release-app-web.yml`
- Modify: `skills/cloudmeet-app-web-help/SKILL.md`

**Interfaces:**
- The existing release tag/version ledger remains authoritative.
- The workflow publishes the App Web container image to the repository's agreed GHCR image name and reports an immutable digest without removing current archive/checksum assets.

- [ ] **Step 1: Add workflow validation for image publication while preserving current assets**

Inspect the existing workflow and add checks/steps so the release builds the image without deployment-specific args, publishes the versioned image, and captures its digest. Keep the current archive and checksum publication steps intact.

- [ ] **Step 2: Update the App Web help skill contract**

Document the image repository/tag/digest source, multi-platform requirement (`linux/amd64` and `linux/arm64`), runtime-config support for all five variables, and the fact that release does not deploy.

- [ ] **Step 3: Validate workflow and skill consistency**

Run available YAML/workflow validation and inspect the diff to confirm existing release asset behavior remains. Do not dispatch the workflow.

## Final Verification

- [ ] Run App Web tests, build, and syntax check.
- [ ] Build and start the App Web container locally with non-default values; confirm served runtime config reflects them and defaults work when omitted.
- [ ] Parse `deploy/compose.yaml` with temporary placeholders and confirm the five values reach `cloudmeet-app-web`.
- [ ] Verify the release workflow retains archives/checksums and is configured for `linux/amd64` and `linux/arm64` image publication.
- [ ] Review repository statuses and diffs; make no release or server deployment.
