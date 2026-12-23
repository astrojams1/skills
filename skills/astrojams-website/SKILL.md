---
name: astrojams-website
description: Keep the astrojams apps website (https://astrojams-apps.vercel.app, sites/astrojams in repository astrojams1/app-sites, which it shares with the Ouro site) true to the App Store without being asked. Audit every app on the owner's personal James Thompson App Store Connect team (team CWQ9AWJF8T), add or exclude new apps, flip "Coming soon" to the App Store badge on release, refresh names, subtitles, copy, screenshots, icons and theme colours, and deploy. Use whenever an app record on the personal team is created, uploaded, submitted, approved, released, renamed or its listing or screenshots change; when the "astrojams website needs an update" issue opens; when someone asks whether the site is current or to change its pages, copy or design; and at the end of any app-release run for a personal-team app.
metadata:
  version: "1.5.2"
  ledger: ledger/LEDGER.md
---

# astrojams website

**Keep the astrojams apps website true to the App Store.** The site markets every app on the owner's personal James
Thompson App Store team. Every app has a landing page at `https://astrojams-apps.vercel.app/<slug>/`, the link to share.
An app without a website of its own uses that page as its App Store **Marketing URL**. An app with its own site keeps
it, and its page here links to it.

Done means: every app on the team is shown or excluded with a reason, the live pages match the store, and the run is
recorded.

## Where things are

| What | Where |
|---|---|
| Site repository | `/Volumes/ssd/code/app-sites` (GitHub `astrojams1/app-sites`, private), folder `sites/astrojams`. Its `AGENTS.md` holds the design, shared-code and branch rules |
| Project home (research, captures, staging) | `/Volumes/ssd/projects/app-sites/astrojams/` |
| Curated catalog | `sites/astrojams/src/data/apps.json` |
| Images | `sites/astrojams/src/assets/apps/<slug>/icon.png` and `screen-N.jpg` |
| Vercel | team `astrojams1s-projects`, project `astrojams-apps`, Root Directory `sites/astrojams`; deploys `main` |

**What runs on its own.** A GitHub workflow refreshes `store.json` every six hours, so a release flips the badge by
itself. It opens the issue **"astrojams website needs an update"** in `astrojams1/app-sites` when Apple lists an app
on the team that the catalog neither shows nor excludes, or a live one disappears. Everything else needs this skill.

## Authority

The owner approved this on 2026-11-03: routine updates from verified store facts ship without asking.

This approval excludes disclaimers. Add one only if James explicitly approves it for that page.
Repository rules and approval holds outrank this skill.

## A run

Use Node 22 (`PATH=/opt/homebrew/opt/node@22/bin:$PATH` on the owner's Mac); the default `node` is too old for Astro.

1. **Sync.** At the site repository's root, run `git pull --ff-only` and `npm ci`, and read its `AGENTS.md`. Check open
   issues with `gh issue list --repo astrojams1/app-sites`. This site's issues carry "astrojams" in the title.
2. **Refresh public status.** Run `npm run sync:store -w sites/astrojams`. A non-zero exit names an app to handle.
3. **Audit App Store Connect.** Run `node <this skill>/scripts/audit.mjs` (`--json` for detail). Work every
   **Action** and **Follow-up** it lists.
4. **Decide each new record.** Add every real app the owner is shipping on this team, games and tools alike. Add a
   duplicate, placeholder or test record to `excluded` with a one-line reason, so no audit asks again. When it is
   unclear whether a record is a real app, decide anyway. Say what you decided and why in the report. No record
   waits on the owner (James, 2026-12-09). An app appears once it has an App Store Connect record
   and a listing or README to draw from. It does not wait for review.
5. **Write or refresh the entry** per [content](references/content.md). Draw on the app's own listing (its
   repository's store data, else App Store Connect), its README and its website.
6. **Source the images** per [assets](references/assets.md): a 1024px icon, 2 to 6 real screenshots, alt text.
7. **Verify, then ship.** Commit to `main` naming the apps changed, and push. Confirm the Vercel production deployment
   for that commit is `READY` and the live pages show the change.
8. **Close the loop.** Close the GitHub issue with a comment saying what changed. Set each follow-up's
   `listing.marketingUrl` in its app repository, through that repository's normal branch or pull-request flow. If it
   has unrelated work in progress, record it as the next action in its release ledger instead. app-release sends it
   with that app's next `asc.mjs listing`.

## Verify

- **Tests and build.** At the repository root, `npm test` and `npm run build` (both sites) pass. When `npm run check`
  (part of the build) fails, fix the data. Never weaken the check.
- **Every changed page.** Run `npm run preview -w sites/astrojams` and look at each changed page at 1280px and 375px
  wide. Sections fade in on scroll, so wait a second (or add `is-visible` to `.reveal` elements) before judging a blank
  area. At phone width, `document.documentElement.scrollWidth` must equal the viewport width.
- **Scroll check,** after any home-page change (an app added, removed or reordered, new screenshots, stage code). Load
  `packages/showcase/tests/browser/stage-scroll.js` into the preview's home page and `await stageScrollCheck()` at
  1440×900 and 375×812. It must return `ok: true`. A full run takes minutes and evaluation tools time out, so start it
  without awaiting, store the result on `window`, and poll.
- **iPhone Safari.** Every iPhone browser runs WebKit, and the browser pane is Chromium. After a layout or stage
  change, also open the preview in Mobile Safari on an iOS Simulator. Follow the owner's simulator storage and lease
  rules.
- **Link-preview card.** Open `sites/astrojams/dist/og/<slug>.png` and check the headline, icon and status fit.
- **Badge.** A live app shows Apple's badge. A coming-soon app says "Coming soon to the App Store" and never shows it.
- **Live.** After deploying, `curl -s -o /dev/null -w '%{http_code}' https://astrojams-apps.vercel.app/<slug>/` is 200.

## Rules

- **Follow the site repository's `AGENTS.md`** for design, shared code (`packages/showcase` changes both sites) and
  when to open a pull request.
- **Keep a Marketing URL only if it is a real product site.** An existing URL is not proof of one. Don't keep an old
  support, privacy or technical issuer URL as marketing just because it is set. Review each flagged target against the
  owner's direction and where it really leads. If the owner chooses a dedicated dual-purpose home, record it in the
  catalog's `links.website` so later audits preserve it.
- **Never change App Store Connect from this skill.** Save the fix or the recommendation in the app's repository.
  app-release sends it and reads back Apple's field. Never claim a local edit changed App Store Connect.
- **Never print or log a key value.**
- **Preserve anyone else's uncommitted work.**

## Report

- **Changed:** what changed per app, the commit, the deployment and the live URLs. Say when a change reached both
  sites.
- **Follow-ups:** the audit's remaining follow-ups.
- **Decided:** each record whose fit was unclear, what you decided and why.
- **Needs you:** only steps shown to need the owner.

## Gotchas

Icon, screenshot and link-preview lessons are in [assets](references/assets.md), under Lessons.

## Records

- **Activity ledger:** log each run as the owner's `AGENTS.md` requires, with `skill: "astrojams-website"` and the
  commit, deployment id and URLs as evidence.
- **Lessons** that would change the next run go in [ledger/LEDGER.md](ledger/LEDGER.md), and in Gotchas when they
  generalize. Append rows; never rewrite them.
