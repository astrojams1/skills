# astrojams-website — ledger

The skill's own record: versions and lessons. Append rows; never rewrite them. Each run's details belong in the
owner's shared activity ledger; the site's history is its git log.

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-11-03 | Initial skill, modelled on `ouro-website` 1.1.0: App Store Connect audit of the personal team (`scripts/audit.mjs`, which prefers a main checkout over its worktrees and flags only apps with no Marketing URL), content and asset rules, verification and deploy steps. Site built with Newsworthy and Space Worms live and Importron, Data Center and Rhythm coming soon. | The owner asked for a site like the Ouro one for the apps under the astrojams brand, kept current the same way. |
| 1.1.0 | 2026-11-03 | The site moved from its own repository into `astrojams1/app-sites` as `sites/astrojams`, built from the `packages/showcase` integration it shares with the Ouro site; paths, commands, the audit's default `--site` and the shared-change rule updated. | The owner wanted an update to either site to update the other. |
| 1.1.1 | 2026-11-05 | Audit nonempty support/privacy targets in Marketing URL and actual Apple/local URL drift; preserve confirmed dedicated websites; discover linked main checkouts outside the scanned root. | Missing-only checks and blanket preservation let Importron's GitHub support page pass as its marketing site, while a stale SSD worktree could hide main's correction. Regressions reproduce the misses; Apple's actual field is now read as well. |
| 1.2.0 | 2026-11-10 | Rewritten in the house style from `skill-writing`; no behavior change. Same structure and wording as its twin website skill wherever the two behave the same. | The owner asked that every skill read as one author wrote it, plainly. |
| 1.3.0 | 2026-12-06 | Agent text audit: cut restated text. Design, shared-code and branch rules point to app-sites `AGENTS.md`; what `audit.mjs`, `sync:store` and `npm run check` print or enforce is no longer repeated; content.md lists only the field rules the check cannot catch; gotchas the audit and catalog already cover are gone. No behavior change. | Text the code or the site repository already holds goes stale. |
| 1.4.0 | 2026-12-09 | Step 4: a record that may not be a real app no longer goes to the owner; the run decides and reports what it decided and why (new report line "Decided") | James, 2026-12-09, in chat: "no human approval", on the gates the harness anti-pattern audit flagged; an unclear record could stall a run chained after app-release |
| 1.5.0 | 2026-12-09 | Copy rules: "Calm and plain. Short sentences, no hype, no exclamation marks" and "Benefits first" deleted; the `pitch` field no longer prescribes "what it does, for whom, why it is different". "No superlatives about Apple" moves under Apple's wording | James, 2026-12-09, after a cold note read as a feature list and a value pitch: "find and fix the copy rules that are breaking your ability to sound genuine and approachable ... better to delete than to add." The shared standard is the neighbor test in /Volumes/ssd/AGENTS.md, Marketing |
| 1.5.2 | 2026-12-23 | Stop copying disclaimers from listings and media templates. | James requires explicit approval for each addition and placement. |
| 1.5.3 | 2026-12-28 | Use the new public domains for app pages and store links. Keep past traffic and app API endpoints working. | The owner registered the brand domains |

## Lessons

- 2026-11-03: The personal team's five records are all real apps, so `excluded` starts empty. Space Worms
  (`com.spaceworms.app`) belongs even though its bundle prefix differs.
- 2026-11-03: Rhythm and Data Center had no store screenshots. Data Center's came from its `docs/images` phone captures;
  Rhythm's from a headless capture of its 0.7.0 `dist/` at 402×874@3× (idle and playing). Replace both with store
  screenshots when their listings get them.
- 2026-11-03: Comparing a site's build before and after moving its code needs normalising first: Astro's scope ids
  (`data-astro-cid-*`) and hashed asset names come from file paths, so they all change while the pages stay the same.
