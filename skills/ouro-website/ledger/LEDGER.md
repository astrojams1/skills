# ouro-website — ledger

The skill's own record: versions and lessons. Append rows; never rewrite them. Each run's details belong in the
owner's shared activity ledger; the site's history is its git log.

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-11-02 | Initial skill: App Store Connect audit (`scripts/audit.mjs`), content and asset rules, verification and deploy steps. Site launched at https://ouro-apps.vercel.app with Füd live and Nametag, Giraffe Stretch, Pipsqueak and Moment to Meaning coming soon. | The owner asked for a marketing site for Ouro's family apps that never falls out of date without being told. |
| 1.0.1 | 2026-11-02 | Document optional `lifestyle` art separately from real screenshots, with visible generated/model disclosure, provenance and accurate UI references. | The site's owner-authorized Nametag lifestyle section shipped in ouro-apps PR #1; later updates must preserve its evidence boundaries without making lifestyle art mandatory. |
| 1.1.0 | 2026-11-02 | The site moved to the minimal "colour stage" design; the skill documents it, the new `spotlight`, `humanSupport` and `links.website` fields, copy from the makers' own materials, and the in-browser stage scroll check. | The owner found the first design busy and chose the colour stage from three motion concepts; Jinjin asked the site to show how Moment to Meaning's AI and real people work together. |
| 1.2.0 | 2026-11-03 | The site moved into `astrojams1/app-sites` as `sites/ouro`, built from the `packages/showcase` integration it shares with the astrojams site; paths, commands, the audit's default `--site` and the shared-change rule updated. Brand and voice lines now live in the catalog's `site.brand` and `site.copy`. | The owner wanted an update to either site to update the other; the two had been copies of one codebase with different brands. |
| 1.3.0 | 2026-11-10 | Rewritten in the house style from `skill-writing`; no behavior change. Same structure and wording as its twin website skill wherever the two behave the same. | The owner asked that every skill read as one author wrote it, plainly. |
| 1.4.0 | 2026-12-06 | Agent text audit: cut restated text. Design, shared-code and branch rules point to app-sites `AGENTS.md`; what `audit.mjs`, `sync:store` and `npm run check` print or enforce is no longer repeated; content.md lists only the field rules the check cannot catch. No behavior change. | Text the code or the site repository already holds goes stale. |
| 1.5.0 | 2026-12-09 | Step 4: a record whose fit is unclear no longer goes to the owner; the run decides and reports what it decided and why (new report line "Decided") | James, 2026-12-09, in chat: "no human approval", on the gates the harness anti-pattern audit flagged; an unclear record could stall a run chained after app-release |
| 1.6.0 | 2026-12-09 | Copy rules: "Calm, warm, plain. Short sentences, no hype, no exclamation marks" and "Benefits first" deleted; the `pitch` field no longer prescribes "what it does, for whom, why it is different", and FAQs are questions parents ask, not objections. "No superlatives about Apple" moves under Apple's wording | James, 2026-12-09, after a cold note read as a feature list and a value pitch: "find and fix the copy rules that are breaking your ability to sound genuine and approachable ... better to delete than to add." The shared standard is the neighbor test in /Volumes/ssd/AGENTS.md, Marketing |
| 1.6.2 | 2026-12-23 | Stop copying disclaimers from listings and media templates. | James requires explicit approval for each addition and placement. |
| 1.6.3 | 2026-12-28 | Use the new public domains for app pages and store links. Keep past traffic and app API endpoints working. | The owner registered the brand domains |

## Lessons

- 2026-11-02: Vercel deployed a `github-actions[bot]` commit from the private repository (the store-sync workflow's
  first run, deployment `dpl_Fq9shCvKZys6sWq6anUNmbz13JDJ`), so the six-hourly sync needs no deploy hook.
- 2026-11-02: The team holds non-family and duplicate records (First Five, two earlier Giraffe Stretch records, two
  pre-Füd placeholders). They are listed under `excluded` with reasons so audits stay quiet about them.
- 2026-11-02: Moment to Meaning's human-support discovery is in development (no live matching or booking). The site
  says so wherever it appears; update the copy when Jinjin says it is live. Jinjin is re-recording the app's demo
  video for the latest TestFlight build; the site has no video slot yet.
- 2026-12-29: ChatGPT could cite Füd from the App Store alone. When given the landing page and asked to find the agent guide, it found the contact form instead. A separate trial with the Markdown URL found the correct room. Check the visible route independently from the head links and confirm delivery in the desk.
