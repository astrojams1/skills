# App standards

Things every app the owner ships has, done the same way. New apps get them at onboarding; an existing app that lacks
one fixes it in its next release run's build. [assets/standards.json](../assets/standards.json) is the catalog
`standards.mjs audit` checks, and each entry's `fix` and `verify` say what to do. This page holds the rules the audit
cannot see.

## The audit in a run

Run `node $S/standards.mjs audit` from the app repository at the start of every run (`--json` for a script, `--all`
for every repository under `/Volumes/ssd/code`, read-only). Record each missing standard as the `issue.standard.<id>`
gate it prints, fix it in this run's build, and close the gate with the audit's pass **and** the check under the
standard ([ledger](ledger.md)). `archive`, `bundle`, `release` and `submit --confirm` refuse an app missing one; a
`--allow-dirty` test build only warns, so a fix can be tried on a device.

A build already uploaded lacks anything added since, so a store-data-only resubmission that fails the audit still
needs a new build: plan it, and never opt out to save the build. A pass means the app's tracked source shows the
standard, not that it works; the check under each standard proves that. The audit cannot see the two-tap limit, the
footer of a hand-written version, or the published support page.

## Opting out

An app that truly cannot have a standard records why in `app-release.config.json`, and only there:

```json
"standards": { "optOut": { "feedback": "Why this app cannot have it, in a sentence." } }
```

The owner's decision or a real technical reason counts; not having got to it does not. Say so in the run log when one
is added.

## Send Feedback

Feedback is a pre-filled email, with no backend and no SDK, so App Privacy and Data safety answers don't change.

- **The control** is labelled exactly **Send Feedback**, at most two taps from the main screen (settings or about is
  fine), behind the parental gate in a Kids Category app. The email holds the user's own text and a footer of app
  name, version, build, OS version, device model and locale: never user identifiers, account data or logs.
- **Copy the reference** rather than rewriting it: [FeedbackButton.swift](../assets/feedback/FeedbackButton.swift) for
  SwiftUI, or [feedback.ts](../assets/feedback/feedback.ts) for Expo, React Native and Capacitor (its header has the
  calls for each). Both build the subject, footer and fallbacks. Set the address in the copy to `feedback.email`.
- **The address** is astrojams1@gmail.com, the owner's published support contact for both teams' apps (Importron too,
  the owner's choice on 2026-11-18), unless he names another for an app. The support page shows the same address.
- **Check it.** Tap the control on a simulator or device. A simulator has no mail account, so it shows the fallback:
  the address and a Copy button. On a device with mail, see the composer with the right recipient, subject and
  footer. Open the support page and see the address. Record which path was seen; the fallback doesn't prove the
  composer.

**What can be said truthfully** (only what the shipped code does):

- Review notes: "Send Feedback opens the user's own mail app with a pre-filled draft to `<address>`. The app sends
  nothing itself; the user sees and can edit the whole message, including a footer with app name, version, build, OS
  version, device model and locale, and sends it from their own account only if they choose."
- App Privacy and Data safety: unchanged, since the app transmits nothing and the user sends the message at their
  choice ([App privacy details](https://developer.apple.com/app-store/app-privacy-details/)). A feedback form posting
  to a server is a different answer ([privacy](privacy.md)).
- Privacy policy: someone who emails the owner gives him their address and what they wrote, footer included, which he
  uses to answer them. Correct a policy saying he receives no data at all in the same run.
- Kids Category notes: name the parental gate in front of the control, and state that the app collects no data.

## Privacy and support links

The privacy and support pages live on the web and are linked from both listings **and from inside the app**
([app types](app-types.md)), on the settings or about screen, behind the parental gate in a Kids Category app. Where
the app builds a URL in a way the audit cannot see, put `app-standard: privacy-link` or `app-standard: support-link`
beside it. The privacy policy is its own page, and the support page shows a contact address.

**Check it.** Open each link from inside the app and see the live page.

## Embedded web pages

Applies to an app whose web view loads web pages (a `WKWebView` `load(URLRequest(…))`, `react-native-webview`
`source={{ uri: … }}`, Flutter `loadRequest`, an in-app browser), not one showing only its own bundled HTML. App Review
treats anything a web view shows as the app's own content: Plenty 1.0 was rejected under Guideline 2.1(b) because its
sign-in page listed plans and prices (2026-11-12).

| Rule | Detail |
|---|---|
| One job | A web view is there to sign in, or to show one page; it is not a browser |
| Links | A tapped link may only lead to another page of that job. Refuse the rest; do not open them in Safari either |
| Purchase pages | Refuse pricing, plans, upgrade, subscription, billing and checkout pages, even on allowed hosts |
| Other pages | Where the job must load a page it does not need to show (the web app a sign-in lands on), cover it with the app's own screen, since a web app changes page without a navigation the policy sees |
| Allowed pages | Hide any part that shows a price, a plan or an upgrade offer, and any footer of product links, again whenever the page redraws |
| Tests | Unit tests replay the page the reviewer would reach: the real links, and the real page's layout in a web view |
| Review notes | Say the app sells nothing and what the web view can show |

**Check it.** On a simulator, open each web view, scroll every allowed page to the bottom and tap each link that is not
part of the job: no price, plan or upgrade offer appears and nothing else opens. Recheck at every release: these pages
belong to someone else and change without notice.

## Ask for a rating

Every app asks, on a shared rule (James, 2026-11-18).

| Rule | Detail |
|---|---|
| The prompt | Only the store's own: StoreKit's `requestReview` on iOS, Play In-App Review on Android. No screen of the app's own in front of it ("Enjoying the app?"), which Apple disallows (Guideline 5.6.1) |
| No reward | Nothing is given or unlocked for rating, and nothing asks for a good one |
| "Rate this app" row | On iOS, beside Send Feedback in settings. It opens the App Store's write-review page ([Apple](https://developer.apple.com/documentation/storekit/requesting-app-store-reviews)). It never calls the prompt, which the store may not show |
| When | Right after a good moment the app names: a finished round, a saved entry, a completed set. Never at launch, in the middle of a task, or after an error or a loss |
| Kids apps | The prompt and the row, only behind the parental gate: the good moment is a parent's (a saved setting, a finished setup), never a child's |
| Data | Counts stay in the app's own storage, so App Privacy and Data safety answers don't change |

Copy the reference, which carries the shared rule (the first good moment, once per version, 90 days apart, under the
store's own limit) and the row's link: [RatingPrompt.swift](../assets/rating/RatingPrompt.swift) for native apps, or
[rating.ts](../assets/rating/rating.ts) for Expo, React Native and Capacitor. The app supplies only where its good
moment is, and its App Store ID.

**The good moment, by kind of app** ([app types](app-types.md)): a game, a round the player finished and did well in,
on the results screen; a tracker or utility, the entry that completes a day or a streak; a learning app, a finished
session; a reader, an article read to the end. Pick what a person would call a small win, one that most
people reach in their first few visits.

**Check it.** A debug build always shows the prompt when called; TestFlight never does
([Apple](https://developer.apple.com/documentation/storekit/requesting-app-store-reviews), read again before relying
on it). On a simulator with the app's data cleared, reach the good moment once and see the prompt; reach it again and
see nothing. Tap "Rate this app" and see the write-review link open. Record what was seen. A unit test covers
the app's own call site where the app has tests.

**What can be said truthfully.** Review notes need nothing. If asked: "The app asks for a rating through the system
prompt only, after <the moment>, on the system's limits. It offers nothing in return."

## More apps

Every app shows a row of the owner's other apps (James, 2026-11-19).

| Rule | Detail |
|---|---|
| Where | The settings or about screen, near Send Feedback. In a game, the settings or menu screen, never over play |
| What | Each listed app's icon, name and one line, the whole row a link. Plain copy; translated only if the app already localizes its UI |
| Which apps | Generated from astrojams1/app-sites (`scripts/lib/more-apps.mjs`): live App Store apps of both teams, never the app itself or one the owner took out of marketing. An app the catalogue does not list does not appear |
| Bundled | The list and 96-pixel icons are compiled into the app, so the row works offline. Nothing is fetched, sent or counted |
| Platforms | iOS, iPadOS and the Mac where the app ships there. Not Android or the web while Google Play is on hold |
| Kids apps | Behind the parental gate, with the other links out of the app |

Copy the reference unchanged: [MoreApps.swift](../assets/more-apps/MoreApps.swift) for SwiftUI (`MoreAppsSection()`
inside a List or Form, or `MoreAppsLink()` for one row that opens the list), or
[moreApps.ts](../assets/more-apps/moreApps.ts) for Expo, React Native and Capacitor (draw the rows from
`moreAppsFor(platform, bundleId)`). Then write the list from the app repository, again whenever the audit says it is
out of date: `node $S/more-apps.mjs write --swift <folder>/MoreAppsCatalog.swift` (or `--ts
<folder>/moreAppsCatalog.ts`; `list` shows it).

**Check it.** On a simulator, open the screen and see every listed app with its icon, name and line, and not this
app; tap one and see its App Store page (Safari on a simulator with no App Store). Record what was seen.

**What it is worth.** App Analytics counts the downloads the row brings as source "App referrer" with this app's
bundle id, which `marketing.mjs pull` reads as `App referrer: <bundle id>`. Nothing in the app counts taps.

**What can be said truthfully.** App Privacy and Data safety don't change: the row sends nothing. Review notes need
nothing; if asked: "The More apps row lists the developer's other apps and opens their App Store pages."

## Weekly active installations

Every new and existing app ships this alongside first opens (James, 2026-12-20). Register the app's live or
prelaunch catalog id in app-sites. Swift uses the same `FirstLaunch.report` call, which registers the foreground
observer even after the first-open flag is set. Expo apps also call the following once from native startup,
before the first-open check. Use `AppState`, `Settings` and `Platform` from React Native and `Application`
from expo-application. Replace the example id.

```ts
startWeeklyActivity('example', {
  state: AppState, settings: Settings, application: Application, platform: Platform.OS, dev: __DEV__,
  post: (url, body) => fetch(url, {
    method: 'POST', credentials: 'omit', headers: { 'Content-Type': 'application/json' }, body
  }).then(r => r.status)
})
```

On a cold start or return to active, keep one Pacific date locally and POST only
`{kind:"activity", app, day:"YYYY-MM-DD", gap:1..7}` to the launch endpoint. A first visit or a gap of
at least seven days sends 7. A visit adds coverage only to the seven-day windows the prior one missed.
The authenticated `marketing.mjs launches --json` report returns only rolling totals and the first report date
per app. No identifier, precise timestamp, profile, advertising data or user content belongs in this count.

Verify on a fake transport that background starts, same-day repeats, debug and simulator runs send nothing,
and that reactivation the next day sends a gap of one. Check the first-open privacy answers below for both
counts. Explain the local date, capped interval, anonymous analytics and server totals on the privacy page.
Skip known test builds. Expo's APP_STORE category can include TestFlight. Reinstalls and multiple devices can
raise counts. Offline use and lost responses can reduce them because an ambiguous send is never replayed.
An app without reports has unknown coverage. The first six days are partial.

## First-launch count

Every app reports one anonymous first open, so downloads show within minutes (James, 2026-11-19).

| Rule | Detail |
|---|---|
| The event | One POST to `https://astrojams-apps.vercel.app/api/launch` on the first open after install: `{ app, version, platform, channel }` (catalogue id, version, `ios`/`ipados`/`macos`/`visionos`, and `store`, `testflight`, `debug` or `unknown`). No identifier of any kind |
| Once | A local flag set only after the server answers; a failed send retries on a later launch. A reinstall counts again |
| Never in the way | After launch at background priority; failures are silent; nothing waits on it |
| Test and debug | UI tests and debug builds send nothing unless launched with `-firstLaunchSend`; any simulator run reports `debug` |
| The server | `/api/launch` in astrojams1/app-sites keeps only a daily count per Pacific day, app, version, platform and channel: no IP address, user agent, country or time of day |
| The read | `marketing.mjs launches` prints first opens per app per day beside Apple's first-time downloads |
| Platforms | iOS, iPadOS and Mac, not Android. A Capacitor app calls FirstLaunch.swift from its AppDelegate; Expo apps use firstLaunch.ts and report `unknown` outside debug |

Copy the reference unchanged: [FirstLaunch.swift](../assets/first-launch/FirstLaunch.swift)
(`.task { FirstLaunch.report(app: "<id>") }` on the root view, or in `didFinishLaunching`) or
[firstLaunch.ts](../assets/first-launch/firstLaunch.ts) (`reportFirstLaunch('<id>', platform)` in a startup effect).

**The privacy answers.** A daily count kept on a server is collected data under Apple's definition, and a launch
event is not optional disclosure ([App privacy details](https://developer.apple.com/app-store/app-privacy-details/),
read 2026-11-19). So every app with the standard declares:

- **App Store Connect, App Privacy:** Usage Data > **Product Interaction**, used for **Analytics**, **not linked**
  (no identifier is collected), **not used for tracking**; "Data Not Collected" changes to this one type. Publish it
  before the first build with the standard is submitted ([Change the published label](privacy.md#change-the-published-label));
  the store data's `appPrivacy.collected` lists it ([the privacy-label gate](privacy.md#the-privacy-label-gate)).
- **Privacy manifest:** the matching `NSPrivacyCollectedDataTypes` entry (`NSPrivacyCollectedDataTypeProductInteraction`,
  not linked, not tracking, `NSPrivacyCollectedDataTypePurposeAnalytics`); an Expo app puts it under
  `ios.privacyManifests` ([Apple](https://developer.apple.com/documentation/bundleresources/describing-data-use-in-privacy-manifests)).
- **No country.** A country derived from the IP address would add Coarse Location, so the server stores none; the
  hosting provider's request logs are not read for this.
- **Privacy policy:** the app sends one anonymous message the first time it is opened (the app, its version, the kind
  of device and where it was installed from); it holds no identifier, is kept only as a daily count, and nothing else
  leaves the device for it. Correct any line saying the app sends or collects nothing.
- **Data safety (Google):** not needed while Android does not send it.

**Check it.** Build for a simulator and launch with `-firstLaunchSend`: one POST reaches the endpoint (204) and
`marketing.mjs launches` shows it under `debug` for today; launch again and see no second request. A unit test covers
the event body and the once-only flag where the app has tests.

## Adding a standard

Add an entry to `assets/standards.json` (`id`, `title`, `doc`, `fix`, `verify`, `checks`, optional `appliesWhen`) and
a section here; the audit, the ledger gate and every refusal follow with no script change. The check types are the
`CHECKS` in `scripts/lib/standards.mjs`. Then run `audit --all` before merging, because a new standard stops each
app's next build until it is met: ship it with a `fix` an agent can follow without asking.
