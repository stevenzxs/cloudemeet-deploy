# Host transfer and creator reclaim: default-on rollout plan

## Goal

After the Android native client can securely receive, persist, acknowledge, recover, and revoke host credentials and passes installed-client acceptance, enable host transfer plus creator reclaim by default for new CloudMeet standard deployments. Keep administrator recovery disabled. Do not change or deploy existing production instances as part of this task.

## Security boundaries

- The server remains authoritative; UI visibility and client-side role state never grant host authority.
- Transfer and creator reclaim require the authenticated XMPP session, durable API fences, strict private TLS, independent creator capability, credential rotation and old-token revocation.
- Missing secrets, TLS trust, plugin/configuration, or client support must fail closed.
- Never enable administrator recovery as a substitute.
- Keep keys/tokens out of logs, Redux, URLs and unencrypted storage.

## Execution sequence and acceptance gates

### 1. Android native client (`D:\code\jitsi\jm`)

- Preserve encrypted Keystore persistence, exact origin/room scoping, persist+readback-before-ack, API token completion fence, exact-operation revocation, replay protection, authenticated-room stanza validation, challenge-bound recovery and native HMAC proof.
- Verify outgoing transfer requires a joined moderator, valid participant target and server-confirmed roles; retire the sender's key only after the confirmed transfer.
- Add/retain regression tests for forged peer stanzas, wrong room/origin/session, storage failure, lost ack/reply, duplicate receipt, stale operation, failed API completion, expired/wrong recovery challenge, token/key revocation, and outgoing transfer negative paths.
- Run `node --test scripts/test-host-transfer.cjs scripts/test-host-receipt-storage.cjs`, Android release build, native typecheck and lint. Record unrelated failures precisely.
- Install the newly built signed APK on a real supported Android device without clearing app data. Pair with the installed Electron client and run positive transfer in both directions, creator reclaim, receipt persistence, ack/completion, old credential/JWT rejection, process-death recovery, wrong-member/forgery rejection and cleanup of only dedicated test meetings.
- **Gate:** no default-enable change unless build and all device acceptance cases pass. A test harness or APK build alone is insufficient.

### 2. Versioned service sources

- Update Jitsi Web source default so the transfer/reclaim UI is available in the CloudMeet product build without a post-deploy custom-config overlay; ensure generic/non-CloudMeet use remains disabled.
- Version Prosody module defaults so transfer and creator reclaim are enabled only when the complete CloudMeet private API/TLS/auth configuration is present; configuration must fail closed when required values are absent. Administrator recovery remains false.
- Confirm API creator-capability, role-check, durable operation, acknowledgement, revocation, idempotence and recovery behavior is unchanged and covered by tests. Do not add API changes without a demonstrated gap.
- Pin all changed source commits in deploy build inputs; the built artifacts must be reproducible from those pins.

### 3. Standard deployment and release

- Change only the standard CloudMeet package/Compose initialization defaults after source gates pass. Generate secrets and private TLS on target; do not ship secrets in repository or image layers. Do not provide an implicit migration for existing instances.
- Add tests proving fresh standard packages enable transfer+creator reclaim, missing dependency material fails, generic Jitsi remains opt-in, and administrator recovery remains off.
- Build candidate artifacts, inspect package contents and source pins, then run isolated target acceptance. Do not deploy production in this task without separate authorization.

## Current evidence (2026-11-30)

- `jm` baseline `b68b79e`; branch `feat/android-host-transfer-acceptance`.
- Focused native tests: 18 passed, 0 failed (`node --test scripts/test-host-transfer.cjs scripts/test-host-receipt-storage.cjs`). These are simulated tests, not device acceptance.
- Device `YYT636426071701017` is connected (`m66Pro`, Android 11/API 30, `arm64-v8a`). Installed package is `org.jitsi.meet`, version `1.0.21+r60`.
- Release build completed successfully: `./gradlew :app:assembleRelease --no-daemon` (`BUILD SUCCESSFUL`, 9m23s); output `jm/android/app/build/outputs/apk/release/app-release.apk`, SHA-256 `4973C342F3E273792144C981BA803883891505B41A31CCB8D502BD7950E6FD59`.
- Candidate APK signer SHA-256 `6c8897672e567b6be645bbe4435c2fc9fa85663cf7cc9ed8de46364eebb7e815` matches the APK pulled read-only from the connected device. Candidate package/version is `org.jitsi.meet` / `99.0.0` (versionCode `24972082`), greater than installed `1.0.21+r60` (versionCode `1021600`).
- Candidate was installed with `adb install -r` (no uninstall or data clear). Device now reports version `99.0.0`; original first-install timestamp is unchanged. App launched successfully (`Running "App"`, PID present), no fatal startup exception in recent logcat. A screenshot shows the History tab with an existing saved meeting `114798850`; do not use or end this meeting as a transfer test.
- No Electron process is running and no `.exe` exists in the Electron source tree; paired installed-client acceptance still needs an Electron install and an explicitly designated disposable meeting.
- Focused native tests: 18 passed, 0 failed; `npm run tsc:native` and `npm run lint:ci` passed.
- `deploy` baseline `15ea81b`; branch `feat/host-control-default-on`.
- `jitsi-meet-web` and API worktrees are dirty on unrelated branches; do not edit, switch, stash, or clean them. Changes to the Jitsi Web source, Prosody source, or API require their own feature branches after their current state is separately reviewed.

## Stop conditions

- No installed Electron counterpart or no explicitly designated disposable test meeting: stop before cross-client acceptance and default changes.
- Any mismatch in recipient persistence-before-ack, owner uniqueness, old-key revocation, creator reclaim authorization, process-death recovery, or unauthorized participant rejection: keep defaults disabled and investigate.
- Required source/build input or deployment behavior cannot be established from current files: report the blocker; do not infer.
- Do not publish, push, merge, or deploy without explicit stage-specific authorization.
