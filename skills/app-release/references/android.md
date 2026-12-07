# Android: local Gradle build, Play Developer API and Play Console

Everything here runs from the app repository on the owner's Mac, with `S=skills/skills/app-release/scripts`; nothing
builds in EAS.

## Toolchain

Homebrew `openjdk@17`, `bundletool` and `android-commandlinetools`, with SDK platform 36, build-tools 36.0.0 and NDK
27.1.12297006 under `/Volumes/ssd/toolchains/android-sdk`, and Node 22.13 or newer. The script points Java, the SDK
and Gradle's caches at these SSD paths unless the caller sets them.

## Credentials

The vault item (`android.vault`, one per app, e.g. `op://API Tokens/Space Worms Android`; contents in
[config](config.md)) is read into a private temporary folder for one run, and no password reaches a process list. The
keystore is only the upload key: Play App Signing holds the key installs are signed with, and a lost upload key can be
reset in Play Console. The vault's service account is read-only, so the owner adds or replaces items.

**Play API setup, once per app:** in a Google Cloud project enable the **Google Play Android Developer API** and create
a service account with no project roles. In Play Console → Users and permissions → Invite new users, invite its email
with app permissions for this app only: **Release apps to testing tracks**, **View app information** and, for
`play.mjs` writes, **Manage store presence** (and **Edit and delete draft apps** while the app is a draft), with no
account permissions. The owner creates its JSON key, attaches it to the vault item as `play-service-account.json` and
deletes the download. To revoke access, delete the key in Google Cloud or remove the user in Play Console.

## Commands

```bash
node $S/android-release.mjs next-version-code          # Play's highest plus one, across tracks and bundles
node $S/android-release.mjs tracks                     # what every track serves, read-only
node $S/android-release.mjs release                    # bundle + universal APK, no upload
node $S/android-release.mjs release --track internal   # …and upload (ask the owner first)
node $S/android-release.mjs upload --version-code N --track alpha [--notes TEXT] [--hold]
node $S/android-release.mjs promote --version-code N --track alpha [--hold]
node $S/play.mjs status | listing | images             # store presence
```

`--help` lists every command. The scripts check the bundle before anything leaves the Mac, refuse a dirty or changed
one, and never commit a Play edit that does not read back.

- **Ask the owner before each upload, promotion and listing write**: each is outward-facing. Tracks are `internal`,
  `alpha` (closed testing) and `beta` (open testing); **production stays in Play Console**.
- **Use `--hold`** while an earlier submission stands rejected (Play requires it); the changes wait in Publishing
  overview until the owner sends them. An app whose owner always sends changes from the console sets
  `android.holdForReview: true`. A plain commit fails rather than cancel a review in progress.
- **Save Play Console edits with Save, not "Save as draft",** before any API write: a commit publishes Play's last
  saved listing, so a console draft is lost. Read the listing back after.

## The owner's phone

Never ask the owner to plug the phone in or turn on USB debugging. The phone gets each build from Play: upload to
internal testing, where the owner's tester list holds his account, and he installs or updates it from the Play Store
through the internal-testing opt-in link (Test and release → Internal testing → Testers → Copy link). Agents check
builds on an emulator with the universal APK (`adb install -r`) first, and record emulator and physical-device checks
separately.

## Console only

Creating the app, the first bundle (Play takes an app's first `.aab` only in Play Console: Test and release →
Internal testing → Create new release), App content (privacy policy, app access, ads, content rating, target
audience, Data safety, government apps, financial features, health, **News apps**), store settings (category,
contact), tester lists, pricing for a paid app, the closed test, the application for production access, and
production releases. The built-in browser's Play Console session is signed in: read Policy status there (Publishing
overview, then Policy status → issue details) and use it, with the owner's approval, for console steps. Record each
console change in the ledger with what the page showed afterwards.

## Production access for a new personal account

A new personal developer account needs a closed test before production access ([accounts](accounts.md#new-personal-account-testing)).
Record the closed-test track, opt-in link, start date, participant count and feedback as `google.closed-test`.
Recruiting testers is owner-approved outreach, never a Reddit post (James, 2026-12-06: "no reddit posts").

## Gotchas

- **Package names are permanent**, and a package offered free can never become paid: set a paid price before any
  track offers it ([accounts](accounts.md#pricing-before-offering-the-app)).
- **Target SDK:** Play requires 36 or later for new apps and updates since 31 August 2026.
- **Version codes only rise**, across every track and every uploaded bundle, including bundles on no track.
- **News apps** (category News & Magazines) complete the News declaration and show publisher and contact details
  inside the app (Play rejected Newsworthy version 16 until Settings showed the publisher, 2026-10-19).
- **Every rejection teaches the skill.** Play's rejection message is in Policy status and the Play Console Inbox. Once
  its root cause is established, follow [ledger](ledger.md), "Rejection recovery and prevention".
- **Review states** live in Publishing overview ("Changes in review", "Changes not sent for review"); a committed edit
  with `--hold` has not been sent.
- **A cloud container's Maven downloads can be rate-limited** (HTTP 429), and EAS sandboxes lack emulator
  acceleration: build and emulate on the Mac.
