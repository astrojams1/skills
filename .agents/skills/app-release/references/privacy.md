# Privacy disclosures from evidence

Apple App Privacy and Google Data safety ask different questions about the same evidence. For each release that
changes data practices, build the project's evidence table first, then answer each store from it:

| Data/feature | Collection point | Recipient | Retention | Purpose | Identity linkage | Tracking/sharing basis | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Each observed data type | App, SDK, API, hosting logs, support flow | First/third party | Actual setting | Actual use | Proven behavior | Store-specific definition | Code + live configuration + provider docs |

Inspect SDKs, permissions, network calls, auth, crash and analytics services, backend logs, CDN and hosting defaults,
and support flows. No login or analytics SDK doesn't prove nothing is collected: hosting may keep IP addresses, user
agents, timings or errors. Tell an external mailto link apart from an in-app support form. Keep raw personal log
entries out of the repository.

## Apple

- **Classify by actual use.** A kept IP address is declared by what it is used for; diagnostics, identifiers and
  location are different options. Keep purpose, identity linkage and tracking apart.
- **Claim only what you can show.** De-identification needs evidence of the required treatment, and "no ads" alone
  settles nothing. On-device-only processing and transient request handling have specific
  [definitions](https://developer.apple.com/app-store/app-privacy-details/).
- **Publish, then read back.** Saving categories publishes nothing: check the product-page preview, then press
  **Publish**, which presents an accuracy attestation. Follow the existing authorization and the active tool's
  attestation rules, keeping a pending-confirmation state if needed, and read the published result back before
  reporting it done ([Apple](https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy)).
- **Reuse the session** ([session continuity](accounts.md#preserve-session-continuity)), recording control access,
  Apple authentication and publication as separate results.
- **After `APP_DATA_USAGES_REQUIRED`,** keep the exact error and the review draft, and don't resubmit while the
  privacy gate is unchanged: publish and read back the answers first, then retry the authorized submission. A new login or prepared JSON doesn't
  change the gate.

### The privacy-label gate

Apple has no API for App Privacy, so three records are kept in step: what every privacy manifest the app builds with
declares (`PrivacyInfo.xcprivacy`, an Expo config's `ios.privacyManifests`), what the store data's
`appPrivacy.collected` says App Privacy must show ([config](config.md#store-data)), and what the app's US App Store
page publishes. `standards.mjs audit`, `privacy-label.mjs check` and `asc.mjs submit --confirm` compare them, refuse
(`archive` and `submit` before any write) and say what to change.

```json
"appPrivacy": {
  "collected": [
    { "type": "Product Interaction", "purposes": ["Analytics"], "linked": false, "tracking": false,
      "why": "first-launch: one anonymous first-open count (standards.md)" }
  ]
}
```

- `[]` means Data Not Collected. A type the app's code does not collect (a provider's logs around a request) is
  listed with `notInManifest` saying why; everything else matches the manifest. `privacy-label.mjs init` writes
  `appPrivacy` from the manifest.
- A published label that says more than the app collects passes with a note: tidy it in the same visit.
- **Never submit around the gate:** not by editing `appPrivacy` to match an old label, not with `--offline`. Opting out
  of `privacy-label` turns the gate off, so only the owner's decision is a reason for it.
- **The page lags App Store Connect.** After publishing and reading the answers back in App Store Connect, `node
  $S/privacy-label.mjs confirm --evidence "<what the App Privacy page showed; screenshot path>"` records them; the
  gate accepts that record for 3 days while the public page catches up.
- **Read any app's label:** `node $S/privacy-label.mjs read <id> <id> ...` needs no repository.

### Change the published label

The daily release run changes App Privacy, and no other step does: for every live app whose published label lacks
what its release branch's `appPrivacy` declares, whatever its review state (the sweep's `privacy.changeNow`,
[daily run](daily-review-run.md) step 1a), and again before any submission when the gate fails. It publishes answers
matching `appPrivacy.collected` without asking (the owner approved declaring the first-launch count on every app,
2026-11-19), and never answers the evidence doesn't support. Account Holder, Admin or App Manager can do it
([Manage app privacy](https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy)):

1. **Open the session.** Use Claude in Chrome (load the `chrome-browser` skill first) in the profile with the App Store
   Connect sign-in, resuming the known tab and route ([session continuity](accounts.md#preserve-session-continuity)).
   If it is signed out, sign in with 1Password autofill (`autofill_credential` for appstoreconnect.apple.com) before
   calling anything owner-only. A two-factor prompt that only reaches the owner's device, or 1Password reporting
   `not_connected`, is the one real blocker: record it and defer the app.
2. **Pick the team and app.** Check the selected team (Ouro LLC `AYCDG243RJ` or James Thompson `CWQ9AWJF8T`), open
   **Apps**, the app (`ios.ascAppId`), then **App Privacy** in the sidebar.
3. **Add a data type.** Next to **Data Types**, click **Edit**. An app that said "Data Not Collected" is asked again
   whether it collects data: choose "Yes, we collect data from this app" and **Next**. Tick each missing type (Usage
   Data > Product Interaction for the first-launch count) and **Save** (or **Continue**).
4. **Answer its questions.** Click the new type under Data Types, tick the purposes in `appPrivacy.collected`
   (Analytics), answer linked and tracking as the store data says (No and No for the first-launch count), then
   **Save**. To change an existing type, click it and change the answers.
5. **Check, then publish.** **Product Page Preview** and its **See Details** must match `appPrivacy.collected`. Click
   **Publish** (top right) and confirm in "Publish Your App Privacy Responses?". Saving alone publishes nothing.
6. **Read it back.** Reload App Privacy and see the answers as published, then run `node $S/privacy-label.mjs check`.
   If the public page still shows the old label, run `privacy-label.mjs confirm --evidence "..."` and check again.
   Save a screenshot of the published page in the run's evidence folder.
7. **Record.** Write `apple.privacy` in the app's release ledger with the published answers, and update
   `appPrivacy.published` in the store data in the app's next pull request.

If a step cannot be finished, the app is deferred with the gate's exact message; the build is never submitted around
it. App Privacy needs no new version or build.

### Alternative when the Apple browser is unavailable

Fastlane's [`upload_app_privacy_details_to_app_store`](https://docs.fastlane.tools/uploading-app-privacy-details/)
needs owner or admin access and does not accept App Store Connect API keys. Prepare its JSON from the evidence table
first and check it means what the table says. A missing browser alone doesn't prove there is no usable CLI session.

- **Never let it fall back to a password.** Run it only when it is sure to reuse the authorized session without an
  owner-password sign-in; otherwise record the route as unavailable and leave sign-in and security challenges to the
  owner. Never extract browser cookies or use a stored owner password, and don't trust stopping at a password prompt
  to prevent the fallback. This CLI limit doesn't make ordinary authorized UI navigation or passkey choice owner-only.
- Confirm the App Store Connect team separately: Fastlane's `team_id` is not the config's signing `ios.teamId`.
- **Save the current state first.** The
  [action](https://github.com/fastlane/fastlane/blob/master/fastlane/lib/fastlane/actions/upload_app_privacy_details_to_app_store.rb)
  deletes the existing rows before creating replacements, with no rollback, and `skip_publish` still replaces them.
  After an uncertain result, read the current state before retrying, and verify app, team, rows and the published
  result: a cached published flag or a successful command proves nothing. Keep the attestation rules.

## Google

Map the evidence to **Data safety** on its own terms: its definitions of collection, sharing, ephemeral processing,
encryption and deletion differ from Apple's. Include SDK and service practices and any account-deletion flows. Keep the
public privacy policy consistent with the release and the submitted answers
([Data safety](https://support.google.com/googleplay/android-developer/answer/10787469)).
