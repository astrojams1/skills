# App configuration and store data

Every app that uses this skill has two files in its repository. The scripts find them by walking up from
the current directory, so run every command from the app repository (`APP_RELEASE_CONFIG` names another
configuration file).

1. **`app-release.config.json`** at the repository root: store identity, vault items, build settings and
   ledger paths. Public identifiers only; never a key, password, phone number or bank detail.
2. **The store data file** it names (`storeData`): everything the stores display — listing copy for both
   stores, age-rating answers, review notes, pricing, screenshots, Play graphics, Game Center.

Start from [app-release.config.example.json](../assets/app-release.config.example.json) and
[store.example.json](../assets/store.example.json).

## app-release.config.json

| Field | Meaning |
|---|---|
| `app`, `slug`, `repository` | Display name; short id for build folders and run ids; repository URL |
| `type` | `game`, `news`, `utility`… — selects the checklist in [app types](app-types.md) |
| `projectDir` | The Expo project (where `ios/` and `android/` are generated), relative to the repository; `.` by default |
| `storeData` | The store data file, relative to the repository |
| `buildRoot` | Where archives and bundles go: `<buildRoot>/xcode/<slug>/release/<N>/` and `<buildRoot>/android/<slug>/<code>/`. The owner's Mac uses `/Volumes/ssd/builds` |
| `buildShaEnv` | The variable that carries the short commit into the app (`EXPO_PUBLIC_BUILD_SHA` by default) |
| `ledger.gates`, `ledger.view` | The JSON release ledger and its generated Markdown view |
| `ledger.runs` | The hand-written run log (one dated entry per run, bug-fix table, costs, lessons) |
| `feedback.email` | Where the in-app Send Feedback control sends mail; the address the support page shows too ([standards](standards.md)) |
| `standards.optOut` | Optional `{ "<standard id>": "<reason>" }`: a standard this app cannot have, and why ([standards](standards.md#opting-out)) |
| `activityLog` | The owner's shared agent activity ledger (`~/Library/Application Support/AgentActivityLedger/events.jsonl`, the only file its helper writes); each `ledger.mjs record` is appended there too. Omit to skip |

`ios`:

| Field | Meaning |
|---|---|
| `ascAppId` | The App Store Connect app id (Apple ID), from the app record |
| `bundleId`, `bundleIdResource` | The bundle identifier and its resource id (`GET /v1/bundleIds`), needed for capabilities such as Game Center |
| `teamId` | The signing team; every bundle in the `.ipa` must be signed by it |
| `scheme`, `workspace` | The Xcode scheme; the workspace defaults to `<scheme>.xcworkspace` |
| `prebuild`, `infoPlist` | Default `prebuild: true` regenerates with Expo. `false` uses a reviewed tracked native project and requires `infoPlist` relative to `ios/` (or to the project directory with `project`); see [iOS](ios.md#reviewed-native-projects-and-existing-signing) |
| `project` | A bare Xcode app with no Expo config and no CocoaPods: the `.xcodeproj` path relative to `projectDir`. Needs `prebuild: false`; archives with `-project` from `projectDir` and skips Expo and `pod install` |
| `archiveSigning` | `archive` (default) signs while archiving; `export` archives unsigned and lets the App Store export sign. Use `export` for a team with no registered devices, where automatic archive signing cannot get a development profile. Automatic signing only; refused when the app has `requiredEntitlements` or an `appGroup`, because the unsigned archive carries no entitlements and the export would ship without them |
| `signing` | Defaults to `{ "style": "automatic" }`. Manual single-app export requires `{ "style": "manual", "certificate": "<40-character installed certificate SHA-1>", "profile": "<verified profile name or UUID>" }`; no private key or password belongs in config |
| `buildNumberEnv` | The variable the app config reads for `ios.buildNumber` during prebuild |
| `vault` | The 1Password item holding the App Store Connect key (`op://API Tokens/App Store Connect`) |
| `testflightGroup` | The internal TestFlight group whose testers get each build (`Release QA`) |
| `testers` | Emails always added to that group on every team; each must be an App Store Connect user of the team (`["astrojams1@gmail.com"]`, the owner) |
| `requiredEntitlements` | Entitlements the signed app must keep, such as `{"com.apple.developer.game-center": true}` or `{"aps-environment": "production"}` |
| `appGroup` | An app group every bundle, extensions included, must be signed with (widgets) |
| `pruneScreenshots` | `true` lets `asc.mjs screenshots` delete App Store screenshots and whole sets the store data no longer lists; by default they are reported and left in place |
| `scrubPublicEnv` | `false` keeps inherited `EXPO_PUBLIC_*` values and `.env` files; by default both are dropped |

`asc.mjs` requires the app/bundle identity, vault and platform (defaults apply), plus the store data file.
It does not require the Xcode-only `teamId`, `scheme` or `buildNumberEnv`: store access can be checked while
signing authority is still unverified. `ios-release.mjs` retains the full iOS requirements, including those
signing/build settings. A successful API read never establishes the signing team; leave it unverified
until supported by account evidence. Empty or null required fields fail before external work.

`android`:

| Field | Meaning |
|---|---|
| `package` | The application id; Play never lets it change, and a free app can never become paid under it |
| `vault` | The 1Password item with attachments `upload.jks`, `play-service-account.json` (and `google-services.json` for push) and the field `keystore password` |
| `keyAlias` | The upload key's alias (`upload`) |
| `versionCodeEnv` | The variable the app config reads for `android.versionCode` during prebuild |
| `artifactName` | File name stem for the `.aab` and APK |
| `minTargetSdk` | The lowest target SDK Play accepts (36 since 31 August 2026) |
| `googleServices` | `true` passes the vault's Firebase file to prebuild as `GOOGLE_SERVICES_JSON` (push) |
| `requiredResources` | Resources the bundle must contain, such as `string/google_app_id` for push |
| `blockedPermissions` | Permissions the merged manifest must not request |
| `holdForReview` | `true` makes every Play commit `--hold` (`changesNotSentForReview`): the owner sends changes for review from Publishing overview |

Environment overrides, for a run without the vault: `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_PRIVATE_KEY_PATH`;
`ANDROID_UPLOAD_KEYSTORE`, `ANDROID_UPLOAD_KEYSTORE_PASSWORD` (or the pre-v2 `<APP>_ANDROID_KEYSTORE[_PASSWORD]`); `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON`;
`GOOGLE_SERVICES_JSON`; `ASC_REVIEW_PHONE`.

## Store data

| Field | Used by | Meaning |
|---|---|---|
| `version` | `asc.mjs` | The marketing version being prepared (`1.0.0`); `listing` creates or renames the iOS version to it |
| `assetLibrary` | `asc.mjs assets` | A list of `{ file, category, placementType, placementGroup }`: the product page header (`PRODUCT_PAGE_HEADER_ASSET`, `DEFAULT_PROFILE`), the search-results creative (`APP_STORE_SEARCH_RESULTS_ASSET`, `DEFAULT_PROFILE`), app preview videos (`APP_PREVIEW` on the profile its screenshots use, such as `IPHONE_DYNAMIC_ISLAND_MEDIUM_PROFILE` or `IPAD_13_PROFILE`, with an optional `previewFrame` time code `HH:MM:SS:FF` for the poster) and screenshots for profiles with no screenshot display type, such as iPhone Duo (`APP_SCREENSHOT`, `IPHONE_DUO_PROFILE`). Categories are `CREATIVE_ASSETS` and `APP_SCREENSHOTS_AND_PREVIEWS`. A `.mov`, `.mp4` or `.m4v` file is a video; keep large videos out of Git (an absolute path to the app's project home works) and record their SHA-256 beside the entry |
| `promotion` | `asc.mjs status`, `submit` | `waived`: an item of the "Every release" list (`preview`, `header`, `search`, `nomination`) and why it is not being done, at least 20 characters: the owner's decision or a demonstrated capture dependency. `submit` refuses on any item with neither a result nor a reason ([promotion](promotion.md)) |
| `nominations` | `asc.mjs nominate` | Featuring nominations: `{ name, type (APP_LAUNCH, APP_ENHANCEMENTS or NEW_CONTENT), description, publishStartDate }` plus optional `publishEndDate`, `deviceFamilies`, `locales`, `notes`, `supplementalMaterialsUris`, `hasInAppEvents`, `launchInSelectMarketsFirst`, `preOrderEnabled`. Matched by name, so a rerun never nominates twice |
| `appPrivacy` | `standards.mjs audit`, `privacy-label.mjs`, `asc.mjs submit` | The App Privacy answers App Store Connect must show: `collected`, a list of `{ type, purposes, linked, tracking, why }` in App Store Connect's names (`"Product Interaction"`, `["Analytics"]`), `[]` for Data Not Collected; `published` records the label read from the App Store page and when. It must match the privacy manifest; a type collected outside the app's code carries `notInManifest` with the reason ([privacy](privacy.md#the-privacy-label-gate)) |
| `events` | `asc.mjs events`, `submit` | In-App Events ([promotion](promotion.md#in-app-events)): `{ referenceName, badge, why, start, end, publish, text: { name, shortDescription, longDescription }, media: { card, details } }` plus optional `shipsWith` (the first app version carrying the event's content), `localizations` (keyed by locale, same `text` shape), `territories` (three-letter codes; every storefront when left out), `purpose`, `priority` and `purchaseRequirement`, and a required `deepLink` (App Review refuses an event without one; a URL scheme or universal link the build declares). Times are ISO 8601 with an offset. `why` says what really happens in the app. Matched by `referenceName`, so a rerun never makes a second event |
| `listing` | `asc.mjs listing` | `locale`, `name`, `subtitle`, `promotionalText`, `description`, `keywords`, `whatsNew` (sent only once a version is live; required on every update), `supportUrl`, `marketingUrl`, `privacyPolicyUrl`, `copyright`, `primaryCategory`, optional `primarySubcategories` (games only) and `secondaryCategory`, `contentRightsDeclaration` (`asc.mjs listing` always sets `AFTER_APPROVAL`; there is no release setting). Optional `localizations`: an object keyed by App Store Connect locale code (`es-MX`, `fr-FR`, `zh-Hans`; the codes Apple accepts are `APP_STORE_LOCALES` in `scripts/lib/listing-localizations.mjs`), each `{ name, subtitle, keywords, description, promotionalText, whatsNew }`. `name`, `keywords` and `description` are required; limits are name and subtitle 30, keywords 100 characters (UTF-16 units; 2.30.1), promotional text 170, description and `whatsNew` 4,000 characters; `whatsNew` follows the primary rule; the primary `locale` may not appear. URLs come from the primary listing. `listing` creates and verifies each language after the primary one and never deletes one; a language's screenshots are `localizedScreenshots` ([iOS](ios.md), "Listing localizations") |
| `ageRating` | `asc.mjs age-rating` | Answers keyed by Apple's current attribute names; unknown keys are reported, unanswered ones listed |
| `review` | `asc.mjs review-details` | `notes` (4,000 characters), `demoAccountRequired`, optional `firstName`, `lastName`, `email`. Omitted fields retain this version's existing contact/notes/demo requirement. With no contact named and none on the version, the team's newest complete contact from its other apps is used, name and phone together. A named contact's phone comes from `ASC_REVIEW_PHONE`, this version's same contact, or that same person (same email, else same name) on the team's other apps. Another person's number is never used |
| `pricing` | `asc.mjs pricing` | `baseTerritory` (`USA`) and `basePrice` (`0` for free, `1.00`…); Apple equalizes other storefronts. `excludeTerritories` lists storefronts the app is not sold in (`["CHN"]` for an app that names an AI service, see [iOS](ios.md) gotchas); `pricing` turns them off and every other territory on |
| `screenshots` | `asc.mjs screenshots` | Groups `[{ "displayType": "APP_IPHONE_67", "files": [...] }]`, or `{ "manifest": "store/assets/manifest.json", "base": "store" }` to read an asset manifest's `ios` entries |
| `localizedScreenshots` | `asc.mjs screenshots`, `status`, `review-sweep.mjs sweep` | Optional object keyed by a locale in `listing.localizations`; each value takes either `screenshots` shape. Only display types the primary lists, 1 to 10 files each, at a pixel size the primary uses. A language left out falls back to the primary screenshots ([iOS](ios.md), "Screenshots per language") |
| `gameCenter` | `asc.mjs game-center` | `leaderboards`: `vendorIdentifier`, `referenceName`, `defaultFormatter`, `submissionType`, `scoreSortType`, `localization` |
| `subscription` | `asc.mjs submit` | Optional first-subscription review identity: `appStoreId` (product resource ID), `groupId`, `productId`, `subscriptionVersionId`, `subscriptionGroupVersionId`. When either review-version ID is set, all five fields are required and verified through API parent collections. Product pricing, creation and readiness are separate setup; see [iOS subscriptions](ios.md#first-subscription-review) |
| `inAppPurchases` | `asc.mjs submit`, `iap-review-screenshots` | Optional array of `{appStoreId, productId, reviewVersionId, reviewScreenshot}` for consumable/nonconsumable IAP review. Only rows with an explicit `reviewVersionId` are submission targets; selected rows require all three nonempty IDs and unique product/version identities. `reviewScreenshot` optionally names a repository-relative native image file for the parent product's required review screenshot; see [IAP review](ios.md#in-app-purchase-review). Ownership is checked before mutation |
| `google` | `play.mjs` | `locale`, `title` (30), `shortDescription` (80), `fullDescription` (4,000), optional `video`, `contactEmail`, `contactWebsite`, and `images`: `icon`, `featureGraphic`, `phoneScreenshots` (2–8; a list, or `{ manifest, base, prefix }`), optional tablet screenshots |

Keep store copy in one place: other docs and pages link to the store data rather than copying it.

## Onboarding a new app

1. Add the skills submodule (`skill-orchestrator`), or update it, so `skills/skills/app-release/` exists
   (mount it at `vendor/skills/` if the repository already has a `skills/` folder of its own).
2. Write `app-release.config.json` and the store data file; make the app config read `buildNumberEnv`,
   `versionCodeEnv` and `buildShaEnv`.
3. `node skills/skills/app-release/scripts/ledger.mjs init --objective "…"`, then record `scope` with the
   platforms, monetization, territories and release behavior the owner chose.
4. Build in the [app standards](standards.md) from the start: copy the Send Feedback reference for the app's platform,
   set `feedback.email`, link the privacy and support pages in the app, and run `node
   skills/skills/app-release/scripts/standards.mjs audit` until it passes. The first `archive` or `bundle` refuses
   otherwise.
5. Write a thin repository skill (see [the template](../assets/repo-skill.template.md)) that points here
   and adds only this app's facts and gates.
6. Read [accounts](accounts.md) for what the shared developer accounts already have, and [app types](app-types.md).
7. For a first iOS release, create or reuse the App Store Connect record with the authorized browser or
   Xcode workflow in [iOS onboarding](ios.md). Verify team, bundle ID, name, SKU, primary locale and
   platform; persist its verified Apple ID as `ios.ascAppId`, then run `asc.mjs status`. Leave the ID empty
   while unverified; never copy another app's ID or treat the public API's missing create operation as
   a requirement that the owner create it manually.
