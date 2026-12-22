# App configuration and store data

Every app that uses this skill has two files in its repository; run every command from the app repository, since the
scripts find them by walking up from the current directory (`APP_RELEASE_CONFIG` names another file).

1. **`app-release.config.json`** at the repository root: store identity, vault items, build settings and ledger paths.
   Public identifiers only; never a key, password, phone number or bank detail.
2. **The store data file** it names (`storeData`): everything the stores display.

Start from [app-release.config.example.json](../assets/app-release.config.example.json) and
[store.example.json](../assets/store.example.json); `scripts/lib/config.mjs` holds the required fields and defaults
and names what is missing.

## app-release.config.json

| Field | Meaning |
|---|---|
| `app`, `slug`, `repository` | Display name; short id for build folders and run ids; repository URL |
| `type` | `game`, `news`, `utility`…: selects the checklist in [app types](app-types.md) |
| `projectDir` | The Expo project (where `ios/` and `android/` are generated), relative to the repository |
| `storeData` | The store data file, relative to the repository |
| `buildRoot` | Where archives and bundles go; the owner's Mac uses `/Volumes/ssd/builds` |
| `buildShaEnv` | The variable that carries the short commit into the app |
| `ledger.gates`, `ledger.view`, `ledger.runs` | The JSON release ledger, its generated Markdown view, and the hand-written run log |
| `feedback.email` | Where Send Feedback sends mail; the support page shows it too ([standards](standards.md)) |
| `standards.optOut` | `{ "<standard id>": "<reason>" }`: a standard this app cannot have, and why ([standards](standards.md#opting-out)) |
| `activityLog` | The owner's shared agent activity ledger (`~/Library/Application Support/AgentActivityLedger/events.jsonl`); each `ledger.mjs record` is appended there too. Omit to skip |

`ios`:

| Field | Meaning |
|---|---|
| `ascAppId` | The App Store Connect app id (Apple ID), from the app record |
| `bundleId`, `bundleIdResource` | The bundle identifier and its resource id (`GET /v1/bundleIds`), needed for capabilities such as Game Center |
| `teamId` | The signing team; every bundle in the `.ipa` must be signed by it |
| `scheme`, `workspace` | The Xcode scheme and workspace |
| `prebuild`, `infoPlist` | `prebuild: true` (default) regenerates with Expo; `false` uses a reviewed tracked native project and needs `infoPlist` relative to `ios/` (or to the project directory with `project`); see [iOS](ios.md#reviewed-native-projects-and-existing-signing) |
| `project` | A bare Xcode app with no Expo config and no CocoaPods: the `.xcodeproj` path relative to `projectDir`. Needs `prebuild: false` |
| `archiveSigning` | `export` archives unsigned and lets the App Store export sign: for a team with no registered devices, where automatic archive signing cannot get a development profile. Automatic signing only, and refused with `requiredEntitlements` or an `appGroup` |
| `signing` | Manual single-app export: `{ "style": "manual", "certificate": "<40-character installed certificate SHA-1>", "profile": "<verified profile name or UUID>" }`; no private key or password belongs in config |
| `buildNumberEnv` | The variable the app config reads for `ios.buildNumber` during prebuild |
| `vault` | The 1Password item holding the App Store Connect key (`op://API Tokens/App Store Connect`) |
| `testflightGroup` | The internal TestFlight group whose testers get each build (`Release QA`) |
| `testers` | Emails always added to that group; each must be an App Store Connect user of the team (the owner, `astrojams1@gmail.com`) |
| `requiredEntitlements` | Entitlements the signed app must keep, such as `{"com.apple.developer.game-center": true}` or `{"aps-environment": "production"}` |
| `appGroup` | An app group every bundle, extensions included, must be signed with (widgets) |
| `pruneScreenshots` | `true` lets `asc.mjs screenshots` delete App Store screenshots and sets the store data no longer lists |
| `scrubPublicEnv` | `false` keeps inherited `EXPO_PUBLIC_*` values and `.env` files, which are dropped by default |

`asc.mjs` doesn't need the Xcode-only `teamId`, `scheme` or `buildNumberEnv`, so store access can be checked while
signing authority is unverified; `ios-release.mjs` needs them all. A successful API read never establishes the
signing team: leave it unverified until account evidence supports it.

`android`:

| Field | Meaning |
|---|---|
| `package` | The application id; Play never lets it change ([accounts](accounts.md#pricing-before-offering-the-app)) |
| `vault` | The 1Password item with attachments `upload.jks`, `play-service-account.json` (and `google-services.json` for push) and the field `keystore password` |
| `keyAlias` | The upload key's alias (`upload`) |
| `versionCodeEnv` | The variable the app config reads for `android.versionCode` during prebuild |
| `artifactName` | File name stem for the `.aab` and APK |
| `minTargetSdk` | The lowest target SDK Play accepts |
| `googleServices` | `true` passes the vault's Firebase file to prebuild as `GOOGLE_SERVICES_JSON` (push) |
| `requiredResources` | Resources the bundle must contain, such as `string/google_app_id` for push |
| `blockedPermissions` | Permissions the merged manifest must not request |
| `holdForReview` | `true` makes every Play commit `--hold`: the owner sends changes for review from Publishing overview |

Environment overrides, for a run without the vault: `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_PRIVATE_KEY_PATH`;
`ANDROID_UPLOAD_KEYSTORE`, `ANDROID_UPLOAD_KEYSTORE_PASSWORD` (or the pre-v2 `<APP>_ANDROID_KEYSTORE[_PASSWORD]`);
`GOOGLE_PLAY_SERVICE_ACCOUNT_JSON`; `GOOGLE_SERVICES_JSON`; `ASC_REVIEW_PHONE`.

## Store data

Keep store copy in one place: other docs and pages link to the store data rather than copying it. The scripts check
each section's shape and limits before any write and say what to fix.

| Field | Used by | Meaning |
|---|---|---|
| `version` | `asc.mjs` | The marketing version being prepared (`1.0.0`); `listing` creates or renames the iOS version to it |
| `assetLibrary` | `asc.mjs assets` | `[{ file, category, placementType, placementGroup }]`: the product page header (`PRODUCT_PAGE_HEADER_ASSET`, `DEFAULT_PROFILE`), the search-results creative (`APP_STORE_SEARCH_RESULTS_ASSET`, `DEFAULT_PROFILE`), app previews (`APP_PREVIEW` on its screenshots' profile, such as `IPHONE_DYNAMIC_ISLAND_MEDIUM_PROFILE` or `IPAD_13_PROFILE`, optional `previewFrame` `HH:MM:SS:FF`) and screenshots for profiles with no display type, such as iPhone Duo (`APP_SCREENSHOT`, `IPHONE_DUO_PROFILE`). Categories are `CREATIVE_ASSETS` and `APP_SCREENSHOTS_AND_PREVIEWS`; `cropChecked` records a looked-at creative ([media](media.md)). Keep large videos out of Git (an absolute path to the app's project home works) and record their SHA-256 beside the entry |
| `promotion` | `asc.mjs status`, `submit` | `waived`: an "Every release" item (`preview`, `header`, `search`, `nomination`) and why it is not being done: the owner's decision or a demonstrated capture dependency ([promotion](promotion.md)) |
| `nominations` | `asc.mjs nominate` | Featuring nominations: `{ name, type (APP_LAUNCH, APP_ENHANCEMENTS or NEW_CONTENT), description, publishStartDate }` plus optional `publishEndDate`, `deviceFamilies`, `locales`, `notes`, `supplementalMaterialsUris`, `hasInAppEvents`, `launchInSelectMarketsFirst`, `preOrderEnabled`. Matched by name |
| `appPrivacy` | `standards.mjs audit`, `privacy-label.mjs`, `asc.mjs submit` | The App Privacy answers App Store Connect must show: `collected`, a list of `{ type, purposes, linked, tracking, why }` in App Store Connect's names, `[]` for Data Not Collected; `published` records the label read from the App Store page and when ([privacy](privacy.md#the-privacy-label-gate)) |
| `events` | `asc.mjs events`, `submit` | In-App Events ([promotion](promotion.md#in-app-events)): `{ referenceName, badge, why, start, end, publish, deepLink, text: { name, shortDescription, longDescription }, media: { card, details } }` plus optional `shipsWith` (the first app version carrying the event's content), `localizations` (keyed by locale, same `text` shape), `territories` (three-letter codes; every storefront when left out), `purpose`, `priority` and `purchaseRequirement`. Times are ISO 8601 with an offset. `why` says what really happens in the app. Matched by `referenceName` |
| `listing` | `asc.mjs listing` | `locale`, `name`, `subtitle`, `promotionalText`, `description`, `keywords`, `whatsNew` (required on every update), `supportUrl`, `marketingUrl`, `privacyPolicyUrl`, `copyright`, `primaryCategory`, optional `primarySubcategories` (games only) and `secondaryCategory`, `contentRightsDeclaration`. Optional `localizations`, keyed by App Store Connect locale (`es-MX`, `fr-FR`, `zh-Hans`; the accepted codes are `APP_STORE_LOCALES` in `scripts/lib/listing-localizations.mjs`), each `{ name, subtitle, keywords, description, promotionalText, whatsNew }`, with URLs from the primary listing; `listing` never deletes a language. Their screenshots are `localizedScreenshots` ([iOS](ios.md), "Listing localizations") |
| `ageRating` | `asc.mjs age-rating` | Answers keyed by Apple's current attribute names; unknown keys are reported, unanswered ones listed |
| `review` | `asc.mjs review-details` | `notes`, `demoAccountRequired`, optional `firstName`, `lastName`, `email`. Leave the contact out to reuse the version's or the team's ([iOS](ios.md), "Review contact and API semantics") |
| `pricing` | `asc.mjs pricing` | `baseTerritory` (`USA`) and `basePrice` (`0` for free, `1.00`…); Apple equalizes other storefronts. `excludeTerritories` lists storefronts the app is not sold in (`["CHN"]` for an app that names an AI service, see [iOS](ios.md) gotchas) |
| `screenshots` | `asc.mjs screenshots` | Groups `[{ "displayType": "APP_IPHONE_67", "files": [...] }]`, or `{ "manifest": "store/assets/manifest.json", "base": "store" }` to read an asset manifest's `ios` entries |
| `localizedScreenshots` | `asc.mjs screenshots`, `status`, `review-sweep.mjs sweep` | Optional, keyed by a locale in `listing.localizations`, each in either `screenshots` shape, for display types the primary lists at its pixel sizes. A language left out falls back to the primary screenshots ([iOS](ios.md), "Screenshots per language") |
| `gameCenter` | `asc.mjs game-center` | `leaderboards`: `vendorIdentifier`, `referenceName`, `defaultFormatter`, `submissionType`, `scoreSortType`, `localization` |
| `subscription` | `asc.mjs submit` | Optional first-subscription review identity: `appStoreId` (product resource ID), `groupId`, `productId`, `subscriptionVersionId`, `subscriptionGroupVersionId`. Product pricing, creation and readiness are separate setup ([iOS subscriptions](ios.md#first-subscription-review)) |
| `inAppPurchases` | `asc.mjs submit`, `iap-review-screenshots` | Optional `[{ appStoreId, productId, reviewVersionId, reviewScreenshot }]` for consumable and nonconsumable IAP review; only rows with a `reviewVersionId` are submitted. `reviewScreenshot` names a repository-relative native image for the product's review screenshot ([IAP review](ios.md#in-app-purchase-review)) |
| `google` | `play.mjs` | `locale`, `title`, `shortDescription`, `fullDescription`, optional `video`, `contactEmail`, `contactWebsite`, and `images`: `icon`, `featureGraphic`, `phoneScreenshots` (a list, or `{ manifest, base, prefix }`), optional tablet screenshots |

## Onboarding a new app

1. Add the skills submodule (`skill-orchestrator`), or update it, so `skills/skills/app-release/` exists (mount it at
   `vendor/skills/` if the repository already has a `skills/` folder of its own).
2. Write `app-release.config.json` and the store data file; make the app config read `buildNumberEnv`,
   `versionCodeEnv` and `buildShaEnv`.
3. `node skills/skills/app-release/scripts/ledger.mjs init --objective "…"`, then record `scope` with the platforms,
   monetization, territories and release behavior the owner chose.
4. Build in the [app standards](standards.md) from the start: copy the references for the app's platform, set
   `feedback.email`, link the privacy and support pages in the app, and run
   `node skills/skills/app-release/scripts/standards.mjs audit` until it passes.
5. Write a thin repository skill (see [the template](../assets/repo-skill.template.md)) that points here and adds only
   this app's facts and gates.
6. Read [accounts](accounts.md) for what the shared developer accounts already have, and [app types](app-types.md).
7. For a first iOS release, create or reuse the App Store Connect record with the authorized browser or Xcode
   workflow in [iOS onboarding](ios.md). Verify team, bundle ID, name, SKU, primary locale and platform; save its
   verified Apple ID as `ios.ascAppId`, then run `asc.mjs status`. Leave the ID empty while unverified; never copy
   another app's ID or treat the public API's missing create operation as a reason for the owner to create it.
