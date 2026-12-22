# iOS: local build, App Store Connect API, TestFlight and App Review

Run everything from the app repository on the owner's Mac, with the App Store Connect key from 1Password. Nothing
builds in EAS. `S=skills/skills/app-release/scripts` below.

## Credentials

The vault item (`ios.vault`) holds `credential` (the `.p8` key), `key id` and `issuer id`; one key reads every app on
the team. Plain `op whoami` fails without the `OP_KEY` token; that is expected. If an item title has characters a
secret reference cannot hold (an em dash), put its vault and item IDs in `ios.vault`; the owner need not rename it.
Once `ios.ascAppId` is known, `asc.mjs status` reads the app with no browser sign-in, so check status there first.

## Create or reuse the app record

The API cannot create the first app record: Apple's [Apps API](https://developer.apple.com/documentation/appstoreconnectapi/apps)
sends that to the website, `POST /v1/bundleIds` only registers an identifier, and `POST /v1/apps` answers 403. Don't
probe it again. Use an authorized signed-in browser or Xcode session, and keep the rest of the release moving
meanwhile. Don't extract browser cookies or go around the tool's sign-in rules ([session
continuity](accounts.md#preserve-session-continuity)); choosing an existing account or passkey is not a security
challenge. Recheck Apple's documentation at onboarding.

1. **Check for an existing record.** In the intended team, `GET /v1/apps?filter[bundleId]=<bundle-id>`. Reuse exactly
   one match; resolve a mismatch or several matches before creating anything.
2. **Create it in the UI.** [App Store Connect → Apps](https://appstoreconnect.apple.com/apps), **+ → New App**:
   platforms, store name, primary language, the registered bundle ID and a unique SKU from the app's agreed identity.
   Verify the team and fields, then Create. If the name is taken, pick a variant within the owner's scope. Never
   invent or swap a bundle ID to get past an error.
3. **Read back before retrying.** Query by bundle ID again and verify Apple ID, `bundleId`, `name`, `sku`,
   `primaryLocale` and platform. An empty first read can be propagation, not failure; never repeat Create until the
   state is known. If Apple says the app **has been created** but user access could not be saved, the record exists:
   don't click Create again, and keep the access gate open until the access Apple reports matches what was chosen
   (fix it within the existing authorization).
4. **Persist.** Save the Apple ID as `ios.ascAppId` in `app-release.config.json` (and any EAS submission profile that
   uses it), record the evidence, then run `node $S/asc.mjs status`. A draft record is not an upload, a submission or
   availability.

**Xcode fallback.** With a signed-in Xcode account: **Organizer → Archives → Distribute App → Custom → App Store
Connect → Upload**. With no record, Xcode asks for name, SKU, primary language and bundle ID; verify them, then do the
same readback. A record prompt or an archive is not an upload, and `xcodebuild -exportArchive` and `altool` never
create records ([Apple distribution guide](https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases)).

App Privacy answers and how to publish them are in [privacy](privacy.md); legal, tax and identity gates in
[accounts](accounts.md).

## Release loop

### Reviewed native projects and existing signing

Expo prebuild and automatic signing are the defaults.

- **A reviewed native project to keep:** `ios.prebuild: false` and `ios.infoPlist` relative to `ios/`. Commit the
  workspace, app project, shared scheme, Info.plist, Podfile and Podfile.lock; `archive` refuses untracked inputs, a
  literal `CFBundleVersion` and preparation that changes source. Review and commit real generated changes; never
  discard them to make a build look clean. This mode regenerates no icons, launch assets or other plugin output:
  update those native assets yourself when the app config changes.
- **A bare Xcode project** (no Expo, no `ios/`, no CocoaPods): `ios.project` is the `.xcodeproj` relative to
  `projectDir`, with `prebuild: false`, and `infoPlist` is relative to `projectDir`.
- **A team with no registered devices** gets "Your team has no devices from which to generate a provisioning
  profile", and forcing `CODE_SIGN_IDENTITY=Apple Distribution` conflicts with automatic signing. Set
  `ios.archiveSigning: "export"`: the export signs with the distribution certificate and an App Store profile, which
  need no devices. It cannot carry entitlements such as an app group, and `archive` refuses that.
- **An installed distribution identity already verified for the team:** `ios.signing.style: "manual"`, `certificate`
  (its 40-character SHA-1) and `profile` (name or UUID). Keep the private key and keychain password out of Git, and
  confirm the profile covers this bundle, team and capabilities. Manual mode exports one app, so not for extensions
  that need their own profiles.

A successful App Store export proves the distribution path; local signature checks and fixture tests do not.

### Commands

1. **Start from facts.** Pull, `ledger.mjs status`, then `node $S/asc.mjs status`.
2. **Prove it compiles and launches, for free.** The repository's checks, then `CI=1 npx expo prebuild -p ios
   --no-install --clean`, `cd ios && LANG=en_US.UTF-8 pod install` (CocoaPods needs UTF-8), and a Release simulator
   build: `xcodebuild -workspace <W> -scheme <S> -configuration Release -sdk iphonesimulator -destination
   'generic/platform=iOS Simulator' ARCHS=arm64 ONLY_ACTIVE_ARCH=YES -derivedDataPath
   /Volumes/ssd/builds/xcode/<slug> build`. Launch it on the **latest iOS** simulator and use the app. Check
   `xcodebuild -version`, `xcodebuild -checkFirstLaunchStatus` and `xcrun simctl list runtimes` first: a new Xcode can
   need its license accepted or a matching simulator runtime, a local prerequisite, not an app defect.
3. **Archive** from a clean checkout of the commit you mean to ship (normally the merge commit on `main`):
   `node $S/ios-release.mjs archive` (about 7 minutes). It picks the next build number and writes `summary.json`. An
   export reserves its number at Apple, so an archive never uploaded skips one; that is harmless. `archive --build-number
   N` runs before the app record exists, so prepare the `.ipa` while the record is made; `validate` and `upload` need
   the record. Keep the repository untouched while it runs (see Gotchas).
4. **Validate, then upload, without asking.** TestFlight never waits on the owner (James, 2026-11-19): `validate <N>`,
   then `upload <N>` (it waits 5 to 30 minutes for Apple's processing), then the groups below, in the same run; report
   afterwards. Use Transporter if `altool` breaks.
5. **TestFlight.** `ios-release.mjs testers <N>` puts the build in the internal group (`ios.testflightGroup`) and
   makes sure the owner can receive it; a failure names the fix. Add another internal tester (a user of that team)
   with `POST /v1/betaTesters` (username as `email`, names, `betaGroups`). `MISSING_EXPORT_COMPLIANCE` is answered from
   the app's verified encryption use, never inferred from group access. A tester's past installs are not evidence
   they tested this build.

   For each external group: `ios-release.mjs beta-group <N> --group "<name>" --what-to-test <file>`. A rejected or
   expired build needs a new build. Beta App Review also needs the app's Test Information once (beta description,
   feedback email, review contact); Apple's error names a missing field. Approval usually takes under a day: rerun the
   command or `asc.mjs status` to read it.

   **One build of a version in Beta App Review at a time** (Apple's rule). When `beta-group` exits 3 with the build
   queued behind an earlier one, leave the earlier build in review; never expire it to jump the queue. Rerun
   `beta-group` for the new build once the earlier one reads approved or rejected, and keep the TestFlight gate open
   with that next action.
6. **Store data.** `asc.mjs listing`, `age-rating`, `pricing` (first release, or a price change), `screenshots`,
   `review-details`; then `status` until every screenshot reads `COMPLETE`. Before patching copy on a version Apple has
   seen, compare the live values with the repository's previous copy so only the intended change goes out. Derive
   `contentRightsDeclaration` from this app's shipped content; never copy another app's answer.
7. **Attach and submit.** `asc.mjs attach-build <N>`, then with the owner's approval `asc.mjs submit --confirm`. Say
   "submitted" only after `WAITING_FOR_REVIEW` reads back on the version and the submission; `READY_FOR_REVIEW` is
   still a draft, and an EAS Submit or TestFlight build is not a submission. To put a newer build in front of App
   Review, the owner must approve giving up the version's place in the queue; then recheck listing and screenshots
   against the new build, `asc.mjs withdraw --confirm`, `attach-build <N>` and `submit --confirm`.
8. **Release.** Every version is `AFTER_APPROVAL` ("No app is manual" in [SKILL.md](../SKILL.md#authority)). Record
   provider distribution state and public App Store availability separately.

## Listing localizations

Store data's `listing.localizations` adds App Store listings in more languages ([config](config.md), the `listing`
row; codes are `APP_STORE_LOCALES`, from Apple's
[locale shortcodes](https://developer.apple.com/documentation/appstoreconnectapi/managing-metadata-in-your-app-by-using-locale-shortcodes)).
For the United States storefront Apple also shows `ar-SA`, `zh-Hans`, `zh-Hant`, `fr-FR`, `ko`, `pt-BR`, `ru`, `es-MX`
and `vi` ([App Store localizations](https://developer.apple.com/help/app-store-connect/reference/app-information/app-store-localizations)).

- **`listing` writes them.** It checks every language before any write and names what to fix, then creates or patches
  each and reads it back. It is safe to rerun. A field left out of store data is left as it is. `status` shows what
  it would change. No command deletes a language. A new app's first `listing` with languages is an ordinary write,
  not a test.
- **When a language's write fails,** fix that language in store data in the app's pull request and run `listing`
  again:
  - **A name Apple says is taken** in that language: use the primary `listing.name`.
  - **A readback that differs only by spaces or line ends** Apple trimmed: make store data match what Apple saved.
  - **A field Apple refuses** (a character, a length): fix the text; never drop the language to get past it.

  Record the failure and fix in the app's release ledger and add the case here. One language never holds the release:
  if it cannot be fixed in the run, take it out of store data in the same pull request, say so in the report, and ship
  the rest.
- **Release notes are per language and per version** ([daily review run](daily-review-run.md), "A listing change
  ships").
- **Media falls back.** A language with no screenshots or preview shows the primary language's
  ([Localize app information](https://developer.apple.com/help/app-store-connect/manage-app-information/localize-app-store-information)),
  so no language needs its own. Deleting a language reverts its storefronts to the primary language.
- **Check the public store** with `https://itunes.apple.com/lookup?id=<id>&country=<cc>&lang=<lang>` (Hebrew needs
  `country=il&lang=he`). The web pages for `id` and `th` open in English unless the URL ends `?l=id` or `?l=th`.
  Compare against the text that was submitted: a change merged after submission waits for the next version. The
  next version keeps languages made through the API (Importron 1.0.2, all nine, 2026-12-11).

## Screenshots per language

A language can show its own screenshots so its captions are in its own words. The app's own screens stay as they are;
only the caption text around each screen is translated. Store data `localizedScreenshots` is keyed by a locale in
`listing.localizations` ([config](config.md)); a language left out falls back to the primary screenshots.

- Run `listing` first (it makes the language's version localization), then `screenshots`, which checks every
  language's files before any write and names the locale and file to fix.
- **When a language fails,** fix its files or store data in the app's pull request and run `screenshots` again. A file
  Apple already holds with other bytes must be deleted in App Store Connect or given a new file name. If it cannot be
  fixed in the run, take that language out of `localizedScreenshots` (it falls back to the primary), say so in the
  report, and ship the rest.
- A language's own screenshots show only on its storefront. Not yet seen: whether a new version keeps API-made
  language sets. Check on the app's next release, compare with `status`, and record it in the app's release ledger
  and here.

## Unattended review submissions

The daily Mac task's steps, approvals and Never list are in [the daily review run](daily-review-run.md).

Provenance is the build's `summary.json` from `ios-release.mjs archive`. A build without one (a cloud build) needs
`<state>/provenance/<ascAppId>-<version>-<build>.json` with `commit` (full hash), `appleBuildId`, `evidence`, and
`cleanTree` if proven. Write it only from provider records, such as EAS `gitCommitHash` matched to Apple's build id;
never infer a commit from dates.

## First-subscription review

A first subscription can need review with the app version. Its review targets are review-version resource IDs, not
the product's Apple ID or its StoreKit `productId`. Set them in store data `subscription` ([config](config.md)); find
them through the app's `subscriptionGroups`, that group's `subscriptions` and `versions`, and the subscription's
`versions`. Product creation, localization, pricing, availability and review evidence are separate setup; this
capability decides none of them.

`submit --confirm` checks ownership and the exact item set before any write. Keep the two review-version fields only
while those exact versions belong in this submission. Once they settle, read provider state, then remove them or set
the next intended versions. Never remove fields to get past a conflict or to send a smaller set.

## In-app purchase review

Consumable and nonconsumable purchases use their own review item, set in store data `inAppPurchases` ([config](config.md)).
Only rows with `reviewVersionId` go to review: omit it for a product that does not need review now.

- Creation, type, localization, pricing, availability, review screenshot and review version are separate setup; read
  their state before choosing a version. A version list can be empty. While metadata is incomplete, a product GET that
  includes a missing related resource can answer 404: read the plain product and its related endpoints before
  retrying creation.
- **Review screenshot:** set the row's `reviewScreenshot` to a native image file and run `asc.mjs
  iap-review-screenshots`; rerun until it reads `COMPLETE`. Capture real purchase UI and record whether it came from a
  local StoreKit QA host or the store build. A local test passing does not prove the product works in TestFlight.
- Change a review-version field only when the intended review scope changes, after reading provider state; never to
  get past a conflict.

## When App Review rejects

1. **See it in the API.** `status` shows the version `REJECTED` and the submission `UNRESOLVED_ISSUES`, and what to do
   for a Kids Category or a 4.3 notice.
2. **Read the message where it is.** The API has no Resolution Center endpoint; don't guess paths. Read the
   submission's Messages in App Store Connect
   (`https://appstoreconnect.apple.com/apps/<ascAppId>/distribution/reviewsubmissions`) or Apple's email through the
   Gmail connector (the email may hold only a link). If the Browser connector shows no usable tabs, try Computer Use
   and the signed-in Chrome session, through each tool's documented interface (no AppleScript, private endpoints or
   weakened browser security), before asking the owner to paste anything; an empty connector list does not mean
   Chrome is unavailable. Verify the team and app first; one login can hold several teams. A queued request to open a
   page is not a page read. Then follow [review evidence](review-evidence.md).
3. **Give the answers and attachments.** Answers go in store data `review.notes`, then `review-details`. A local file
   goes in with `asc.mjs review-attachment <path>`; correspondence files go through the reply's **Attach File**
   ("Attach the owner's recording" below). Keep large media in `/Volumes/ssd/projects/<slug>/`, not the repository.
4. **Follow Apple's next step.** If the message says to reply without resubmitting, send the verified answers and
   wait. Otherwise, with the owner's approval, `submit --confirm` marks the rejected items resolved and sends the
   submission again (or replaces a submission that cannot take new items). Run it only once every issue in the
   message is fixed. A posted reply does not resubmit; only the owner's request to resubmit authorizes it. Keep a
   receipt in the repository (submission id, build, what changed) and record `apple.review`.
5. **Prevent a repeat** ([ledger](ledger.md), "Rejection recovery and prevention"): where `asc.mjs` can detect the
   cause, the prevention is a check that refuses before any write.

By guideline:

- **2.1, Clinical Health Records:** follow the [four questions](app-types.md#clinical-health-records).
  Check the current message even if a previous build received the same request.
- **2.1, per-use charges:** answer as [app types](app-types.md) "Per-use consumable purchases" says, in Notes and the
  reply. Keep earlier answers when fitting Notes in Apple's limit. When only the review package changes, keep the
  verified build.
- **2.1, a Kids Category app:** reply in the submission's Messages with the notes' answers, then `submit --confirm`
  the same build ([app types](app-types.md), "Kids apps").
- **2.1, a new developer:** expect a physical-device recording on the latest iOS ([review
  evidence](review-evidence.md#device-recordings)) and notes on purpose and audience, setup (no login), external
  services, regions, and regulated services or third-party content. Follow the actual request each time.
- **4.3 (Spam) and 4.2.6:** if the app is original, **reply and do not resubmit**; an unchanged resubmission is
  rejected again. Answer every question from evidence ([review evidence](review-evidence.md)). `submit` refuses a
  duplicate record on the team or a placeholder (`test1`, `demo`) in the bundle ID, SKU, name or listing addresses;
  its message says how to fix or waive it. Create one record per app, with its final bundle ID, before the first
  build, and host the pages on the team's website (`https://ouro-apps.vercel.app/<slug>/privacy/` for Ouro).
- **4.2, minimum functionality:** improve the workflow a fresh install offers before resubmitting; marketing claims do
  not fix it ([review evidence](review-evidence.md#minimum-functionality)).

## Game Center

When store data has `gameCenter`, `asc.mjs game-center` sets up the capability (needs `ios.bundleIdResource`), Game
Center and each leaderboard, and adds them to the open review submission; it is safe to rerun. For a release that adds
or changes the capability: `game-center`, then a new build (a profile carries the capabilities it was made with, and
Apple-managed signing makes a fresh one), then `game-center` again after `attach-build`, then `submit --confirm`.

## Gotchas

- **A new app group must be registered by hand first.** The API has no App Group resource. Until the group exists on
  every bundle ID, `archive` fails with a misleading "Authentication failed: Make sure a bearer token was provided"
  and "No profiles for …". In the Developer portal: check the team first (the owner has two), register it under
  Identifiers → App Groups typing the identifier **without** its `group.` prefix (the field adds it), then on each
  bundle ID: App Groups → Configure, select it, Save, Confirm.
- **Keep the repository untouched while `archive` runs.** A file written meanwhile makes the build dirty, and
  `upload` refuses it. Put captures outside the repository.
- **`age-rating` lists the questions store data leaves unanswered;** answer every one Apple requires (it has required
  `socialMedia`).
- **iOS 27 SDK builds need the UIScene life cycle,** or the app stops at launch. After an Expo upgrade, check the scene
  config plugin still matches the template and launch on iOS 27.
- **Upload metadata can lag a processed build:** `buildUploads` can read `PROCESSING` while the build is `VALID` and in
  TestFlight. Read each resource before diagnosing a stall; never reupload to clear a lagging status.
- **Approval closes a version's build train** ("The train version … is closed"). Raise the version in store data and
  the native projects together.
- **Build numbers only rise.** A simulator bundle may carry another number than the store build of the same source;
  never relabel it.
- **Simulator control:** the Simulator panel drives only devices the owner granted; `xcrun simctl io <device>
  screenshot` reads the screen without a grant.
- **Promotional text changes on the live version with no review;** `listing` writes only an editable version, and
  app-marketing's `marketing.mjs promo` writes the live one. Don't hold it for a new version.
- **Pick categories from the API** (`GET /v1/appCategories/GAMES/subcategories`); Apple retires some.
- **AI services and China mainland (Guideline 5).** A generative AI service needs a licence there. `submit` refuses a
  listing naming one while China is on sale. Leave China out (`pricing.excludeTerritories: ["CHN"]`, then `pricing`),
  or take the names and the feature out of the China version and say so in the review notes.
- **Name the service an app works with** (an importer, a widget, a tracker) plainly in its description, screenshots,
  website and videos, the way 4.1(a) allows: people search for the service.
- **Companion apps under Guideline 4.1(a)** (Plenty, 2026-11-10). Before the first submission: keep the other
  service's names out of the app name, subtitle, keywords and icon; show none of its logos or art; put a
  not-affiliated line and trademark credit in the description; and explain in `review.notes` why the names are
  needed. If rejected anyway, the owner chooses between removing the names (new screenshots, preview and neutral
  sample labels) and contesting in Messages; check the store for comparable approved listings first, and record them
  and the outcome in the app's ledger.
- **A web view is the app's own content (Guidelines 2.1(b), 3.1.1).** An app that sells nothing shows no price, plan
  or upgrade offer in any web view ([standards](standards.md#embedded-web-pages)); say in `review.notes` that it
  sells nothing and what the web view can show.
- **Encryption:** set `usesNonExemptEncryption` (usually false, via `ITSAppUsesNonExemptEncryption`) so a build does
  not wait on export compliance.

## App Review in depth

#### Review contact and API semantics

**Never ask the owner for a review contact or phone before `review-details` has run.** It reuses the team's newest
complete contact, or the same person's number from another app. It asks only when a changed contact has no number on
file: then set `ASC_REVIEW_PHONE`. Never invent a placeholder. A failed or lost save is not saved notes: read the
provider state before retrying ([Apple review-details API](https://developer.apple.com/documentation/appstoreconnectapi/app-store-review-details)).

**App Compliance forms can block a submission** (Pipsqueak 1.1, 2026-11-19). `submit` turns Apple's 409 into the
forms to answer and stops with nothing sent. The answers are declarations under that country's law (such as China's
Security Assessment and AI Generated or Synthetic Content), so they are the owner's, as is leaving the country out.
Whether bundled AI voice or art counts is the owner's call, never a guess.

**Review notes are at most 4000 characters.** `review-details` refuses longer notes, and `status` prints `review
notes problem:`, so read `status` before merging a pull request that adds to them. Shorten older sections rather
than drop what this version needs.

#### Attach the owner's recording

- **Look for what exists first.** Before selecting again, exporting again or asking the owner to move a file, check
  the saved-artifact location. Check the bytes, duration and playback against the intended recording; a filename or a
  status label proves neither success nor failure.
- **Use the supported route.** Use a public API when it covers the destination and a usable file exists. In an App
  Review reply, or when the owner asks for **Attach File**, open that control's own chooser first (it may offer
  **Media → Photos/Movies**). One chooser missing a source is no reason for broad photo-library grants. Build an
  exporter only after the supported routes show a real limit; record why and keep it to the requested file.
- **Verify delivery.** Check the upload finished and the file opens where the reviewer asked for it; App Review
  Information attachments and reply attachments are separate. The review-information slot takes one file (HTTP 409 "There can be max of 1 attachment"):
  combine several images into one labelled file, or use the reply control. A chosen file, an upload, a draft or a
  sent reply is not an accepted resubmission.

#### TestFlight preparation is not physical QA

A build ready for testing, in a group, an invitation, an install and a finished test are separate facts. Record the
tester count and whether invitations went out, then verify the build was installed and tested on the devices required.
If a tester sees **No Builds Available**, check group membership and invitation state; there is no group-level
**Resend** control. Keep device identifiers and tester details out of shared ledgers.

**Review acceptance is not paid availability** ([app types](app-types.md), "Paid downloads").
