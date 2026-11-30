# Host transfer and creator reclaim default-on design

## Intent

Enable host transfer and creator reclaim by default in CloudMeet source and new standard deployments, then build, publish, install and accept the Android and Electron clients as a complete flow. If acceptance finds a defect, fix the responsible source and repeat affected tests and delivery checks until the flow passes.

## Goals

- Enable Web UI, Prosody behavior and standard fresh-deployment configuration by default.
- Preserve fail-closed behavior when private API/TLS/authentication/plugin dependencies are absent or invalid.
- Keep administrator recovery disabled.
- Validate the actual installed Android and Electron clients in a dedicated disposable meeting, including positive and negative security cases.
- Preserve reproducible source pins and record test/build/install/acceptance evidence.

## Non-goals and anti-goals

- Do not automatically migrate or change existing production instances.
- Do not deploy to production as part of this work.
- Do not substitute ordinary moderator/owner mapping for credential rotation and revocation.
- Do not use or end existing user meetings; only end the explicitly designated disposable test meeting.
- Do not enable administrator recovery.

## Approaches

1. **Gate-first default change**: wait for installed-client acceptance before changing defaults. Rejected because the requested iteration is to enable source/new-deployment defaults first, then build/install and fix based on end-to-end evidence.
2. **Stage defaults, verify service boundaries, then iterate on installed clients (chosen)**: modify source and fresh deployment defaults on repository feature branches; first run component/security tests, then build and install both clients, execute dedicated-meeting acceptance, and fix/retest until complete. This localizes failures and matches the requested order.
3. **Change all repositories and deliver one unverified batch**: rejected because it obscures which layer failed and increases the impact of a configuration or security regression.

## Constraints and security boundaries

- The server remains authoritative; client UI and local role state never grant host authority.
- Transfer and creator reclaim require authenticated XMPP sessions, durable API fences, strict private TLS, independent creator capability, credential rotation and old-token revocation.
- Missing secrets, TLS trust, plugin/configuration, or client support must fail closed.
- Keys/tokens must not enter logs, Redux, URLs or unencrypted storage.
- Existing instances are not implicitly migrated. Generate secrets and private TLS on target; never commit or bake secrets into images.
- Build and release only after source/component gates; no production deployment without separate authorization.
- Use a dedicated disposable meeting and preserve evidence; cleanup only that meeting and verify it is empty.

## Implementation sequence

1. Inspect and branch each affected repository without disturbing existing dirty work. Update Web UI default, versioned Prosody defaults, and standard fresh-deployment defaults; retain admin recovery false and dependency fail-closed behavior. Add tests for defaults and missing dependencies.
2. Run focused and relevant full component tests. Pin all changed source commits in deploy build inputs. Commit source and deployment changes on their respective feature branches.
3. Build candidate artifacts from recorded pins, inspect package contents and digests, and follow the approved client build/release workflow. Do not deploy server artifacts to production.
4. Install the candidate Android APK without clearing app data and install the Electron MSI. Verify installed versions and launch behavior.
5. With an explicitly designated disposable meeting, test both transfer directions, creator reclaim, persistence-before-ack, API completion, old credential/JWT rejection, process-death recovery, spoof/wrong-member rejection, duplicate and lost-ack cases. Verify exactly one business owner and end only the designated test meeting.
6. For each failure, identify the owning source, add/reproduce a regression test, fix minimally, rerun affected tests and rebuild/reinstall affected clients or service candidate as required. Repeat acceptance until all required cases pass.
7. Record evidence and remaining limitations. Merge/delete feature branches only following project workflow and explicit stage authorization; do not deploy production.

## Acceptance criteria

- Fresh standard deployment defaults: transfer=true, creator reclaim=true, administrator recovery=false.
- Generic/non-CloudMeet use remains disabled or opt-in.
- Missing required dependency material fails closed; no accidental partial enablement.
- Focused unit/security tests and required component test suites pass.
- Installed Android and Electron clients pass every positive and negative dedicated-meeting acceptance case, with old credentials rejected and one authoritative owner.
- No existing production instance is altered; no unrelated meeting is ended; sanitized evidence contains no secrets.

## Open operational prerequisite

Before live paired-device acceptance, the operator must provide a dedicated disposable meeting ID and confirm the test accounts/devices and meeting are safe to terminate. No existing meeting may be repurposed.
