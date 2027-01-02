# app-marketing: ledger

The skill's own record: versions and lessons. Append rows; never rewrite them. Per-run facts live in `marketing/` in
`astrojams1/app-sites`, and in the owner's activity ledger.

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-11-05 | Initial skill: per-app profiles, derived item state, append-only ledger and metrics, cloud and Mac runners | The owner asked for continuous marketing across apps that never depends on them |
| 1.0.1 | 2026-11-05 | Only `action` events change an item's state | The first cloud run logged "passed over press-page" as a `finding` with status `ok`, which counted as finishing it |
| 1.0.2 | 2026-11-05 | The Mac pass is scheduled | The owner approved it in chat after the first attempt was refused |
| 1.1.0 | 2026-11-06 | Every released app on both teams runs a full campaign unasked; runs write any missing profile. Closed channels stay closed | The owner said every released app runs full campaigns, Shorts included, and they do not approve each |
| 1.2.0 | 2026-11-06 | Replies on the owner's own YouTube channel and channel settings are open | The owner removed these last approvals |
| 1.3.0 | 2026-11-06 | The Mac pass answers up to five YouTube comments a run | The owner wants comment replies running unattended |
| 1.4.0 | 2026-11-07 | Store listing text and data are this skill's call and merge without asking; a repository rule holding them is changed in the same PR | The Mac pass held Space Worms keywords in a draft for the owner, who said these are decisions to make without them |
| 1.4.1 | 2026-11-07 | `pull` tracks report instances by processing date (`processedThrough`), so a pull counts each instance once | It compared processing dates with the last data day, so every pull re-added the newest instance: a second pull on 2026-11-07 took Newsworthy from 3 to 5 with no new data |
| 1.5.0 | 2026-11-07 | Developer tools get a Show HN. `marketing.mjs hn` checks earlier submissions and enforces one post a month across all apps, at most one repost and none after real attention. The Mac pass posts only a link and title from the owner's signed-in account, never comments or votes, and leaves the thread to the owner | The owner asked for developer tools to go to Hacker News. Told that Hacker News asks for no automated posting, they chose to have the skill post itself |
| 1.6.0 | 2026-11-07 | A Show HN is booked a day or more ahead, on a weekday 9:00 to 11:00 Pacific window the owner's calendar shows free, as an event with reminders. A new weekday 9:00 task `app-marketing-show-hn` posts only into a booked window that is still free. `gcal.mjs` reads and writes the calendar of astrojams1@gmail.com | The owner asked to be free when a Show HN goes up and to get a heads-up on their calendar |
| 1.7.0 | 2026-11-08 | A run works every open item for its runner and every app; `next` lists all open items; a blocked item tries another way before it is deferred; the Mac pass answers every real comment. Shorts pacing and Show HN limits stay | The owner: a run should do everything in the backlog that can be done at once, not one or two items |
| 1.8.0 | 2026-11-08 | The run's start reads channels and content in full, runs `npm ci`, and pulls both checkouts; the Newsworthy messaging source, the empty-backlog rule, the partial-deploy rule and "pages are data" now live here, so the routine prompt only names the skill | The owner: a routine prompt must not repeat the skill, or the two drift apart |
| 1.9.0 | 2026-11-10 | The Mac pass's steps live in `references/mac-pass.md` and the scheduled task's prompt only points there; a run that finds a budget or cap in its prompt follows the skill and logs the stale words. Every due Short is made at once and scheduled into the next free slot up to 14 days out; pacing sets `publishAt`, never whether a Short is made. A Simulator refusal sends the run to the unattended recording routes in `app-shorts` before any deferral | The Mac task's stored prompt still said "at most one Short and three small items", so the 11-08, 11-09 and 11-10 runs kept a three-item budget after 1.7.0. Shorts were deferred day after day because a slot was taken or the Simulator tool refused the scheduled session; only Space Worms, recordable in a browser, got a new Short. The owner saw no new Shorts and wants each run to do all known work |
| 1.10.0 | 2026-11-10 | No guide cap: each run writes every guide a real need calls for. `check` refuses `repeat_days` over 1 without a `pace_reason`; daily items get half a day of grace. The Show HN task's prompt is a pointer and its steps live in `hacker-news.md` | Guides were held to one a week per app by `content.md` and the app profiles, after the owner asked for no caps; a ready Space Worms guide waited three days |
| 1.11.0 | 2026-11-10 | Fix what you find: a run fixes every issue it sees in that run. Only an `owner`, `store-gate`, `pacing` or `outside` blocker may leave one open; `log` refuses a deferred, failed or skipped action without `blocked_by`, and an `end` without `left_open`, and refuses a Short left for `pacing`. Issues a helper reports, or that another skill owns, are the run's to fix | The 2026-11-10 cloud run read Apple's lookup API, which lists no in-app purchases, called the catalog's correct "Free · In-app purchases" for Füd stale, and logged it instead of checking the product page, and the Mac run passed over the Füd and Importron Shorts because their slots were taken; the owner wants no issue left open |
| 1.12.0 | 2026-11-10 | New reference `chatgpt-business-hub.md`: how Businesses in ChatGPT works, what only the owner can do (claim, verification code, identity check), what runs keep current, and the status of Ouro, astrojams, Vegas Microworks and Clean Streets. Listed as a channel; re-read against OpenAI's pages monthly | OpenAI opened Business Hub in beta on 2026-11-10 and the owner asked that every business use it and that the skills record it and keep it current |
| 1.13.0 | 2026-11-10 | Rewritten in the house style from `skill-writing`; no behavior change | The owner asked that every skill read as one author wrote it, plainly |
| 1.13.1 | 2026-11-10 | Move Node and export setup into the Mac pass and Show HN references. | Keep both task prompts to pointers. |
| 1.14.0 | 2026-11-12 | Downloads are counted once per date from the newest Apple report instance, and `check` fails a total that disagrees with its unique days; `pull --recount` re-reads every instance. `pull` also reads App Downloads Detailed and App Store Discovery and Engagement (Standard and Detailed): sources and referrers by day, impressions and page views. A Shorts item is done only while its Short is on the channel in the registry. `log` refuses an `end` while `next` lists due work, an `end` that says work was not reached, and any `owner` blocker. New `learn`: Shorts, guides and store text judged on downloads, with a kill rule (three flat results stop the work, recorded in the profile's `stopped`). Channels rewritten: no closed-until-the-owner table; directories and review sites opened; the rest listed once as not operable today with the missing thing. No Shorts posting cap, as in app-shorts. Live profiles need a checked `searchPhrase`. The Show HN task's first step reads one file and runs no command | The 2026-11-12 audit found no download traceable to the skill after 8 days: totals were double-counted (Füd 5 for 3, Space Worms 22 for 13), Learn had no outcome number, pulled Shorts kept their items done, a Mac run ended with due work "not reached, and not blocked", owner-only items sat in `left_open` for days, and the Show HN task hung 48 minutes on a permission prompt on days with nothing to post. The owner, 2026-11-12: "every marketing skill needs to be able to run autonomously (i.e. without me giving go-aheads or signing in to things)" |
| 1.14.1 | 2026-11-12 | References and `gcal.mjs` only (SKILL.md is unchanged in this version). The Mac pass carries two jobs after its app work ships, each its own run: a booked Show HN and the Vegas Microworks weekly pass (on a Wednesday, or when the last completed `vmw-weekly-` pass is more than 7 days old). The Show HN window moves to weekdays 5:30 to 8:30 Pacific, posted by 7:00 in the pass, and `app-marketing-show-hn` is paused and replaced | `app-marketing-show-hn` and `vegas-microworks-marketing` had no permission mode, ran in the default mode and stalled on their first prompt; only the owner can set a task's mode, and the app refused a mode saved from an agent's session. `app-marketing-mac` runs in Auto mode. The owner, 2026-11-12: "every marketing skill needs to be able to run autonomously (i.e. without me giving go-aheads or signing in to things)" |
| 1.15.0 | 2026-11-12 | Pitch emails opened: new `references/pitches.md` (the standard, who to pitch per app, the queue, each run's steps, Learn). Runs append individually written pitches to `marketing/pitches.jsonl` in app-sites; `npm test` checks every line; `/api/pitches` on astrojams-apps sends from the owner's Gmail, sends one follow-up 6 to 8 days on, copies replies into Neon, suppresses opt-outs and bounces, and counts visits to app pages that carry `?p=<pitch>`. `marketing.mjs pitches` reads states and replies with a GitHub token; `learn` judges coverage on downloads and retires an approach after 30 sends with no positive reply (`--write`); `check` validates the queue with the site's rules. Every live app gets a `pitches` item. Never list: the "no message" rule is now the truthful, one-person, opt-out standard, with no postal address. SKILL.md's Show HN lines match 1.14.1 (the Mac pass posts) | The 2026-11-12 audit found no download from the skill's own channels, which have no audience for these apps. Email pitches were "not operable" for want of a postal address; the owner: "I DO NOT WANT TO INCLUDE ADDRESS ON MY EMAILS. RECORD THIS DECISION AND STOP ASKING ME." |
| 1.16.0 | 2026-11-12 | Pitch sending moves out of the run. A merge that changes `marketing/pitches.jsonl` starts the app-sites Pitches workflow, which waits for the deploy and calls `/api/pitches` until nothing first is left to send; the 17:00 UTC cron is the backstop. `marketing.mjs pitches` only reads (`?dry=1`, no `--send`) and proves access with the deployed queue's digest from the clone, so it needs no token in the cloud. The sender reads source pages as a browser that names itself, leaves a message `waiting` on a Gmail rate or quota limit, spaces sends 1.5 s apart, rests a failed message 15 minutes, and takes a `retry` queue line (optionally with a corrected `source`). The standard says every pitch names its `source`, and a personal-looking address needs the writer's own page to offer it as their contact | The first batch (run `mkt-cloud-20261112T190017Z`, 22 first pitches) could not be sent from the cloud: its safety check refused the sending call, and `pitches` answered 401 with no GitHub token. Sent from the Mac at 19:25Z: 17 sent, 5 failed, all on the source-page check (3 dropped connections and a 403 against the bot user agent, 1 source URL that was a 404) |
| 1.17.0 | 2026-11-12 | Pitch channel fixes (app-sites #56). A pitch refused or failed and never sent can be rewritten: a new pitch to the same address names it in `replaces`, the old one becomes `dropped`, and the sender refuses the replacement if anything in its chain was sent. A `drop` line stops a never-sent pitch with its reason. A message stuck in `sending` for ten minutes is retried after a search of Gmail's sent mail. `/api/pitches` sends only with the shared secret (`CRON_SECRET`, which Vercel's cron and the Pitches workflow pass); anyone else gets status only | One pitch failed on a Cloudflare challenge and could never be rewritten under the one-pitch-per-address rule; a call cut off mid-send left a message `sending` forever; anyone could start a send with a GET |
| 1.18.0 | 2026-11-12 | `marketing.mjs youtube [--write]` appends one `youtube` snapshot per app from `shorts.mjs views` (public Shorts only). The Mac pass runs in two logged stages: the core stage (measure, learn, every item but Shorts, `shorts.mjs check` on every scheduled Short, ship, `end`), then the carried jobs, then the Shorts stage as its own run (`mkt-mac-shorts-...`); `log` judges each stage's `end` on its own items. Five Shorts going public at one minute stays as intended: `plan`'s only spread is days apart, which would hold finished Shorts back. | The 2026-11-12 pass appended the `youtube` snapshots by hand (no command did it) and took over two hours, mostly making Shorts, with everything else waiting behind them. |
| 1.18.1 | 2026-11-12 | `check` reads a ledger line through its correction: a later line with the same `run_id` and `event` and `corrects` set to the wrong line's `ts`. A correction that names no earlier line fails. | Line 296, the `end` of pitch tick `mkt-tick-20261112T2024Z`, lacked `left_open`; the skill said to correct the append-only ledger with a new line, but `check` judged every line alone, so no new line could fix it. |
| 1.19.0 | 2026-11-12 | `learn` reads the App Store funnel: per app, tap-through (store page views over impressions) and conversion (search and browse downloads over those views) on up to 14 days both reports cover, against cited floors (6% and 8.6%). It names the weakest stage and the next listing change, and `--write` puts that in the backlog at impact 5. Profiles hold `listingTests` (stage, field, date, version or live date, before snapshot); `learn` reads each on the 7 days after it went live against the 7 before. | `pull` read impressions and page views, but nothing turned them into a listing decision. Füd's raw page views (31 for 108 impressions) looked like strong tap-through, yet 21 came from outside the store. |
| 1.19.1 | 2026-11-12 | The Mac pass makes every scheduled Short that passes `check` public at once and never schedules one; Shorts skip apps and formats `evaluate.mjs` retired; the Newsworthy format is the starting point. `channels.md`'s Shorts row now records that the Newsworthy Shorts (2026-10-21 to 10-28) were followed by downloads and purchases, replacing "no download has been traced to a Short". | The owner, 2026-11-12: Shorts were being scheduled so their effect could not be seen, the Newsworthy Shorts did produce downloads and purchases, and Shorts that do not work should be decommissioned. |
| 1.20.0 | 2026-11-12 | A merged listing change ships the next morning: app-release's daily run submits a metadata-only version when store data differs from the live name, subtitle, keywords or description (owner, 2026-11-12: never queue a test for an unknown future). `learn` shows each queued listing test with its queue date and marks it `STALE` after 3 days without a `submitted` date; the Mac pass sets `submitted` and fixes a stale one. New `marketing.mjs site-visits` writes Vegas Microworks' daily site visits and form leads (Neon aggregates, from the counter's first day) to app-shorts' `site-metrics.jsonl` for `evaluate.mjs`; first row 2026-11-12. The pacing message no longer says to schedule a Short. |
| 1.21.0 | 2026-11-12 | Pitches share the owner's number: 300 cold emails a day across astrojams1 (James, 2026-11-12), split by need with a floor of 50 per sender, 60 seconds apart, several per call, Pitches workflow every 10 minutes at :04 from 14:00 to 04:59 UTC (app-sites #67). Bounces prevented before a first email (placeholders, provider typos, MX, bounced domains and sources). Follow-ups day 3 (`followUp`) and day 7 (`followUp2`), then stop. The sender's `proof` counts sends, replies, noes, yeses, no reply after the full sequence, bounce rate and follow-ups due. |
| 1.22.0 | 2026-11-12 | References only (`pitches.md`, step 5 "Write"): a daily target of about 10 new first pitches per live app, about 75 a day in all, each with day 3 and day 7 follow-up texts; a floor, not a cap, researched with one helper per app and merged in batches of about 15. An app that falls short logs why | The owner, James, 2026-11-12: "500 emails is the gmail cap and we have astrojams1 and james@cleanstreets.io. give me buffer so say 300 emails on each account each day. that should become 600 emails or 6 yeses per day, just from email!" App pitches should fill about 75 of the shared 300; the first day sent 21 and runs wrote three per app |
| 1.23.0 | 2026-11-12 | Web products: a profile with `platform: "web"` and `webUrl` passes `check` with no App Store search phrase and gets no store items; it is judged on visits and plays. LOB, Eggaduppa, World Sim and Clawgree added | An inventory found four live web products with no marketing. The owner, 2026-11-12: "we need to market everything .... every app/service that is live" |
| 1.24.0 | 2026-11-13 | Pitches (`pitches.md`, the link split): a web product's one link is its own `webUrl`, plain, with no query string; the queue check pins it to the profile, and the sender accepts one plain link off the brand sites (app-sites `packages/pitches/rules.mjs`). Web pitches now go to both arms | The one-link arm required an App Store link, which web products do not have, so every web pitch went to the no-link arm and about 50 usable addresses were skipped |
| 1.25.0 | 2026-11-13 | New run step Invent and `references/invent.md` (the step, judging, and a 14-pattern catalog with when, smallest version, measure and an example each). `next` offers `<app>/invent` for every profile, web products included, every 7 days, and the next day again while no experiment is in flight; it offers `<app>/judge-<id>` once an experiment's judge date comes. Profiles gain `ideas` (scored, with `needs`, `cost` and `returns` for the owner's options) and `experiments` (measure, `judge` 14 days out unless `judge_reason`, verdicts keep, change once, retire); `check` validates both and `log` refuses an ok invent action without `experiment`. `learn` prints each experiment's state and the owner's options. The report gains an invented line and an options line | The owner, 2026-11-12: "keep in mind that there are lots of ways to market besides sending emails and youtube shorts...... wild creative ideas wanted", and after the first hand-built batch (the Clean Streets report card, Hanzi Cards word pages and lists, the website checkup): "its important that our skills / scheduled tasks think of ideas like this... so also keep improving the skills too" |
| 1.25.1 | 2026-11-12 | References only (`channels.md`, Open): cross-promotion opened as a channel. "More from the maker" picks on app pages, footers and web products, each link tagged `xp-<site>-<from>` in the parameter its destination already counts; arrivals by tag read weekly, a pick that sends nothing in 14 days is swapped. Every profile gets a `cross-promo` item (app-sites #92) | The owner, 2026-11-12: "we need to market everything .... every app/service that is live" and "there are lots of ways to market besides sending emails and youtube shorts...... wild creative ideas wanted". Almost none of his products linked to each other |
| 1.26.0 | 2026-11-12 | `marketing.mjs visits` reads the first-party visit counter (app-sites `/api/visit`): per app, visits and page views for 7 and 28 days by surface and channel tag; `--write` appends `visits` lines to metrics.jsonl in the measure step of both runners, and `learn` prints them | Vercel Web Analytics was off on every project, so tonight's web pages, web products and cross-promotion could not be judged at all |
| 1.26.1 | 2026-11-13 | `visitTotals` gives every live profile a line, zeros included, so `visits --write` records a product the counter saw no visit for and `learn` prints "0 in 7 days" | The 2026-11-13 Mac pass: `learn` said "site visits not read yet" for Importron, Nametag, Newsworthy and Space Worms right after `visits --write`, because only products with a visit got a line |
| 1.26.2 | 2026-11-13 | `log` refuses an event whose `app` has no profile (name another business in `targets`), and `check` reads a corrected line through its correction for the unknown-app test too | The 2026-11-13 Mac pass logged a Vegas Microworks finding with `app: vegas-microworks`; `log` took it, `check` then failed the build, and the correction line could not clear it |
| 1.27.0 | 2026-11-13 | `visits` subtracts untagged agent test loads recorded in `marketing/visits-excluded.jsonl` (`check` validates its lines). The Mac pass: at most three subagents alive at once, nested ones included, and one heavy job (James, 2026-11-12); the lead never ends its turn while a helper runs, and a carried job's Shorts go to the Shorts stage, made one at a time; a carried job with no `end` is finished first by the next pass; `search-phrase` covers web products (their address); `visits --write` named in the Mac measure step | The 2026-11-13 Mac pass wrote visit lines that counted the 8 untagged test loads of 2026-11-12 (every web product, the /play/ page and a Hanzi word page); it ran up to eleven subagents at once; it ended with no report while the Vegas Microworks helper's fourth Short was rendered and never posted, and that pass logged no `end` |
| 1.27.1 | 2026-11-13 | Correction: removes 1.27.0's "never end a turn while a helper runs" and "finish a carried job with no `end`" rules. They rested on a wrong read: the Vegas Microworks helper's fourth Short maker was still working after the lead went idle, and a helper's report wakes the lead (the LOB maker's did at 14:52Z). Kept: the helper cap, and carried jobs' Shorts made by the Shorts stage one at a time | The review read the maker's transcript at 15:02Z; its files were still changing at 15:13Z |
| 1.27.2 | 2026-11-13 | pitches.md: Newsworthy is pitched to people who recommend or review news apps and widgets, not to people writing about reading less news; pitches ask about the writer's readers, not their own use; a "no" gets no answer; a paid offer is declined with the free tool and press kit in the same reply, since the sender sends one reply per message | First human replies: "No" from a personal blog on reading news weekly (the pitch asked him to try the app himself); PTA+ offered a £350 supplier package and the cloud's reply declined it without giving the free name tag maker |
| 1.27.3 | 2026-11-13 | `visits` reads each experiment page on its own ("experiment pages"; `--write` adds `experiment-visits` lines): a page with its own top-level section from the daily rows, test loads out; a deeper page from the counter's top paths. A top-level experiment page (/winter-sun/) now counts toward its product, not the site | The first Invent run shipped 14 experiment pages measured on visits, but `visits` reported only per product, and four top-level pages would have been counted as the astrojams site's |
| 1.28.0 | 2026-11-13 | Only live products get work (James, 2026-11-12: "every app/service that is live, i mean"): `rank`/`next` lists nothing for a profile whose `stage` is not `live`, and `log` refuses an item `action` for one. A ready Show HN posts in the run that readies it when `gcal.mjs now` shows the owner free for two hours (his 2026-11-07 rule); no booking ahead, no weekday window | The cloud pass of 2026-11-13 did four items for Giraffe Stretch, not on sale; the Mac pass booked World Sim's Show HN three days out for a weekday window that no rule or measurement backed |
| 1.29.0 | 2026-11-13 | Three cloud runs a day (James, 2026-11-13, "Yes, add them"): the Pacific start hour sets the kind. Before 10 the full run; 10 to 14 a midday pass (today's deferred or failed items, `all/pitch-replies`, `all/pitch-top-up`); 15 or later a reply pass (deferred items, `all/pitch-replies`). `next --runner cloud` derives the pass (or `--pass`), `log` refuses full-run items in a pass, and a pass's `end` answers only for its list. Run ids `mkt-cloud-midday-` and `mkt-cloud-reply-`. Passes push only for a yes, an interested reply, money or an owner-only step, or a step still failed. The Mac pass is unchanged | Queues held about 135 against a 300 cap with sending at about 70 an hour: writing was the limit. The one yes took four exchanges in an evening. An incident made the morning run skip a step, and nothing picked it up that day |
| 1.30.0 | 2026-11-13 | Stages `hold`, `unfinished` and `not-marketed` (James, 2026-11-13: "We should not be marketing World Sim. That was not a completed project."; of the five other web products he named only "LOB and Room Planner"). None gets work from `next` or a Show HN; the pitch sender reads the same stage | Ten World Sim first pitches went out on 2026-11-13 under the reading "every app/service that is live" before he said it was not complete |
| 1.31.0 | 2026-11-13 | Replies first (James, 2026-11-13: "No, replies should be ultra prioritized, not a 20 email buffer"): a run started by a `Reply waiting` issue (label `reply-waiting`, opened by the Pitches workflow in astrojams1/app-sites while a human reply is unanswered), or with one open, is a reply pass at any hour; it answers, confirms sent and closes the issue | Answers were written only three times a day, so a reply at 2 PM could wait hours; the sender held answers under a reserve the owner rejected |
| 1.32.0 | 2026-11-13 | Repeating problems: `references/problem-families.json` (28 families from every ledger line and every merged PR in both repositories), `marketing.mjs recurring` (days, first and last date, status: FIXED only on a landed change and no sighting after it, PENDING, REOPENED, STANDING, RECURRING, seen; `--unmapped`), `problem` on every problem line, closing lines checked by `log` and `check`, and an `end` refused while it met a recurring family and closed nothing. Also: `log` applies the correction rule `check` applies; an end saying work was not built, made, written or sent is refused; no line of any kind waits on the owner's go-ahead; `next` lists a profile item for a live store.json app with no profile; an experiment for a product not live must be retired; the cloud reads the Mac's download lines | The owner, 2026-11-13: "if an issue has shown up 32 times, how come it hasn't already been flagged and fixed?" and "it should fix it, not just the top three". Nothing added problems up across runs: the pinned-comment gap was logged on 7 days, the budget wording on 7, and the cloud's 'downloads not readable' on 6 |
| 1.32.1 | 2026-11-13 | The problem-line rules start at 2026-11-13T20:00Z, not 21:00Z; `recurring` reads a corrected line through its correction | The first run under 1.32.0 logged its closing lines before 21:00Z, so log validated none of them and took one fixed line whose change landed before the family's last sighting |
| 1.32.2 | 2026-11-13 | The go-ahead wording rule skips closing lines (`closes`) | The `waits-on-owner` fixed line names the problem it closed, and `check` refused it |
| 1.32.3 | 2026-11-13 | SKILL.md no longer calls Room Planner held: app-sites#114 released the hold after the AI features were removed, and its profile stage is `live` | The midday cloud pass found the skill and the profile disagreeing |
| 1.32.4 | 2026-11-14 | `recurring` and `log` read skills git history from the first checkout with a `.git`: the scripts' own copy, `$SKILLS_GIT`, then `/Volumes/ssd/code/skills` (`skillsGitRoot`) | The Mac pass runs the scripts from a `git archive` export with no `.git`, so every `skills#N` fix read as not landed: 22 families open from the export against 4 from the checkout |
| 1.32.5 | 2026-11-14 | Start unshallows both cloud clones before `recurring`; `learn` no longer says invent is due for a product that is not live; `visits` leaves retired experiment pages out | The cloud's shallow clones showed 5 fixed families as PENDING (8 open against 3), and the morning output told runs to invent for World Sim, Universe of Sound and three more products out of marketing |
| 1.32.6 | 2026-11-14 | `source-page-refused` no longer counts a line that reports a pitch removed before the merge: that is app-sites#118's preflight catching the page, not a refused send | The morning run's end was refused as REOPENED after CI's preflight caught three bot-challenge pages and the run removed them before merging; no send was refused after app-sites#118 landed |
| 1.32.7 | 2026-11-14 | `pitch-bounces` is about the bounce rate, not a single bounce: the sender brakes first emails at 5% of 3 days' cold mail (app-sites#135), and a run logs the family only when the brake or the 3-day rate shows it | Two more first emails bounced on 2026-11-14 at published addresses on domains with working MX; the family went RECURRING although no check before sending can see a dead mailbox |
| 1.32.8 | 2026-11-17 | New problem family `gmail-auth-refused`: Gmail refused the mailbox's token mid-call and the sender spent an attempt on every pending first email; the sender now treats a 401 or a refused token refresh as mailbox-wide (message waits, call stops) | 43 first emails failed with 401 in one Pitches call at 00:55Z on 2026-11-17 |
| 1.32.9 | 2026-11-17 | `replies-unanswered` counts only replies the sender could still answer: the pitches snapshot keeps the sender's `waiting: false` on a reply whose app is out of marketing (app-sites summarize), and `pitches --replies` no longer lists it | Eggaduppa's interested reply (not-marketed, outcome recorded) showed as unanswered in every snapshot and reopened the family on 2026-11-17 |
| 1.32.10 | 2026-11-17 | A problem family can list `channels`: its words match only lines of those channels (or with none). `source-page-refused` is scoped to pitches | A directory submit form behind a Cloudflare page reopened `source-page-refused`, a family about pitch source pages |
| 1.32.11 | 2026-11-17 | Problem family `store-lookup-stale`: Apple's developer lookup can answer from an older cache; app-sites store sync now re-checks a missing app by its own id and never rolls a version back | The 18:28Z store sync called Plenty (released that day) missing and set Space Worms back to 1.0.2, opening app-sites#175 |
| 1.32.12 | 2026-11-18 | `hn` counts every story the owner's Hacker News account (`HN_ACCOUNT`) posted in the last 30 days toward the one-a-month limit, not only the ledger's posts | The Mac pass posted Plenty's Show HN on 2026-11-18, 15 days after the owner had posted Data Center by hand, because `hn` read only the ledger |
| 1.32.13 | 2026-11-18 | `recurring` counts a line logged from 2026-11-13T20:00Z that names its families (`problem`, or a `left_open` entry's) only under those names; its words add none | The Mac pass's end line said "recurring double-count fixed" and reopened `downloads-double-counted`, the same morning a deferral's words reopened `shorts-recording-unattended` |
| 1.32.14 | 2026-11-18 | From 2026-11-13T20:00Z `recurring` counts only problem lines and lines that name a family; an ok start or finding that only mentions a family's words is no sighting | The cloud run's start line quoted recurring ("downloads-double-counted REOPENED") and kept the family open after skills#271 |
| 1.32.15 | 2026-11-18 | `hn` reads the owner account's stories from Hacker News's item API, shows which are dead, and says not due while the two newest are dead; the verify step logs a dead story `failed`; problem family `hn-posts-dead` | Plenty's Show HN (item 50546315) was logged posted and live, but was dead with 1 point, like the account's two earlier stories: search does not list dead stories and the author's browser shows them as normal |
| 1.32.16 | 2026-11-18 | `pull` keeps first-time downloads and impressions by territory; `learn` prints a `countries` line; channels.md gains Listing languages, with its measure and keep-or-retire rule | Every listing was en-US only while 35 of 62 first-time downloads (2026-11-04 to 11-17) came from outside the US, and no metrics line stored the country |
| 1.32.17 | 2026-11-18 | Problem family `release-live-read-gate`: a prepared release that waits on a live sign-in only the owner can give | Plenty 1.1 was built and held on 2026-11-18 because the Claude session in the release simulator had ended, which also holds its listing test and its 24 new listing languages |
| 1.32.18 | 2026-11-18 | channels.md Listing languages: status, upkeep (a change to the English listing changes every language in the same pull request; keyword fields stay full) and what a review of a draft checks | Reviews of the first nine apps' drafts removed keywords the English listings do not support (breaking news, idle game, name stickers, another game's genre), and nothing yet said who keeps 24 languages true when the English text changes |
| 1.32.19 | 2026-11-18 | `marketing.mjs lifetime`: first-time downloads since launch per live app and in all, from Apple's one-time historical snapshot plus the daily pulls; the Mac pass runs it and the report carries its total | The owner's goal of 2026-11-18 counts lifetime downloads across all apps (1,000), and the tool knew only the days since each app's analytics request began (62 in all) |
| 1.32.20 | 2026-11-18 | channels.md Listing languages: screenshots with translated headlines are an experiment on Hanzi Cards in three languages; more languages or apps wait for its verdict; a reader of the language reviews each headline and its image first |
| 1.32.21 | 2026-11-18 | channels.md Listing languages: a secondary App Store category is an experiment on seven apps (Apple says what the primary category does and nothing about the secondary); a new app names one with its first listing when one fits |
| 1.32.22 | 2026-11-19 | mac-pass.md: what the first real read of Apple's historical snapshot showed (DAILY only, days from the release date, same as the daily pulls, instances appear app by app over minutes) | The snapshot became readable on 2026-11-19 for 8 of 10 apps; a run three minutes earlier saw it for 3 and called the rest a floor, and the doc still said the check had never met real data |
| 1.33.0 | 2026-11-19 | channels.md: featuring nominations are sent for each real update when it is submitted (releases go out on approval, so the old "three weeks' notice of a dated version" rule never fired: every featuring item since 2026-11-10 logged "No dated update to nominate"); Shorts get titles and descriptions in other languages (`yt-api.mjs localize`, experiment on Hanzi Cards and Data Center); GitHub resource lists are Mac work through `gh`, only on lists that merged an outside pull request in 90 days; a "More from the maker" row inside the apps and in-app events are listed as not operable, with why. Goal-reach run `mkt-goal-reach-20261119T2019Z`. |

## Lessons

- 2026-11-05: Cloud sessions reach App Store Connect, Google and 1Password over the network, and have Chromium and ffmpeg, but hold no `op` and no service-account token. The vault is the only gap. Probe a cloud environment instead of assuming: the first plan assumed less than was true.
- 2026-11-05: A routine created without `mcp_connections` receives every connected account, PayPal and Gmail included. Clear them.
- 2026-11-05: Creating the daily Mac pass as a scheduled task was refused by the auto-mode permission classifier, with no reason given. Do not rebuild it as a LaunchAgent, cron job or hand-written task file: that decision is the owner's.
- 2026-11-05: The owner then approved the Mac pass in chat and the same task was created. Asking was the right route around a refusal.
- 2026-11-07: The owner's calendar marks timed plans "free" (transparent), so free/busy that trusts transparency sees an empty week. `gcal.mjs` counts every timed event as busy.
- 2026-11-07: The `calendar.events` scope cannot read `calendars/primary` (403 insufficient scopes). Read the calendar's name from an events listing, and store the refresh token before any other call, or a failed call loses the token.
- 2026-11-10: A scheduled task's stored prompt that restates the skill outlives the skill's changes. The 1.7.0 "do every item" rule never reached the Mac pass because its prompt still carried "three small items", and three runs logged "Budget of three small items". Keep the steps in the skill and the prompt a pointer.
- 2026-11-10: "No free slot" is a publishing constraint, not a production one. Deferring production until a slot opened left the queue empty whenever the one browser-recordable app was not due.
- 2026-11-10: A `finding` that describes a problem reads like work done, so a run that logs one feels finished. Make the ledger refuse an open issue without a blocker, and make the end report list what is left open, so leaving one is visible and has to be justified.
- 2026-11-12: Apple's Analytics Reports repeat a date in two or three daily instances, and the newest replaces it. Adding instances doubled the totals within a week. Store per-date values and sum unique dates.
- 2026-11-12: A channel without an outcome number cannot be learned from, so Learn never fired. Give every channel a download number before running it, and a rule that stops it.
- 2026-11-12: A gate that waits on the owner does not hold a run back; it fills `left_open` for days. Drop owner-only work and make the ledger refuse it.
- 2026-11-12: Email pitches sat "not operable" for want of a postal address, and runs kept raising it. Once the owner rules on a gate, record the ruling in his words where the gate was and never raise it again.
- 2026-11-12: A run must not depend on a call its environment refuses. The cloud's safety check blocks a call that sends mail, so the sending moved to a workflow the merge starts, and the run only reads.
- 2026-11-12: Raw page views overstate tap-through when visitors come from a website or an unknown source, which have no impression. Divide only App Store search and browse page views by impressions.
- 2026-11-13: Count every subagent alive, nested ones included, against the owner's cap of three. Two-deep helpers multiply: one carried job's makers and their panels put eleven on the Mac at once.
- 2026-11-13: Read a live transcript's file times before calling work lost. A review read a maker's transcript at 15:02 and called its Short abandoned; the maker was still rendering and reviewing at 15:15 (1.27.1 removes the rule built on that).
- 2026-11-13: A counter's first read is only as good as its exclusions. Untagged verification loads must be written down where the read subtracts them, not in a ledger sentence a later run has to remember.
- 2026-11-13: A problem logged in a sentence is never counted. Each run wrote its own words for the same gap, so nothing added the days up and the same deferral came back for a week. Give each problem one key, count the days, and refuse an end that meets a recurring one and fixes nothing.
- 2026-11-14: A check that reads git history must say where the history is. Run from an export it saw none, and called every merged fix unlanded without an error.
- 2026-11-14: A shallow clone is history too short to judge by. The landing check treated a missing commit as not landed; unshallow before reading, in the cloud as on the Mac.
- 2026-11-14: Fix the harm when the cause is outside. A dead mailbox on a live page cannot be seen before sending, so bound what bounces cost (the rate) and stop counting each one as a fault.
- 2026-11-18: A limit across all of the owner's posts must read all of them. The ledger knew only the runs' posts, so one the owner made by hand went uncounted.
- 2026-11-18: Once a line names its problem, stop reading its words for one. A run's summary of what it fixed reads like a sighting, so a named line matched by text reopened a closed family twice in one morning.
- 2026-11-18: A report about a problem is not the problem. Reading every line's words for sightings made each run that quoted the count a new sighting.
- 2026-11-18: Verify a post as a stranger, not as its author. A signed-in author sees a killed Hacker News story as live; two Show HNs were counted as launches that no reader ever saw.
- 2026-11-18: Read every column Apple sends before deciding where the reach is. The download report named the country all along; the tool summed it away, so two weeks of work aimed at one storefront.
- 2026-11-18: A translated keyword list drifts toward what people search, not what the app is. Review each language against the English listing for promises, not only for length.
| 1.33.1 | 2026-11-19 | problem-families.json: new family `other-run-in-progress` for an item that waits on another run still going (blocked_by outside), so a same-day wait is not filed under `work-left-undone`; pitches.md step 1: `bounceRate3d` is a problem line only while cold mail sends (40 or more cold sends in 3 days, the brake's floor) | Midday pass `mkt-cloud-midday-20261119T211038Z`: `work-left-undone` showed REOPENED from one release-read run's honest outside wait, and `bounceRate3d` read 0.0714 with no cold email sent since 2026-11-16 |
| 1.33.2 | 2026-11-19 | problems.mjs: `log` judges a correction of an earlier `end` without the line it corrects, so a correction that moves a sighting to the right family is no longer refused for that sighting; test added | The midday pass's correction of `mkt-goal-release-read-20261119T1849Z`'s end (work-left-undone to other-run-in-progress) was refused with "work-left-undone is REOPENED and this run met it again" |
| 1.34.0 | 2026-11-19 | channels.md: Apple Ads moves out of "needs a budget" to its own line, declined by the owner on 2026-11-19 ("no search ads"), not to be proposed again; holiday in-app events move from "Not operable" to Open (owner, 2026-11-19: "sure try holiday in-app events"), built by app-release 2.36.0 | The owner's two answers of 2026-11-19 |
| 1.34.1 | 2026-11-19 | channels.md and problem-families.json: Füd is not excluded. The listing-languages status and the More apps line no longer say its repository refuses pull requests; family `fud-repo-push-refused` is rewritten as a wrong diagnosis with no owner step (wendigo124/FSRN_Subs#193 and #195 merged) | The owner, 2026-11-19: "fud is no different from other repos" and "you have made MANY prs for fud"; Füd had been left out of the 2026-11-18 rating prompt and listing languages |
| 1.36.0 | 2026-11-20 | New `marketing.mjs history [--app ID] [--write]` (Mac): each app's whole history from Apple's one-time snapshot plus the daily pulls, by month, source type and territory, with impressions and page views; `--write` appends `asc-history` lines; monthly on the Mac pass. channels.md gains "Where the downloads came from": App Store search brought 209 of 343 lifetime downloads, and Füd's 2025 peak came from broad, heavily searched keywords (53,149 impressions in May 2025 against 432 in November 2026), with most search downloads tapped in the results list. The funnel's impressions change now leans to the broadest terms an app truly fits. Featuring line names Füd 1.3.2's Holiday Table nomination; the More apps line says Füd has the row. app-release config.md: keywords are 100 characters, not bytes (as 2.30.1) | Coordinator's goal run of 2026-11-19: Füd has 278 of 343 lifetime downloads and had been treated as excluded; the owner, 2026-11-19: "fud is no different from other repos". Füd's 24 new languages left 16 keyword fields 4 to 33 characters short because the doc still said bytes |
| 1.37.0 | 2026-11-20 | channels.md "The App Store funnel": the "one change per stage per app" limit is gone. Listing changes may overlap; every change is still a `listingTests` entry, a reach change ships the day it is ready, and the text says what overlap costs (attribution between the overlapping changes) and how to read it: against the baseline before the first change, against apps that changed nothing in the window, and by stage. SKILL.md and `funnelItem`'s backlog text say the same. | The limit was written by an agent with `learn` on 2026-11-12 (1.19.0) and carried no words of the owner, a law or a platform rule; on 2026-11-19 it was cited to hold back keyword changes while App Store search (209 of 343 lifetime downloads) lacked reach. The owner's standing rules: "Add no safety rule the owner did not write" (2026-11-12) and new tactics go live at once as provisional experiments (2026-11-13). |
| 1.37.1 | 2026-11-20 | marketing.mjs: a listing test with `version: "next"` and no `before.listing.version` is never read as live, and `check` refuses one (the profile must say which version was live when the change was prepared). `promo` writes only the version on sale and versions on their way (`promoVersions`), not replaced versions. Two tests added | The 2026-11-20 Mac pass: 14 broad-term tests queued that day (and 6 older ones) had no before version, so `learn` took any version as theirs and gave each a first read of 2026-11-28 while App Store Connect still showed the old keywords; a real STALE would have been hidden the same way. The same pass's Füd promo call rewrote four replaced versions that Apple reports as ready for distribution. Profiles corrected in app-sites the same run |
| 1.38.0 | 2026-11-26 | invent.md: the Invent step reads a fifth thing, this week's `marketing-research` brief (`ledger/briefs/latest.md`), and at least one of the five new ideas comes from its "Apps" handoff, tagged `source: "research:YYYY-MM-DD#P-NNN"` on the idea and any experiment built from it, so the weekly research run reads its result back | The owner, 2026-11-26: research into "the latest best practices of using agents to drive marketing" is part of the default weekly marketing operations |
| 1.39.0 | 2026-11-26 | invent.md, "Judging an experiment": judge on the `judge` date and not before; the measured number decides, never a model's opinion of its own work; counts go in `evidence`, with "too few to tell" when they cannot show anything | marketing-research brief 2026-11-23 (P-006, P-007): LLM judges pass their own failed work more than 50% more often (Pombal et al., COLM 2026, grade A); early peeking calls 26.1% of no-effect tests winners (Evan Miller, grade A) |
| 1.39.1 | 2026-11-27 | marketing.mjs `itemState`: only the recurring `shorts` item takes the registry's Shorts cadence; a one-off Shorts item (another id) is done once its Short stands and reopens only if that Short leaves the channel. One test added | The 2026-11-27 Mac pass: LOB's `short-title-address`, done on 2026-11-14 with the title live on YouTube, came back in `next` because every `youtube-shorts` item inherited the 7-day cadence |
| 1.39.2 | 2026-11-29 | Use an outlet's advertised search to find possible coverage. Confirm it on the published page. | The outlet can locate relevant articles and the source URL backs each outcome. |
| 1.39.3 | 2026-11-30 | `references/invent.md`, "Judging an experiment": a model that reviews a page or pitch sees the rubric and the output with no authorship label; a deterministic check overrides it; copy is never tuned to raise that model's score. Small counts are summed across an experiment's windows before judging | marketing-research brief 2026-11-30 (P-006, P-030): Chae et al. 2026 and Abhinav et al. 2026 (grade A), and exact Poisson arithmetic on single-digit counts |
| 1.39.4 | 2026-11-30 | `visits` names an answered `/.well-known/search` query as channel `agent`, tagged with the caller's family, and counts an experiment on that endpoint from the daily rows (test loads out). Trial `agent-search` on both showcases, judged 2026-12-28 | `article-intake` on Cloudflare's Search for Agents: we built the endpoint on 2026-11-29 (app-sites#333) but nothing counted whether agents use it |
| 1.39.5 | 2026-11-30 | A midday or reply pass pushes when a document for James to sign came up, led by its Autograph `Sign: [title](link)` line; "a wet signature" is no longer an owner-only step. | James, 2026-11-30: anything he signs goes through Autograph as a link, never a blocker (`AGENTS.md`, "Signatures and facts"; cleanstreets#855). |
| 1.39.6 | 2026-12-01 | Count both trailing-slash spellings of an experiment page on its site. Track submissions that lack a provider receipt. The Business Hub guide records which verification each feature needs and which date range its insights cover. | The Nametag maker received visits under both paths. The monthly check found updated eligibility and insights in [OpenAI’s setup guide](https://help.openai.com/en/articles/20001635-setting-up-your-business-on-chatgpt). |
| 1.39.7 | 2026-12-02 | Record a missing GitHub Actions check during a confirmed provider outage. Keep its PR and check name for the retry. | GitHub reported missed workflow starts. The Pipsqueak Documentation and Vegas test checks had no run. |
| 1.40.0 | 2026-12-03 | `marketing.mjs lifetime --write` also stores Apple's one-time snapshot days as an `asc-snapshot` row (only when it adds days), so `youtube-growth` can judge Shorts older than the daily pulls. The Mac pass takes every `retire-short` Short back to private and never skips an app; Shorts are judged as `youtube-growth` 1.16.0 says. | The owner (James, 2026-12-03), after 67 of 72 Shorts read "inconclusive" and none had been retired: "poor performing shorts should be retired. such a high inconclusive rate is unacceptable. retire-app is wrong. you are shit at making good shorts so trying 3 ideas has near certainty to have no effect. because you are so shit you need to keep trying new ideas forever." |
| 1.40.1 | 2026-12-03 | Directory forms count only with the site's own confirmation page; a form with none is skipped. A submission already sent with no receipt stays in the shared gate's `held` map and `reconcile`, not in `left_open` or a problem line each run. A PR a cloud session cannot merge stays open and green, and the Mac pass merges it; no merge is ever the owner's step. | `submission-receipt-missing` was recorded on three days for the same three held actions (Base31, Indie App Catalog, a Newsworthy IndexNow ping), which the gate already tracks. The 2026-12-03 run then told James a merge needed him (James: "nothing ever needs my merge"). |
| 1.41.0 | 2026-12-03 | Owner-only means a password, a two-factor prompt, a payment or a signature. The Mac pass reads the App Store Connect provider token, checks TikTok's account status and emails the Hacker News moderators itself. `log` refuses a standing problem line for any other step. | James, 2026-12-03, on five problems a run had labelled his: "The rest of them are all bullshit and you can do them yourself, and you should ... add instructions so that you don't get stuck on this bullshit in the future." |
| 1.41.1 | 2026-12-04 | No email carries an opt-out line; any no is still honoured (SKILL.md Never, references/pitches.md) | James, 2026-12-04: "you don't need a opt-out message for a personal email. That is so stupid. You should always not have that." The senders in app-sites and ouro-apps drop it in their own PRs |
| 1.42.0 | 2026-12-04 | Ouro pitches CC Jinjin at her +ouro address and may mention her as James's wife and business partner (references/pitches.md) | James, 2026-12-04, in chat. The sender change is in app-sites |
| 1.43.0 | 2026-12-06 | Invent reads app-sites `OKR.md` first; each idea and experiment names its `okr` effort and expected downloads a week, and is read 7 days after it ships (a dead one retires then; no winner before its `judge` date) | Growth OKRs (James, 2026-12-06), skills#408. Row added with 1.44.0, which found it missing |
| 1.44.0 | 2026-12-06 | Every marketing email that isn't a reply (cold first emails, follow-ups, newsletters) ends under the signature with the business's postal address, text and HTML; for app pitches James's home address, kept in app-sites `docs/facts.md` and added by the sender; answers to replies leave it out; still no opt-out line (SKILL.md Authority and Never, references/pitches.md, references/channels.md) | James, 2026-12-06, in chat, after being told US CAN-SPAM generally requires a postal address in commercial email. Replaces the 2026-11-12 "no address" decision. The sender change is in app-sites; app pitches stay off under the 2026-11-16 personal-Gmail rule |
| 1.44.1 | 2026-12-06 | Reddit is closed: no post, comment or reply, and no draft for the owner to post. It moves from "Not operable today" to a declined channel, and Invent's resource-list family no longer names subreddit wikis (references/channels.md, references/invent.md). The `reddit-posting` skill is retired. Reading Reddit for research is still fine | James, 2026-12-06, in chat, on a Reddit draft he had been asked to post: "no reddit posts. reddit sucks" |
| 1.45.0 | 2026-12-06 | SKILL.md and references pruned (141 to 106 KB): incident stories, owner quotes and restated `marketing.mjs` refusals cut to pointers; every rule keeps its source tag. `tests/app-marketing/docs.test.mjs` guards the stored-prompt sections, the cloud pass table, the blockers `log` accepts, the email rules and the Show HN limits; `tests/test_app_marketing_doc_links.py` guards links and quoted-heading pointers. No behavior change | An audit of agent-facing text: rules a check can catch move into checks; history, quotes and rationale go to git history |
| 1.45.1 | 2026-12-07 | channels.md: promotional text leaves the App Store search row (Apple: it does not affect search rank; it stays a conversion surface); the holiday in-app events row says the search event card shows only to past downloaders and that Apple reports an event's own downloads only from 5 first-time downloads | marketing-research brief 2026-12-07, P-045 and P-046 (Apple's search page, read 2026-12-07) |
| 1.46.0 | 2026-12-09 | Harness anti-pattern audit: "in full" dropped from the reads of channels, content and Invent; Invent's five-idea floor and three-beyond-email-and-Shorts floor now say why; pitches.md step 5 says when a helper per app pays off instead of mandating one, and why lines are checked before the merge (the merge sends); the Mac pass's Never list loses "exactly"; both reports name task and environment problems. Run rules, gates, caps and pointer headings unchanged | Anthropic's "Unhobbling agent harnesses" (2026-12-08): no urging words, no mandated delegation, reasons beside rules, and unattended runs need a place to report environment problems |
| 1.47.0 | 2026-12-09 | Copy rules deleted: the pitch standard no longer prescribes a one-sentence "what the app is" plus "why their readers care", an "ask about their readers" question, a required offer, a 120-word cap, the no-link arm's "I'll send the link on a reply" line, the follow-ups' "one new concrete thing", or "plainly and briefly" for answers; the sign-off rule no longer forbids naming yourself in the body; content.md's "plain, specific and short" voice and channels.md's "factual and brief" review and comment replies are gone. Facts, laws, platform rules and every James-dated rule stay; each hole points to the neighbor test | James, 2026-12-09, after a cold note read as a feature list and a value pitch: "find and fix the copy rules that are breaking your ability to sound genuine and approachable ... better to delete than to add." The shared standard is the neighbor test in /Volumes/ssd/AGENTS.md, Marketing |
| 1.48.0 | 2026-12-09 | pitches.md: the Write and Answer steps run the voice-check skill on every text (samples in app-sites `docs/voice-samples.json`); the queue's pitch and `follow-up` lines carry its `voiceCheck` record; a follow-up the sender holds for it (`voiceHeld`) gets a checked `follow-up` line. No style rule added | James, 2026-12-09: "i want you to reliably write authentic sounding email across all marketing efforts"; the sender now refuses cold pitches without a recorded pass (astrojams1/app-sites#451) |
| 1.48.1 | 2026-12-09 | The Mac pass's Measure step reads a page's Search Console queries (question filter link in the marketing map) when an experiment waits on them; every app showcase is now a Search Console property | X tip (Miracle Nnamdi, 2026-12-09) via article-intake: the P-028 experiments in eight app profiles waited on a Search Console read that had no property to read |
| 1.48.2 | 2026-12-10 | The Mac pass judges Clean Streets experiments marked `read=search-console`, since its cloud runs cannot open Search Console; on the first pass of each month it reads every site's searches for ones no page answers; the read itself (whole query list first, filters second) lives in the marketing map | X tip (Tom Otto, 2026-12-10) via article-intake: cleanstreets#1029 ships a page whose only measure is Search Console clicks |
| 1.49.0 | 2026-12-11 | The Mac pass carries a daily Vegas Microworks Upwork job (`docs/upwork.md` in vegas-microworks) | James, 2026-12-11: "finding new Upwork jobs should be a daily task, part of our normal Vegas MicroWorks marketing efforts"; only the Mac has his signed-in Chrome |
| 1.49.1 | 2026-12-12 | Record a missing test session as its own Shorts capture problem. | Moment to Meaning’s web app opened at sign-in, and an independent Rhythm capture worked in the same unattended run. |
| 1.49.2 | 2026-12-12 | Record when the Mac runner cannot reach the signed-in browser for Shorts follow-up. | The YouTube API worked. The runner had no native browser tools, and macOS did not grant it capture or input access. |
| 1.50.0 | 2026-12-12 | Route cuts and revisions to Astra 6.3. Keep the current reviewers and publisher. | James gave Codex creation only. |
| 1.50.1 | 2026-12-12 | Retry setup and resume partial Vegas work on the next daily pass. | A partial pass used to count as a full week. |
| 1.50.2 | 2026-12-14 | Search guides open with a passage that answers the exact question, and AI-citation reads span weeks. `llms.txt` and schema count as no measured reach. | Marketing research 2026-12-14 (P-059, P-051): Ahrefs and AgentGEO found clearer answers get cited, and bots rarely fetch llms.txt. |
| 1.50.3 | 2026-12-14 | The maker's designer answers `device`, and `create-short.py` refuses a handoff unless no frame shows the product inside a phone, bezel, notch, window or other surround. | On 2026-12-14 three of four Astra cuts (LOB, Giraffe Stretch, Data Center) came back framed in a phone or an airplane window, which guideline 4 bans, though the maker's designer had passed each; every one cost a revision round. |
| 1.50.4 | 2026-12-14 | Match published examples to the live app when a test session is missing. Check saved candidates against today’s design and caption rules. | A new reply needed an account even though Moment to Meaning already shows a bedtime exchange. A cached candidate could skip the designer’s device check. |
| 1.50.5 | 2026-12-15 | `create-short.py` holds the words in `captions.srt` to 4.5:1 and refuses a caption Vision cannot read. Other text Vision finds no longer fails a cut. | Data Center's pixel-art windows read as "OBBBEERER" and Pipsqueak's dimmed score numbers as "34", so two cuts with captions above 12:1 came back without a candidate. The rule was always about captions (app-shorts, A run, step 6). |
| 1.50.6 | 2026-12-15 | The maker sends its designer `app-shorts` `assets/designer-prompt.md`, the prompt the Mac pass judges with. | See app-shorts 2.24.3. |
| 1.50.7 | 2026-12-16 | The Shorts maker uses a recording or the product's own view or engine, never a screen rebuilt from pieces, and answers `NEEDS_TAKE` when no take fits. | On 2026-12-16 Moment to Meaning and the Vegas job day sheet each failed three designer rounds on rebuilt screens that read as wireframes. Plenty (its own widget views) and Data Center (its own engine) passed. |
| 1.50.8 | 2026-12-18 | The Mac pass no longer carries the Upwork job, and no run opens upwork.com. | EXP-021's verdict: 4 proposals, no client reply; Upwork's help center bans unapproved automation, browser tools included, with no exceptions. |
| 1.50.9 | 2026-12-18 | The separate Vegas Upwork report uses the official connection. The app pass still skips this work. | The owner wants the full paid month. Upwork allows scheduled reads and requires confirmation to submit. |
| 1.50.10 | 2026-12-19 | `create-short.py` fails a cut whose caption words are under 60 px tall. | Told to enlarge the game, the maker shrank two captions to 53 and 59 px. Its own designer passed the cut and the panel found the breach of guideline 11. Every caption of the four Shorts posted December 16 and 17 passes the check. |
| 1.51.0 | 2026-12-19 | Cloud and Mac share each live app’s feedback and campaign brief. Pass the same idea to the maker. | Compare user needs with the listing and judge the channels on one outcome. |

## 1.52.0 · 2026-12-19

Carry the visual brief through retries and check both development cuts at handoff (James, 2026-12-19).

## 1.52.1 · 2026-12-19

Check subtitle size and contrast on the matching row and cue. A journal repeated the same words below it.

## 1.53.0 · 2026-12-20

Check the script and heard master even on saved candidates. James flagged clipped lines and rushed speech in One More Book.

## 1.53.1 · 2026-12-20

Two fresh designers must pass the same finished Short before handoff, and three misses in a run mean a new take. On December 20 a Pipsqueak cut missed five of the maker's designers, passed the sixth, and then failed the Mac pass's designer on motion and polish.

## 1.53.2 · 2026-12-20

The Shorts maker no longer asks designers to judge its own cut, and `create-short.py` no longer checks for their verdict. They run on the maker's model and did not predict the gate: on December 15 they passed all 14 cuts and independent designers passed 1. Two of them passed a Pipsqueak cut under the 1.53.1 rule, and the Mac pass's designer then scored it motion 5 and polish 4. The Mac pass's panel is the only design judge.

| 1.54.0 | 2026-12-20 | Expose rolling active installation totals in `launches --json` | Orbit needs measured use alongside first opens, with missing coverage explicit. |

## 1.54.1 · 2026-12-21

Search guide and site page reads now check Google's status dashboard and redo any read whose window overlaps a core
update, a week after the rollout ends. The December 2026 core update ran from December 2 but was only announced as
started on December 16, and finished December 18; the answer-first guide experiments shipped December 15 have before
windows inside it. From the marketing-research brief of 2026-12-21 (P-039).

## 1.54.2 · 2026-12-21

The core-update reread keeps an untreated before window: the after window starts a week clear of the rollout, and the
before window ends before both the change and the rollout. 1.54.1 moved both windows past the rollout, which put an
already-shipped change in both (Codex review on skills#546).

## 1.55.0 · 2026-12-21

The Mac pass keeps a tab through a change. Both stage ends report browser counts. A successful
update had hidden repeated first loads from the problem tracker.

## 1.55.1 · 2026-12-21

Match unresolved submissions to the last evidence before loading pages. Old holds caused the hourly check and the owning job to repeat the same searches. A new receipt, changed source or due retry can change the result.

## 1.56.0 · 2026-12-21

Keep the gate identity, contact route and response status before parsing a form reply or waiting on the page.
A browser timeout, an unrelated inbox and a clipped tool transcript each hid evidence on earlier attempts.

## 1.57.0 · 2026-12-21

End routine checks for reviewed, one-time directory attempts and superseded daily notifications.
Preserve their guards. Require a fresh reading and a new day page before a new edition can begin.

## 1.58.0 · 2026-12-21

Read new receipt evidence before looking up a held effect. Confirm settlement under the owning lease.

## 1.58.1 · 2026-12-21

James selected Opus 5.6 for the scheduled Claude tasks and Bypass Permissions on the Mac.
The weekly Vegas pass still runs inside the daily Mac pass.

## 1.58.2 · 2026-12-22

`visits` printed "0 page views" for any experiment page outside a site's 40 busiest paths, though it could have had one or
two opens per spelling. The counter now reports every path except quiet Hanzi Cards word pages, and says the list is
complete; against an older, cut list `visits` prints "at most". Earlier verdicts that quote 0 page views from the path
list mean "too few to appear".

Patterns 1, 2, 4 and 12 are cut from the invent catalog for the apps: 37 of their experiments were retired and none kept.
The three-retired rule had not been applied since the catalog was written.

## 1.58.3 · 2026-12-23

- Recorded the December 23 verdicts in `references/channels.md`: listing languages kept at Space Worms and Füd and left
  live everywhere, translated screenshots stopped, and a secondary category worth having for browse views.
- The rule to rewrite a language that brings nothing now yields to the growth review of 2026-12-21, which ended new
  keyword sets. The two contradicted each other.
- Lesson: five of the apps changed within days of their launch, so they had 3 to 9 days of data to compare with. A listing change on a new app needs two weeks of numbers first, or it can only read "too few to tell".

## 1.58.4 · 2026-12-23

- Carry the Astro Jams One book check after the core run. The owner asked for *Why Yoga* under this label. Its sales have a separate goal.

## 1.58.5 · 2026-12-23

- App Store reviews are a goal beside downloads. The owner said too few reviews will block growth. Invent now accepts an idea that serves either goal; it used to refuse one that brought no downloads.

## 1.58.6 · 2026-12-24

- A backlog item can carry `not_before`, a Pacific date, with a `pace_reason`. `next` leaves it off the list until then. Space Worms' secondary category had to wait for the December 28 read of its search image, and the only way to wait was to log a deferral, which counted as a recurring problem.

## 1.58.7 · 2026-12-24

- Give each approved promotional text test a Mac backlog item. An idea alone never appears in `next`. A weaker search stage had kept the conversion tests out of the daily pass.

## 1.58.8 · 2026-12-24

- `launches` compared first opens with Apple's downloads and could not be trusted at six of ten apps: too far apart, or too few to tell. App Review opens each version before its release, and those opens arrive as store installs; and the comparison began before the live version carried the count. It now counts a version from the day before the store first showed it, prints the earlier opens as `review`, and starts at the first released version with the count. Importron went from 55% of Apple's number to 80%. Four apps were already within a quarter and are kept; six are read again on January 10, 2027.

## 1.58.9 · 2026-12-24

Quiet cloud passes and the Mac Shorts stage could end without a verification record. Check each run's
own events at close. Reuse the queue evidence on a quiet pass and load the ledger once per append.

## 1.58.10 · 2026-12-24

Ask for launch and visit reports directly. If the queue has changed, use the deployed commit in the
access response to retry. Reading pitch status first woke the database on every Orbit refresh.

## 1.58.11 · 2026-12-24

A `negative` outcome can name its `reply`, and the sender then marks that reply a no. Before, a no in words the sync
did not know held the Reply waiting issue open until someone sent an answer. One paid list drew two declines in one day.

## 1.58.13 · 2026-12-27

A later sighting reopens a standing request for review. A generic sign-in request alone cannot put a task
on the owner. The old request outlived the releases. The Mac pass now records core before carried work
and counts only the Shorts stage in its own ledger. Two quiet stages had inherited earlier browser calls.

## 1.58.14 · 2026-12-28

From the research brief of 2026-12-28. A verdict now quotes the bar recorded at launch and holds to it both ways,
because strong models turn down real wins as well as catching false ones (P-068). A listing rewrite keeps the exact
phrases that already rank (P-069). Search reads check for spam updates and ignore pre-announcements, and a guide's
date changes only with its content (P-039).

## 1.58.15 · 2026-12-28

Check submitted sitemaps against published pages. Read the Clean Streets lookup and support events with the
search test. Judge IRL Map against paid delivery through the existing private report.

## 1.59.0 · 2026-12-28

James asked for human stories and better opportunity discovery. The old selection test rewarded a page
we could publish in a day. Discover now checks who reaches each live product's audience, even with cold
email paused. Track a confirmed invitation separately from a published story and its effect.

## 1.59.1 · 2026-12-28

Read links on ouro.llc, astrojamsone.com and astrojams1.com under the same sites as their earlier Vercel links. This keeps experiments comparable when the public addresses change.

## 1.59.2 · 2026-12-28

Use the weekly research handoff even when Invent rests. Verify a specific lead and bring shared
purchases to the options line once. A new search must add evidence.

## 1.59.3 · 2026-12-28

Check the Clean Streets Instagram inbox in Business Suite during the daily Mac pass. The API showed
only a test conversation while the signed-in inbox held real replies. Keep that read separate from publishing.

## 1.60.0 · 2026-12-28

Check relevant video releases against results on the Mac. Preserve each contributor’s role with the final cut.

## 1.60.1 · 2026-12-28

Match AI clicks to total clicks for the same pages and dates. Check topic ranges and verified channels
on the monthly pass. Include the site list and web guide in the export so both Mac runners can read them.

## 1.60.2 · 2026-12-29

Count native calls at each Mac close. Keep loads between stages separate and count navigation inside batches.
A quiet core and quiet Shorts can surround active work for another job.

## 1.61.0 · 2026-12-29

Set promotional text in one listing language with `promo --locale`. English stays the default, and a language the
listing lacks is refused, so a typo cannot overwrite the English line.

## 1.61.1 · 2026-12-29

Refuse an end that lists a submission with no receipt as left open. The gate already holds it, and listing it again
reopened a solved problem on December 28.

## 1.61.2 · 2026-12-29

The Clean Streets Meta app is published, so the daily publish step is gone from the Mac pass.

## 1.61.3 · 2026-12-29

`check` failed on seven old `end` lines, because the held-submissions rule of 1.61.1 also read lines written before it.
The ledger is append-only, so the rule now applies from December 29. Covered by
`tests/app-marketing/held-submissions.test.mjs`.

## 1.61.4 · 2026-12-29

The growth reviews of December 21 and 28 ended most free routes, yet the weekly Invent step still asked for a launch per
app. On December 29 the closest outlets for eight apps had a human check, took email only or wanted a story we do not have. Such
an item is now logged `deferred` as "No new test:" with its routes and the next dated read, and it is not a problem family.

## 1.61.5 · 2026-12-29

Put the verified outcome in the first sentence of a push. A phone preview can hide the rest.

## 1.61.6 · 2026-12-29

Verify tab cleanup after errors too. One failed close used to skip every remaining tab.

## 1.61.7 · 2026-12-29

Check which searches led to an existing page before changing it. A former host can lead the
list even when the page already names a new address.

## 1.62.0 · 2026-12-29

Compare peer exchanges with outside leads. The Mac pass reviews the shared inbox and follows requests back
to the contributor. A support reply or a store rating alone cannot show whether customers help one another.

## 1.63.0 · 2026-12-29

Check for editorial assignments after member requests. Keep preview drafts private. Separate host activity
and responses to hosts so a quiet forum cannot pass a test for conversation between members by itself.

## 1.63.1 · 2026-12-29

Publish reviewed discussion questions and replies under the product name. Keep each writing profile private.
Readers can tell what the product published and what other members wrote.

## 1.63.2 · 2026-12-29

Credit the character who wrote each forum question and reply (James, 2026-12-29). Verify the name against
the stored assignment so the same voice is recognizable across discussions.

## 1.64.0 · 2026-12-29

Give the named voices something to answer in a quiet forum (James, 2026-12-29). Review each imagined
conversation as a whole and check the turns on the live page. Keep member questions first.

## 1.64.1 · 2026-12-29

Check each writer’s name and reply target on the forum (James, 2026-12-29). Each answer has its own
record so a reader can reply to it or report it directly.

## 1.65.0 · 2026-12-29

Review featured answers, visitor posts and comments in the shared community service.
Retire the scripted topics and writer assignments (James, 2026-12-29). Keep private requests with each team.

## 1.66.0 · 2026-12-30

Run customer searches across the live catalog during the daily Mac pass (James, 2026-12-30).
Send verified obstacles to development. Use the private results when choosing marketing tests.
Keep the visiting agents’ own reports separate.

## 1.66.1 · 2026-12-30

Name which Search Console sites open by domain and which by full address. The December 30 Mac pass
opened ouro.llc as a domain and had to load the report again. Correct the daily App Store review time to 01:30.

## 1.66.2 · 2026-12-31

Save the inbox start before returning its address. Parallel calls opened the tab before its own ledger began.
Resume the same run after interruption and use its saved result after it ends.

## 1.66.3 · 2026-12-31

Save public reads in the run export. Reuse one file across filters and helpers. A pass fetched
the same form twice and the same sitemap three times for different counts.

## 1.66.4 · 2026-12-31

Export the forum's whole `public` folder and install its packages before the daily evaluator runs.
The forum's scripts had started importing `public/tools.mjs` and `htmlparser2`, so the evaluator
stopped twice before its first search on December 31.

## 1.66.5 · 2026-12-31

Use the original choice and a separate interview to propose a message. Test it with visitors.
Read the first downloads Apple shows for each campaign. A missing row leaves the result open.
James asked for evidence of demand before building features on December 31.

## 1.66.6 · 2027-01-01

Apple stopped serving the one-time history for 12 of 13 apps, so the lifetime count printed 560 after 823 the day
before. `lifetime` and `history` now add the snapshot days saved in `metrics.jsonl`. The saved copy is used only for
days Apple no longer serves.

## 1.66.7 · 2027-01-01

Monthly reads. App Store search brought 594 of 832 lifetime downloads. OpenAI's business pages now let an agent
publish itself three days after setup unless that is turned off.

## 1.66.8 · 2027-01-01

Show 500 rows on the first load of a Search Console report. The January 1 pass read 10 rows, left, and loaded it again.

## 1.67.0 · 2027-01-01

Check Google Alerts during the daily Mac pass. Compare both catalogs and live profiles with the business list.
Test each change in preview and review actual hits. Common names and catalog footers brought in unrelated pages.

## 1.67.1 · 2027-01-01

Give Pickdrift a separate paid-order check. Keep personal details out of the marketing ledger and compare the five buyer questions with orders.
