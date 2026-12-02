# Harbour Run: product security review (Annex I, Part I)

Scope: the shipped game files (`index.html`, `game.js`, `render3d.js`, `audio.js`,
`captain.js`, `crew.js`, `missions.js`, `physics.js`, `sea.js`, `story.js`,
`style.css`, `manifest.json`, `service-worker.js`, `assets/`, `vendor/`), the
Android wrapper (`android/`), and the local launch tools (`serve.js`,
`start.ps1`, `start.bat`, `android/build-apk.ps1`).

Architecture as found: a single-player, offline browser game. There is no game
server, no accounts, no chat or voice, no multiplayer network code, no payments
processed by the game, and no third-party scripts. Player 2 is a second player
on the same device. Network use is limited to fetching the game's own files.

## Status by requirement

| Requirement | Status | Notes |
|---|---|---|
| No known exploitable vulnerabilities | Partly verified | `npm audit` on `tests/` (Playwright 1.56.1 and its dependencies, dev-only, not shipped): 0 findings. Not verified: the Maven dependencies (`androidx.webkit:webkit:1.12.1`, Android Gradle Plugin 8.12.1) and the vendored Three.js r170 (no lockfile, not from npm). An OSV lookup for these was blocked in the review sandbox and must be re-run before release. |
| Secure by default | Met | No online features to default private. Nothing in the game accepts text or voice from others. Dev-only test unlock is still on (see open items). |
| Access control and authentication | Not applicable | No accounts, admin tools or backend endpoints. Premium ownership is never read from local storage: it is rebuilt from the Microsoft Store on every start (`loadProfiles` in `game.js`, `refreshStorePurchases`). |
| Confidentiality and integrity of data | Met for what is stored | The game keeps profiles, settings, graphics choice, mission progress and EULA acceptance in `localStorage`. None are credentials, tokens or payment data. Stored JSON is parsed inside `try/catch` with defaults. Purchase receipts are not stored; the Store is the source of truth. Desktop release must be served over HTTPS; the Android app already uses `https://appassets.androidplatform.net` through `WebViewAssetLoader`. |
| Data minimisation | Met | No analytics, telemetry, crash reporting or outgoing requests. No personal data is sent anywhere. Player names are kept only in local storage on the device. |
| Minimise attack surface and DoS resilience | Improved | Dev server fixed (see Changes). Android WebView: file access and content access disabled, JavaScript bridge limited to `HarbourRunNative.exit()` and `window.harbourAndroid` (back, pause, resume), navigation kept inside the app. Open: the dev-only test unlock (`DEV_PREMIUM_TEST`) is compiled in. |
| Secure update mechanism | Open | Desktop updates come from the origin served by the Service Worker. Android builds are debug-signed (`assembleDebug`) and built only for testing. A release signing configuration is needed. |

## Changes made in this review

- `serve.js` (desktop launch helper, not shipped in the APK):
  - Files and folders whose name starts with `.` are refused (`403`). Before this
    change, `GET /.git/config` returned `200`.
  - The "stay inside the game folder" check now requires the path separator, so
    a sibling folder such as `TheCaptainsRoute-old` can no longer pass the check.
  - Only `GET` and `HEAD` are accepted (`405` otherwise).
- `tools/__pycache__/*.pyc` removed from version control (already in `.gitignore`).

No game file was changed, so `GAME_VERSION` and the APK are unchanged.

## Open items before a release

1. **Dev premium unlock.** `DEV_PREMIUM_TEST` in `game.js` is `true`, and the
   unlock works only when the page is served from `localhost` or `127.0.0.1`. The
   Android app is not affected. A desktop copy run from `start.ps1` would let
   anyone unlock the packs without paying. Set it to `false` and delete the
   unlock code (`DEV_UNLOCK_KEY`, `devTogglePremiumPack`, `togglePremiumPackForTesting`,
   and the `[DEV]` menu entries) for the release build.
2. **Python launch path.** `start.ps1` uses `python -m http.server` when Python is
   installed. That server also serves dot-files, including `.git`. It is bound to
   `127.0.0.1`, so only this machine can reach it, but it does not match the
   hardened `serve.js`. Either prefer `serve.js` or serve a copy that contains only
   the game files.
3. **Release signing.** Add a release build type that signs with a keystore kept
   outside the repository (environment variables or a local properties file that
   is not committed). Publish only signed builds, and keep the signing key out of
   source control.
4. **Vulnerability scan.** Re-run a vulnerability check for the Maven artifacts and
   the vendored Three.js r170 immediately before release.
5. **Desktop hosting.** Any hosted desktop build must be served over HTTPS. The
   local `start.ps1` / `serve.js` setup is for development only.
