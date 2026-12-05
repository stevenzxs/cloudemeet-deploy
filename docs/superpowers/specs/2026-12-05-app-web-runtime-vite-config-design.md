# App Web Runtime Vite Configuration Design

## Intent

Make all five existing `VITE_*` Docker build parameters configurable when the App Web container starts, so one published image can serve deployments with different Jitsi/API endpoints and feature settings.

## Goals

- Runtime-configure `VITE_JITSI_SERVER`, `VITE_API_BASE_URL`, `VITE_API_PREFIX`, `VITE_PREJOIN_ENABLED`, and `VITE_DESKTOP_PROTOCOL`.
- Preserve current defaults and local development behavior where practical.
- Pass all five values through the `cloudmeet-app-web` service in `cloudmeet-deploy/deploy/compose.yaml`.
- Publish a deployment-independent App Web image; do not build per-domain variants.
- Keep browser-visible runtime configuration free of secrets.
- Update the App Web release workflow and its `cloudmeet-app-web-help` skill so release validation reflects the runtime-configurable image contract.

## Non-goals

- Changing the behavior or ownership of API, Gateway, Web, Prosody, Jicofo, or JVB images in this change.
- Changing the app's features or defaults beyond moving the five settings from build-time to runtime.
- Publishing or deploying a release as part of implementation.

## Current State

`cloudmeet-app-web/Dockerfile` declares the five values as `ARG` and exports them as build-stage `ENV` before `npm run build`. The frontend reads Vite environment values from the generated static application. The final Nginx image serves the built files and has no runtime configuration-generation step. `cloudmeet-deploy/deploy/compose.yaml` currently provides no environment variables to `cloudmeet-app-web`.

## Approaches

1. **Generated runtime config file (recommended):** At container startup, render a browser-readable config file from container environment variables; load it before the app bundle and have the app read the runtime object. This keeps the image reusable and uses the existing container environment boundary.
2. **Nginx substitution in built assets:** Substitute placeholders in JavaScript assets at startup. This avoids a separate config interface but couples startup to generated bundle layout, can be fragile across minifier/build changes, and risks replacing unintended text.
3. **Build-time values (current):** Not suitable because every environment requires a distinct image and does not meet the requested runtime behavior.

## Design

- Use a generated JavaScript runtime config resource served alongside the static app. The HTML entry point loads it before the module bundle.
- The frontend reads the runtime config for all five settings. Development mode retains sensible defaults when the generated resource is absent; production container defaults match current effective behavior.
- Container startup safely serializes values as JSON/JavaScript data rather than interpolating raw values into executable source. Values must be escaped correctly, and generation must fail clearly for invalid configuration rather than emit malformed code.
- The Dockerfile no longer declares or sets any of the five `VITE_*` values as build arguments/environment variables. Build-time-only details not in this list remain unchanged.
- `compose.yaml` passes the five values as runtime environment variables to `cloudmeet-app-web`, using existing deployment variables/defaults where already defined and explicit safe defaults for the remaining settings.
- Tests cover runtime config serialization, defaults, HTML load ordering, and frontend consumption; the App Web verification/build must pass without supplying these settings as Docker build args.
- The App Web release workflow builds and publishes the reusable image while retaining its existing Release assets and versioning behavior. The `cloudmeet-app-web-help` instructions document the image tag/digest and verify runtime-config support before deployment handoff.

## Scope and Constraints

- Expected repositories/files: `cloudmeet-app-web` frontend source, tests, Dockerfile and release workflow/skill; `cloudmeet-deploy/deploy/compose.yaml` and any relevant deployment image-variable documentation or packaging integration.
- Do not modify unrelated service repositories or trigger releases/deployments.
- Do not change secret handling. No secrets may be placed in browser-visible config.
- Existing Compose service names and internal DNS names remain unchanged.
- Preserve existing App Web release archives and checksum assets.

## Validation

- App Web automated tests verify runtime config behavior and regressions.
- Production build succeeds with no deployment-specific `VITE_*` build arguments.
- Container-level test starts the built image with non-default runtime values and confirms the served config contains those values safely; test defaults as well.
- Compose config parses with temporary local environment values and confirms all five runtime variables reach `cloudmeet-app-web`.
- Review confirms the release still produces existing assets and the image is not domain-bound.

## Open Implementation Calls

- The implementer should inspect current frontend access patterns and select the smallest typed runtime-config interface that fits existing architecture.
- The implementer should preserve the current `same-origin` Jitsi behavior and `/mapi` API-prefix behavior as defaults, unless repository evidence shows a more precise effective default.
- Existing release image publication mechanics must be inspected before editing; do not invent a second release/version flow.
