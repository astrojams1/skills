# What differs by kind of app

The release process is the same for every app. What the stores ask about depends on what the app is. Set `type` in
`app-release.config.json`, add the matching gates to the ledger at `scope`, and keep the answers in the store data.
Never copy another app's answers: derive each from the shipped app.

## Every app

- `scope`: platforms, monetization (free, paid download, IAP, subscription), base price and currency, territories.
- The shared [standards](standards.md) (Send Feedback, privacy and support pages linked from both listings and inside
  the app) pass `standards.mjs audit`.
- Privacy answers come from evidence ([privacy](privacy.md)): hosting logs keep IP addresses even without analytics,
  so "Data Not Collected" is rarely right for an online app.
- Content rights, encryption export compliance, age rating, target audience, ads declaration.

## Clinical Health Records

For an app with the `health-records` entitlement, check the submitted source, privacy disclosures and saved Review
Notes against these questions. They come from two Guideline 2.1 requests for Importron (2026-10-26 and 2026-12-12).

1. **What moves where and when?** Name the record types, reads, writes, triggers and upload destinations.
   Explain any user-confirmed handoff and how the app verifies a save.
2. **Which features need access?** Give the controls for consent, refusal and revocation. Say what works without it.
3. **What else uses the information?** Trace derived data, counters and prompts. Check the fields and retry behavior
   of any separate analytics request before describing it.
4. **Who can access each copy?** Cover memory, files, local history, backups, Health, sync and servers as applicable.
   Say what closing the document, revoking permission and deleting the app each do.

Read back the saved notes and any named attachments for this version. A prior version's files may be missing.
If Apple asks again, answer the current message directly with authorization, even if the notes already cover it.

## Per-use consumable purchases

Some utilities charge per document, conversion or action. Before submitting one, and in answer to a 2.1 question about
it, put the business model in Review Notes beside the price: what one purchase gives, why usage-based pricing fits the
workflow, the free allowance, and the exact purchase trigger. Verify against the submitted build what stays free and
how duplicate-only inputs, partial overlaps, cancellation, failure and retries affect the allowance. With Apple
frameworks, say which app features are paid and which system access stays free. Don't invent server costs, imply Apple
charges for the operation, or claim a local test proves production StoreKit approval. Keep the owner's chosen model
unless a real requirement changes it. Check the current [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/),
including Monetizing Built-In Capabilities; this checklist does not show that Apple accepts a pricing model.

## Games (`type: game`, e.g. Space Worms)

| Topic | What to do |
|---|---|
| Categories | Apple `GAMES` with up to two subcategories (`GET /v1/appCategories/GAMES/subcategories`); Play category Game → genre |
| Game Center | Leaderboards in the store data's `gameCenter` and the `com.apple.developer.game-center` entitlement in `ios.requiredEntitlements` ([ios](ios.md), "Game Center") |
| Multiplayer and names | Visible nicknames or chat are user-generated content: age rating `userGeneratedContent: true`, moderation, and a reporting route in the app (Apple 1.2) |
| Privacy | A screen name is a User ID to Apple; gameplay input held by a server is Gameplay Content; connection metrics are Performance Data |
| Store media | Staged, capture-only scenes (a loopback-only launch link) give dynamic screenshots and previews without fake UI; never ship the staging path in release builds |
| Copy | Marketing copy only; rules and controls live in the app's README and are not restated where they can drift |

## News and content apps (`type: news`, e.g. Newsworthy)

| Topic | What to do |
|---|---|
| Categories | Apple `NEWS` (no subcategories); Play News & Magazines |
| Google News policy | Complete the News apps declaration in App content, and show the publisher, contact and ownership inside the app (Settings); Play rejects a news app without them |
| Content rights | Declare whether third-party content (articles, images, feeds) is shown; generated summaries and original artwork are not publisher content |
| Apple 4.2 | A thin feed or web wrapper invites a minimum-functionality rejection; ship on-device function (widgets, offline reading, notifications) and explain it in the review notes |
| AI-generated content | Describe what is generated and by whom in the review notes; keep store copy factual about accuracy limits |
| Notifications | Push needs `aps-environment: production` (iOS) and `google-services.json` with `string/google_app_id` (Android) checked in the build; notifications are not an emergency service |
| Widgets | An app group on every bundle (`ios.appGroup`); verify each widget size natively ([verification](verification.md)) |

## Kids apps (`ageRating.kidsAgeBand`, e.g. Giraffe Stretch)

A `kidsAgeBand` (`FIVE_AND_UNDER`, `SIX_TO_EIGHT` or `NINE_TO_ELEVEN`) in the store data's `ageRating` puts the
app in Apple's Kids Category, under Guidelines 1.3 and 5.1.4.

| Topic | What to do |
|---|---|
| Guideline 1.3 questions | Answer all four in `review.notes` from the shipped code before the first submission: third-party analytics (and what they collect), third-party advertising (with a link to the ad network's kids policies), data shared with third parties (with whom, why, where it is stored) and other user or device data collected (and every use). `submit` refuses until the saved notes do. App Review still sends an automated 2.1 request asking for a **reply in App Store Connect**: reply in the submission's Messages with the same answers, then `submit --confirm` the same build |
| Crowded category (Guideline 4.3) | Letter, number and flashcard apps for small children are among the most crowded, so App Review looks hard for duplicates. Keep one record per app with its final bundle ID, remove abandoned records before the first submission, and say in the notes what is original. A 4.3 or 4.2.6 rejection is answered by reply, not resubmission ([iOS](ios.md), "When App Review rejects") |
| Parental gate | Purchases, links out of the app (Send Feedback included) and settings sit behind a gate a young child cannot pass; describe it in the review notes |
| SDKs | Keep to Apple's frameworks: Guideline 1.3 allows third-party analytics or ads only in narrow cases (no identifiable data about children; ad networks with published kids practices) |
| Privacy | App Privacy, the privacy policy and the review notes say the same thing, and the code bears it out ([privacy](privacy.md)) |
| Google Play | A target audience including children puts the app under Play's Families policy: complete Target audience and content, and use only Families self-certified ad SDKs, if any |

## Paid downloads (e.g. Newsworthy at US$1)

- Apple: the Paid Apps Agreement, tax forms and banking must be active, or approved versions read `CANNOT_SELL`
  everywhere. Enabled territories, `AFTER_APPROVAL` and an accepted review prove none of these: read each provider
  state before calling the app live. `pricing.basePrice` sets the base-territory price; Apple equalizes the rest.
- Google: a payments profile, and the app set to Paid **before** it is offered free on any track.
- Store copy says "one-time purchase"; the price itself belongs in store settings, not screenshots.

## Free apps (e.g. Space Worms)

- `pricing.basePrice: "0"`; Apple's free schedule must hold no paid price. A free Play app can never become
  paid under the same package.
- No account, no ads, no tracking claims must match the privacy answers and the code.
