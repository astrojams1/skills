# Builds and native verification

## Inventory before spending time on setup

- Read the app's build profiles, deployment files, installed tools, git state and existing artifacts. Separate the
  backend or web host from the mobile bundle: a mobile wrapper that still depends on a localhost API is not ready.
  Check release identifiers, API origin, policy and support URLs, versions, permissions, native targets and team.
- Reuse installed SDKs, working sessions and finished builds. Don't upgrade Xcode or download another emulator just
  because a cloud build exists; check the installed tools against the project's SDK requirements, and if they are
  incompatible use a cloud builder ([below](#when-no-mac-is-available)).
- Run the repository's own required checks, not a fixed suite. For Expo, start with its TypeScript and test scripts,
  Expo Doctor, a production web export and native prebuild where it applies.
- Inject only the vault fields a process needs, from config kept outside tracked files. A vault item titled "API
  token" may hold a private key plus issuer and key IDs: check the credential type, never pass its label as a bearer
  token. Never expose a secret through `EXPO_PUBLIC_*`, command traces, output, frontend builds or signed-artifact
  URLs in public ledgers.

## Web release

- Keep the deployed web app and any web-only admin working. Don't move hosts, break routes or expose admin to ship
  mobile.
- Verify backend response schema, production origin, policy and support routes, server errors and logs, and shared
  client or export changes.
- Follow the repository's branch, PR and CI rules. If preview builds are skipped on purpose, record it and verify
  production after merge; a canceled preview is neither a failed app build nor a production deploy.
- Confirm the deployment is the intended commit, then check public routes and the real user journey. HTTP 200 alone
  proves no behavior.
- Record the rollback target and release policy for production changes. Add no recurring monitor unless asked.

## Native artifacts and what they prove

Store builds are made on the owner's Mac ([ios](ios.md), [android](android.md)); the scripts never call EAS.

| Artifact | Intended use | Does not prove |
|---|---|---|
| Web build / Expo Go | JavaScript-only changes, at no cost | Signed native app, widgets, native modules, production config |
| Release simulator build (local Xcode) | Bundled native iOS UI and simulator screenshots | Physical iPhone signing/device behavior |
| Universal APK from the store bundle | Emulator installation and captures | Play eligibility/review, physical device |
| Store `.ipa` / `.aab` with `summary.json` | Upload; provenance (commit, dirty flag, toolchain, SHA-256) | Processing, review acceptance or public release |
| TestFlight / Play internal-testing install | Behavior on a physical device, when someone chooses to try it; never a release gate | Review or public availability |

Before building, read what App Store Connect and Play hold and whether a finished artifact for the same commit
exists. The scripts record provenance in `summary.json` and refuse to upload a dirty or changed artifact. Keep SDKs,
archives and signing material outside tracked source.

### Recover an isolated SSD simulator set

- Run every device command with the same `simctl --set <qa-path>` on the owner's SSD QA set. Use a small shared pool
  chosen by OS and device coverage; one simulator can test many apps. Create an app-specific device only for
  concurrent runs or a shown isolation need, never for a different app name alone.
- Before use, inspect devices and active jobs, reserve one exact UUID with a visible owner and run record, and
  release it after. Never race another task's device. Record and restore changed settings (appearance, text size,
  locale, accessibility) and the prior boot state.
- Never delete, reset or move existing devices or their data as a shortcut to the pool. When external storage is
  required, audit the default device sets and runner-created test clones too: a runtime image's mount path does not
  show which disk holds its growing data.

**Device creation keeps failing with `EPERM` on the external volume.** Inspect the failing path, free space, mount and
ownership state, and simulator logs; ownership disabled on the volume is evidence, not proof. An optional recovery is a
private, disposable APFS sparse image backed by the SSD, with ownership enabled only on its own filesystem. It can
restore device creation, boot and install; it proves neither healthy app startup nor recovery on another machine.

1. Check for an existing image, mount and the task's saved UUID first. Before creating an image, confirm the SSD is
   present with room for real growth and that no active job uses the image, mount or QA path. Give it a bounded
   virtual size (sparse space is not reserved) and private permissions, outside tracked source.
2. Read the installed disk-image tool's help (`diskutil image create`/`attach` on current macOS, `hdiutil` on older
   releases); don't translate flags between them. `hdiutil attach <image> -owners on -nobrowse -noautoopen` has
   worked. Mount it under `/Volumes`; a mountpoint directly under the SSD was denied.
3. Read back the mount's identity, backing file and ownership (`diskutil info -plist`, `GlobalPermissionsEnabled`).
   Never change the shared SSD's ownership, TCC or permissions, or restart the shared CoreSimulator service. An empty,
   private, unused QA directory may become a symlink to the mount; keep its prior state for rollback. Never
   overwrite or hide a nonempty or shared set; stop this route if isolation is not established.
4. Reuse a reserved device, or create one only for a missing coverage or isolation need, through the same QA path.
   Check boot, install, launch and continued execution separately: a returned PID proves neither startup nor a
   visible UI, so inspect process state and crash logs. Keep CLI build, install and log evidence apart from native
   UI checks, which use the active supported UI tools; never substitute `simctl` screenshots or input where that
   route is prohibited.

Save the image path, mount identity, symlink target, UUID, runtime, capacity and results in the app ledger so
another session can reattach. Keep the image. Before a planned detach, shut down only the owned UUID through the same
set; never eject an in-use image or shut down other devices. If this recovery fails, other build, backend and listing
work continues.

### Route XCTest to the designated device set

`simctl --set` applies to that one command; Xcode's destination discovery and UI runner don't see it. When `simctl`
finds a reserved UUID that `xcodebuild -showdestinations` omits, route xcodebuild through the helper:

```bash
node $S/native-qa.mjs xcodebuild --device-set /Volumes/ssd/builds/simulators/qa -- \
  -workspace <app.xcworkspace> -scheme <scheme> -showdestinations
node $S/native-qa.mjs xcodebuild --device-set /Volumes/ssd/builds/simulators/qa -- \
  test-without-building -xctestrun <tests.xctestrun> \
  -destination 'platform=iOS Simulator,id=<reserved-uuid>' \
  -parallel-testing-enabled NO -collect-test-diagnostics never -resultBundlePath <ssd-result.xcresult>
```

The helper checks the launcher first and passes Xcode's own per-process device-set preference; it refuses any other
routing option (`tests/app-release/native-qa.test.mjs`). Reserve the UUID and turn off test parallelization when
device cloning is not needed. The first routed snapshots can be empty: allow time to initialize before calling the
set unavailable. Discovery does not prove UI execution: keep the `.xcresult`, runner log and actual interaction
outcome. Recheck the routing against the installed Xcode when its behavior changes.

### Restore native QA state after every outcome

**Before the first change.** For simulator QA that changes an installed build, app data or device preferences, save a
private run-owned recovery manifest on the SSD: QA set, device UUID, app identity, authorized account, unique run ID
and original boot state (record Shutdown before booting). Resolve booted-only container paths and back up the full
original app bundle and data, appearance, text size, orientation and native window state (captured through the
supported UI route) before changing any of them. Record unknown fields as unknown; never infer them from an earlier
run. Bind paths and backups to the manifest. Other native targets use their platform's supported recovery; simulator
mechanics never authorize replacing personal physical-device data.

**Headroom.** Before the first mutation, measure free space on the actual destination filesystem for both the
candidate install and restoring the original, including installer staging and simultaneous copies; an install
failure alone doesn't show which volume is full. Check the host filesystem separately:
free host space does not enlarge a mounted QA volume or sparse image. Reserve recovery room before replacing the
original. If capacity blocks restoration: keep the backups; stop owned jobs and shut down owned targets before a
supported nonforced detach (keep an in-use image if detach fails); after a clean detach, make and hash-verify a
rollback copy of the backing image before resizing. Use a method the image's actual format supports, then read back
the image limit and mounted capacity before retrying. Never delete data, reset shared services or invent an owner
step to clear space. Resizing or free space is not recovery.

**Guards.** Keep target, device, account and run-ID guards on every mutation and restore. A failed guard stops that
stage from touching an uncertain target but does not skip other safe cleanup. Touch only the owned app, companion
process and device; never reset shared simulator services, other devices or accounts.

**Cleanup stages.** Enter cleanup from `finally`, but run each stage under its own guard, with its own attempt, result,
evidence and failure record, so one failed assertion cannot abort the rest:

1. Terminate the owned test app.
2. If the run replaced its build, restore the original bundle while booted and verify it before any optional launch.
3. Try optional pose and window restoration while booted, with the verified original build when a live app is needed.
   Unknown geometry needs a current original capture and an observed supported gesture, not a hard-coded size list.
   Record a failure and continue.
4. Terminate the owned app again, even if window restoration failed, and confirm it stopped before restoring data. If
   it cannot be quiesced, keep the backups and record the blocked restore rather than overwrite live data (shutdown
   may quiesce it in a later stage).
5. Stop the run-owned companion process.
6. Restore and read back appearance, text and other changed preferences while their APIs are available, each under
   its own guard.
7. Restore the initial device state: when it was `Shutdown`, shut down only the exact owned UUID through the same QA
   set. Confirm the final state.
8. Restore the original data in the quiescent state, then verify the full bundle and data manifest: every original
   file and hash, authentication and fixture state, and changed preferences, not one sample file or build label. Keep
   the app stopped afterwards; a later launch needs another restore and verification.

`simctl get_app_container` can fail with code 149 after Shutdown. Use the paths saved while booted, or resolve the
owned container from offline metadata under the recorded device and set with identity and path checks. Never guess a
container from the newest UUID or directory, or switch devices to finish.

Record every stage failure even when later stages succeed. Cleanup is verified only by the final bundle, data,
preference, process and device evidence; reaching `finally` is not success. An optional window-restore failure is
separate from data restoration. A failed reinstall or other restore stays an open issue until that stage is recovered
and verified. When changing a cleanup helper, inject an early optional-stage failure and prove that shutdown and data
restoration still run.

### Diagnose XCTest launcher identity

Before treating a test-runner connection failure as a simulator outage, run `node $S/native-qa.mjs preflight` (add
`--launcher <path>` to inspect one used earlier). It checks Apple's code requirement, identity and entitlements
without running the launcher. A copied, ad-hoc-signed `xcodebuild` loses them, and `dtarbiter` rejects it with
`-67050`; a valid ad-hoc signature is not enough. Correlate the denied PID and launcher with logs before choosing a
recovery.

Use the original selected Apple tools. Never re-sign them, transplant private entitlements, inject code, interpose
simulator APIs or reset shared services to repair launcher identity. Keep the designated SSD set and other tasks'
devices intact.

### Document selection and simulator File Provider failures

A visible file and a successful tap do not prove the app received a document URL. If the picker stays open, read the
logs **inside the selected simulator**, through its device set, before changing selectors or the parser. File Provider
FP-1005 / resolver-1012 with an empty `didPickDocumentURLs` is an OS bookmark failure, not an extraction failure;
don't infer its cause from the code. Keep the failed cases and app and Health data; don't cycle new devices or reset
private databases and shared services.

A clearly named, simulator-only document-open entrypoint can isolate that layer: accept a narrow set of invented
fixture names, call the unchanged coordinated reader and parser, then exercise real purchases, system Health handoffs
and clinical queries. Never inject parsed reports, entitlements or saved Health state. Exclude the entrypoint from
device Release builds and verify its absence in the signed distribution artifact. Record this mode and any
standard-picker coverage separately: it does not prove the blocked picker works. Keep the exact store-build physical
document-selection check before manual public release.

### Isolated local StoreKit checks

When XCTest cannot reach the QA set, purchase-controller checks can run in a separately identified,
**simulator-only QA host** launched through `simctl --set` (this needs authorization under the active tool policy and
grants no UI control). Compile the unchanged production purchase controller and shop with the app's real `.storekit`
file, Apple's `StoreKitTest` and a small entrypoint. Keep the host out of the shipping target, with its own bundle ID.

- Create `SKTestSession` from the bundled configuration. Reset defaults **before** setting `disableDialogs`, clear
  only this session's transactions, then run serialized checks through the production methods: verified purchase,
  restore into a fresh controller, refunds and `Transaction.updates`, Ask to Buy, cancellation and recoverable errors.
- If the host crashes loading `@rpath/XCTest.framework/XCTest`, get the platform from
  `xcrun --sdk iphonesimulator --show-sdk-platform-path` and pass its `Developer/Library/Frameworks` and
  `Developer/Library/PrivateFrameworks` as `SIMCTL_CHILD_DYLD_FRAMEWORK_PATH`, and `Developer/usr/lib` as
  `SIMCTL_CHILD_DYLD_LIBRARY_PATH`, to the owned QA launch only. Read the actual loader error first; never change
  global runtime paths.
- Use a fresh run ID, a bounded result wait and explicit failed checks. Record source and config hashes, host binary
  digest, Xcode and runtime, exact UUID and set, and cleanup. Keep the initial boot and status-bar state; terminate
  only the QA host.
- For a review screenshot after transaction tests, save results, relaunch a clean load-only host, wait for products and
  rendering, then capture through the authorized tool. Inspect the pixels; never paint over a leftover alert.

This proves local StoreKit and controller behavior, not live product availability, TestFlight sandbox transactions,
physical devices or UI gestures; state each scope. Compare local prices with App Store Connect; never report them as
provider prices. Don't hand these checks to the owner because one UI or XCTest route failed, or repeat a completed
exact-build physical check. [Apple SKTestSession](https://developer.apple.com/documentation/storekittest/sktestsession).

### When no Mac is available

An Android bundle can build on Linux with the Android SDK (cloud Maven downloads may be rate-limited). iOS needs
macOS: the owner's Mac or an authorized EAS macOS sandbox (`MEDIUM`; the free plan's 60 CI/CD minutes a month are
shared by every app). Prepare the whole setup script first, run one sandbox at a time, copy evidence out as text as you
go, and stop it the moment you are done. Never upgrade the Expo plan or switch accounts: say what is blocked and until
when.

## Notification delivery checks

Verify the platform configuration and delivery credential separately from the signing entitlement. For matched
preview and production artifacts, record provenance and archive integrity and which one actually ran. Keep tokens out
of tracked evidence. Exercise permission handling, the default threshold, enabling and disabling registration,
provider ticket and receipt results, visible presentation and a cold-start tap. Aggregate registration counts can
confirm server effects without publishing device tokens. Restore test subscriptions afterwards. A provider receipt
proves handoff, not presentation; emulator success proves neither physical-device QA nor store readiness.

## Native checks and truthful captures

- Drive simulators and devices with the supported native UI tools. Where they prohibit shell-driven UI, never
  substitute `adb input`, screencap or AppleScript; CLI build, install and log reads follow the active tool policy.
- **A locked-screen response** means this UI route is unavailable now, not that the Mac, toolchain or release is.
  Try other authorized routes and existing captures, and keep CLI builds, tests, logs, backend, listing and artwork
  moving. Show design previews labelled as previews, never as screenshots or completed QA. Record the unverified
  check and what you tried. Ask for an unlock only when that one check needs it and no authorized route remains;
  never bypass the lock.
- Verify the release-profile app's launch, online data, error and retry, navigation, sharing, light and dark,
  saved and offline data and recovery, large text and relevant accessibility. Capture the actual platform with build
  ID, OS, device, dimensions and appearance. Never claim an untested case passed.
- **Android Emulator captures** use its own screenshot control (`super+s` through the UI tool has saved a PNG to the
  configured folder; check **Help → Keyboard Shortcuts** and the save setting in the installed version). Copy the
  original PNG into the source-artifact folder with its dimensions and build provenance, then compose listing art
  separately. [Screenshots](https://developer.android.com/studio/run/emulator-take-screenshots),
  [extended controls](https://developer.android.com/studio/run/emulator-extended-controls).
- **OS-generated chrome.** Record the SDK or library version, OS runtime and device for each visual check, system
  navigation and toolbar backgrounds included: a transparent JS header and passing prop tests don't prove a newer
  physical OS draws no extra chrome (iOS 26+ glass capsules showed on a TestFlight build that an iOS 18 simulator never
  did). Inspect the installed version's forwarding path (such as `hidesSharedBackground` through react-native-screens)
  before choosing a fix, and verify the replacement build on the affected physical OS.
- **Design consistency.** Build success and generated tokens don't prove each surface uses them. Check real consumers
  against the design contract (text sizes, baselines, theme resources, palette, gradients); source guards fail on a
  missing or unsupported structure rather than skip it. Prove each check catches the known failure by reintroducing
  it; never update expected values or baselines just to pass. Parsed XML, source guards and prop assertions don't run
  Yoga, WidgetKit or RemoteViews: keep a separate native capture matrix (surfaces, sizes, themes, states, provenance)
  that one passed contract or capture cannot close.

### Diagnose the failing layer

| Observation | Next useful check |
|---|---|
| Emulator crashes before Android/app launch | Emulator crash product, official SDK library/Qt resource paths, CPU/image compatibility |
| Home gesture stalls with a SystemUI ANR | Identify the failing OS process and recover the emulator shell; do not label it an app crash without app-process evidence |
| APK installed but gradients/icons absent | Native image decoder logs and the installed library's actual data-URI handling (an Expo SDK 57 decoder read SVG data URIs as base64 only) |
| App launches in Expo Go but fails in custom release | Native-only modules, web-only head/router code, target configuration and release logs |
| Android widget build cannot resolve ListenableFuture | Native compile classpath/plugin dependency; an explicit Android Guava dependency has fixed it |
| Widget missing or stale | Extension/receiver packaging, widget host setup and OS refresh; distinguish "no widget" from delayed data |
| Widget flickers or resize handles disappear | Native widget/launcher logs, worker scheduling, receiver/component changes and repeated `onUpdate`; rule out an app-driven update loop before blaming UI controls |
| UI tool says the Mac is locked | Diagnose this UI route only; try supported authorized alternatives, show available previews and continue independent work as above |

A fix found for one library version or app is a lead, not a recipe: inspect the installed code first. A local
workaround for tool discovery is not a runtime dependency to ship, and is not repeated without the same evidence.

## Widgets

- Widgets need custom native builds. Check adding the widget, each supported size, preferences, refresh and offline
  timestamps apart from the app. OS-managed refresh lags, so copy never promises real time without evidence. An iOS
  Home Screen capture is evidence for that simulator and widget only.
- **Every Home Screen appearance.** Check each widget in **Default, Dark, Clear and Tinted** on a real Home Screen
  (touch and hold, the button at top left, Customize), and on the Lock Screen. Tinted and Clear flatten a widget to one
  colour, so opaque custom art becomes a blank block, with no log line and nothing in a simulator contact sheet or
  `ImageRenderer` output to warn you. Read `@Environment(\\.widgetRenderingMode)` and, when it isn't `.fullColor`,
  draw a face of type and shapes only on no background; Lock Screen accessory widgets likewise carry state only by
  shape. Restore the simulator's appearance afterwards.
- **Flicker or a refused resize.** Read native logs and scheduling before blaming the control tool, the launcher or
  input. Correlate the interruption with worker completion, receiver and component changes, `PACKAGE_CHANGED`
  broadcasts and widget callbacks: a one-time worker that recreates the widget, whose `onUpdate` enqueues another
  worker, is a loop that breaks resizing. Source dimensions show what the app declares; only stable native interaction
  verifies resizing. After a fix, verify the replacement native build stops the loop, resizes stably, renders every
  supported size and keeps saved and offline state. A merged fix, passing test or upload doesn't close the native gate;
  record diagnosis, fix and native outcome separately.
- After stopping an update loop, verify an initial refresh succeeds and the next constrained job stays scheduled: a
  quiet window could hide disabled refresh, and a pending job doesn't prove it runs.
- Switch the system theme without fetching new data: resolved text spans may keep old colors even when XML theme
  resources update.
- Compare installed provider dimensions with the launcher item's minimum span. Treat cached sizing as a hypothesis;
  verify a freshly added widget's compact and expanded behavior before claiming resize support.
