# Store accounts: Apple Business and Google Play Console

Account type, territory, roles, store policies, APIs and navigation change: recheck the linked requirements and the
real account UI on each run, and record the check date and evidence in the app's release ledger. Apps may belong to
different Apple teams or Play developer accounts. Verify the entity configured for this app and reuse account setup
only within it, reading its current status instead of repeating completed setup.

## 1. Separate account setup from each app's release

| Scope | Apple | Google |
| --- | --- | --- |
| Account | Active membership, correct legal entity, agreements, tax/bank status, trader information, API access | Developer identity/contact verification, applicable physical-device verification, payments profile, API/service-account access |
| App | Bundle/app record, pricing/territories, listing/media, privacy, age rating, review information | Package/app record, pricing/territories, listing/media, Data safety, content declarations, test tracks |
| Release | Signed build, processing, selected version build, review submission, approval, release | Signed AAB, accepted upload, track release, applicable testing/production access, review, rollout |

- **Reuse what exists.** Never ask the owner to enroll, pay again, recreate credentials or repeat identity checks
  because a new app has a new ledger. Store identifiers go in the release configuration; credentials and private
  identity details never do.
- **Try every route first** ([rules](../SKILL.md#rules)): a broken connector doesn't prove
  the account is inaccessible. Keep listing and build work moving while an account task waits, and invent no approval
  gate for routine fields. If the active tool needs confirmation, name that exact restriction and prepare the action.
- **Monetization.** Record the app's own model (free, paid, IAP, subscription), base currency and price, territories
  and release timing. **Never inherit Newsworthy's $1 price or product restrictions.** Read back the stored price and
  country availability after saving; localized prices may differ.

**Several developer teams.** The personal James Thompson team is `CWQ9AWJF8T` and Ouro LLC is `AYCDG243RJ`. Each has
its own App Store Connect key in the vault: `App Store Connect` (personal) and `App Store Connect — Ouro`, whose em
dash means `ios.vault` must use the vault and item IDs. Take the intended team from the owner's words before
registering anything: a bundle identifier is unique across all teams, so one registered on the wrong team is stranded
there. List every team's apps first; a similarly named app on another team must never receive this app's builds.

**Creating the record from a Claude Code session.** Claude's desktop control treats browsers and installed Chrome web
apps (the App Store Connect PWA) as view-only; it can act only in the Chrome profile Claude in Chrome is connected to.
Signing in there with 1Password autofill first needs the owner to connect 1Password to Claude once (the tool reports
`not_connected`). When the owner is away from the Mac, give him the exact New App fields (team, platform, name,
language, registered bundle ID, SKU, access) to enter on any device, and watch `GET /v1/apps?filter[bundleId]=…`
with the team's key so the release continues the moment the record exists.

If a signed-in PWA's organization menu stays inert, try its **Open in browser/Open in Chrome** action, which can keep
the session. Verify the profile, account and legal entity before changing app state. Never extract cookies, bypass
security checks or infer signing authority from browser access.

### Preserve session continuity

- **Resume the known surface.** Start with the exact app, profile and tab the owner names, existing in-app browser
  included, through its supported binding. Read the last working UI route from the app's ledger or run log before
  opening another login URL. A new tab may use another profile or auth context: its login failure doesn't invalidate
  an existing session. Keep a route that worked on resume.
- **Don't disturb a shared session.** When the owner or another agent is using it, keep its navigation and selected
  team (tabs in one PWA or profile may share team selection). Do independent work in another authorized browser
  session, verifying entity and app access there; normal saved-passkey selection through the permitted UI can sign it
  in without the owner when no human challenge appears. Never copy cookies or assume the other browser has the account.
- **Keep a sanitized route record** in the app's evidence, referenced from its ledger: app or bundle id, a safe
  profile alias, tab or origin, last successful route and when. Reconfirm stale identifiers after reconnecting, and
  record each dimension separately (`unknown` when it cannot be inspected):

| Dimension | Record the observation |
| --- | --- |
| UI control | Exact app/tab binding, last successful interaction, tool error and supported recovery attempted |
| Apple authentication | Signed-in page, login/challenge shown, or unknown; keep an owner report distinct from readback |
| Team and role | Intended entity and observed selected team/access; API authority does not prove browser authority |
| Password manager | Locked, unlocked or uninspected, only when relevant; vault state does not establish Apple sign-out |

- **After the owner says he signed in,** rebind and inspect **that same surface** before another login or ask.
  Continue authorized navigation and account or passkey selection. A chooser is not completed authentication; a real
  password, biometric, MFA or device-approval challenge may need the owner under the tool's rules, so record that
  exact challenge instead of restarting sign-in.
- **A tool error is about the tool.** An inventory error or connector lock diagnostic doesn't prove the Mac is locked
  or Apple is signed out, and a missing browser binding says nothing about the session's authentication. When the
  owner says the Mac is unlocked, record it and don't ask again from the same diagnostic. Record Apple authentication
  as uninspected until that surface can be read. If control fails again with the same error and unchanged state, reuse
  the recorded failure and diagnose the binding; never repeat denied calls, automatic unlock attempts or the same
  sign-in request. Ask again only when new evidence shows a changed, specific human dependency. Keep a failed new-tab
  login, a PWA challenge and a locked vault apart.
- **Never** extract browser or session cookies, credentials or authentication codes, bypass OS security, or change
  accounts or profiles to evade a challenge. Keep private account details and sensitive URL parameters out of the
  record.

### Diagnose the control route before handing it back

- **A UI call that hits its own deadline** can hide the provider's diagnostic. Make one bounded retry with the tool's
  documented timeout control, long enough to separate its wrapper timeout from the underlying result (a 60-second call
  has exposed a native initialization timeout a 30-second one masked). A longer deadline diagnoses; it doesn't repair.
  Don't repeat longer waits or create app records again as recovery.
- **Read the returned provider.** A result named **Codex MCP Apps** (`mcpapps`, no tabs) is not an App Store Connect
  browser or Apple's authentication state. A missing native-app list with an initialization error means the inventory
  failed, not that the PWA is absent. Keep a generic fallback provider, a missing tab and a real Apple challenge as
  separate observations.
- **Stay inside the tool's rules.** A request to fix the failure doesn't waive the tool's authorization for another UI
  technology: never substitute shell-based UI automation without it. If the tool forbids controlling the host app,
  don't bind it to reach an embedded browser; use another authorized route, or record the limit and continue.
- **Control is restored** only after reading the intended surface and completing a relevant interaction (for app
  creation, plus the API identity readback in [iOS onboarding](ios.md)). Record the deadline, elapsed time,
  provider and error, and recovery, without session secrets.
- **CLI device login.** If a prefilled verification URL leaves its button disabled, enter the CLI's code on the
  provider's normal code-entry page, inspect the request, and keep the same account and scope. An emailed security
  code withheld by a connector is a real boundary: ask for that exact step. Never record authentication codes.
- **App-record creation** is routine setup through an authorized signed-in browser or Xcode session
  ([iOS onboarding](ios.md)), not an Account Holder certification. A missing public API or a failing browser tool is
  not an owner-only gate. Before asking for a sign-in, unlock or role change, exhaust the authorized alternatives and
  finish independent work ([authority](../SKILL.md#authority)).

## 2. Apple account and Business setup

Open [App Store Connect → Business](https://appstoreconnect.apple.com/business) and inspect the selected legal entity,
Agreements, Bank Accounts, Tax Forms and Compliance. Missing edit controls may mean the wrong team or role, the
agreement state, an already-submitted form, or a separate add-form dialog.

### Legal address correction

The Apple Account contact address, membership address, tax information and App Store Connect legal entity are
separate records; editing one doesn't change the others. An obsolete legal-entity address goes through the Account
Holder's **Membership details** update request, which Apple verifies
([membership updates](https://developer.apple.com/help/account/membership/updating-your-account-information/)). A
support request is sent only under the owner's existing authorization to contact support; a draft is not sent.
Record submitted, pending and approved separately and read Business back after approval. Never reuse an address the
owner corrected, or copy private addresses or support transcripts into the shared skill repository.

### Paid agreement

**Paid Apps Agreement → View and Agree to Terms** (wording varies). The Account Holder signs it; paid apps and IAP need
it. Read the agreement's actual status: a membership renewal, saved price or uploaded build is no evidence of it
([agreements](https://developer.apple.com/help/app-store-connect/manage-agreements/sign-and-update-agreements/)).

### Tax forms: Add Tax Info versus Add Tax Form

1. In **Business → Agreements → Tax Forms**, find the existing required form and use **Add Tax Info** on its row.
2. **+ / Add Tax Form** only adds a missing form (an empty choice there can mean it already exists); don't reopen it
   as an editor. If the required form is absent, use **+ → Paid Apps** and add it.
3. After the owner says a W-9 or other form was submitted, refresh and read its status. Record his report apart from
   verified processing; never ask him to submit it again blindly.

The paid agreement comes before tax submission, and the right form depends on the entity's facts. Never guess tax IDs,
classifications, treaty claims or certifications. Submitted forms can become read-only; some corrections need Apple
support ([tax](https://developer.apple.com/help/app-store-connect/manage-tax-information/provide-tax-information/)).

### Banking

**Business → Agreements → Bank Accounts → Add Bank Account**; existing accounts have their own controls. Verify the
entity, currency and pending status. Bank processing needs the required tax forms, and an Admin or Finance user's
change may need the Account Holder's approval. Record only status and the next action, never banking values
([banking](https://developer.apple.com/help/app-store-connect/manage-banking-information/enter-banking-information/)).

### EU Digital Services Act declaration

**Business → Agreements → Compliance → Digital Services Act → Complete Compliance Requirements** (sometimes a banner).
Trader status follows the owner's actual circumstances; a personal account is not automatically non-trader. Explain
the displayed contact information before entering it: traders' verified contact details show on EU product pages.
Track account verification and each app's availability; never drop EU availability to dodge an unresolved declaration
without the owner's direction
([DSA](https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/)).

## 3. Google account gates

### Verification order

Read the account's Home tasks; paying for registration is not verification. For applicable new personal accounts the
**account owner** verifies in the Play Console mobile app on a non-rooted physical Android device running Android 10
or later (from the web Home task's details or QR code, signed in as the owner). An emulator or another connection
cannot replace it ([device verification](https://support.google.com/googleplay/android-developer/answer/14316361)).
Contact-phone verification follows identity plus device (individual) or website (organization) verification, so a
disabled phone button can be a dependency, not a broken control. Follow the task link with the right owner contact,
verify by SMS or voice with Google, and read back the cleared task
([identity and contact](https://support.google.com/googleplay/android-developer/answer/10841920?hl=en)).

### Pricing before offering the app

If the owner wants a paid download, configure it as **Paid** and verify the price before it is offered free on any
track: once offered free, that package can never become paid, and a new package would be needed. Never switch to free
to simplify testing. Check payments-profile readiness and country prices
([pricing](https://support.google.com/googleplay/android-developer/answer/6334373?hl=en-IN)).

### New personal-account testing

A personal developer account created after **2023-11-13** needs a closed test with **at least 12 testers opted in
continuously for the preceding 14 days**, then a production-access application. Internal testing doesn't count, and
approval is not automatic at day 14. Record the closed-test track, opt-in link, start date, participation evidence,
feedback, fixes and truthful readiness answers; check real qualifying participation, not elapsed days
([testing requirements](https://support.google.com/googleplay/android-developer/answer/14151465)). Prepare recruiting
instructions and feedback collection, but contact testers only when instructed. Once access is granted, complete the
production release and review, then verify rollout and the public listing in the intended countries and devices.

## 4. End-of-run evidence and handoff

Report each platform's furthest **verified** stage. Keep each blocker actionable: navigation, observed error or
status, alternatives tried, dependency, responsible actor and evidence date. Separate owner facts and physical steps
from platform processing and agent work. A claim stays at what was read back: "W-9 submitted, user-reported" until Tax
Forms shows it; a support draft is not a corrected address; saved privacy categories are not published; a valid build
is not a submitted review. Correct earlier claims when new evidence contradicts them, and keep private form values out
of the shared ledger.
