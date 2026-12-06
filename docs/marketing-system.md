# The marketing system map

One page that shows how all of our marketing fits together: every business, every skill, every scheduled run, every
engine (Claude, Codex and any agent added later), and where each record lives. Read it before you change any part of marketing. Then
change it in the same pull request as your change.

The owner's words (James, 2026-11-26): the marketing system "is being evolved incredibly rapidly", so "anytime that we
make a change to our marketing system ... it updates the map so that agents can work on our marketing efforts more
efficiently", for agents in both Claude and Codex.

This repository is public. Names, schedules, files and how the parts connect go here. Trigger IDs, tokens, receipts,
recipients and business numbers stay private: on the Mac in `/Volumes/ssd/projects/skills/marketing-orchestration/`
(its `README.md`), and in each business's own repository.

## Keep this map true

- **Read it first.** Before you add, change, pause or remove anything in marketing, read this page and the
  [Changes](#changes) of the last two weeks. Claude and Codex both change the system. This page is how each one learns
  what the other did.
- **Update it in the same PR.** Any change to what runs, when, on which engine, from which file, with which register,
  sender or rule, updates the matching row here and adds a line to [Changes](#changes). A change in another repository
  needs a PR here too. Name that PR in your own PR.
- **What counts as a change to the marketing system:** a marketing skill's steps, references or scripts; a routine,
  Mac task or Codex job (added, removed, rescheduled, paused, prompt changed); a coordination group or the gate
  helpers; a sender, mailbox rule or channel opened or closed; an experiment register's place or shape; a new business.
- **Not a change:** a run's normal output. Ledger rows, briefs, experiments, ideas, sends and posts are records. The
  weekly research brief is a record. A skill change it makes is a change.
- **Check it.** `python3 tests/test_marketing_map.py` fails when a marketing skill here is missing from the map, or
  when your branch changes marketing files here and leaves the map alone.
- **Fix it when it's wrong.** A run that finds this page out of date fixes it in that run, the same way as any other
  wrong fact (run rules: "Fix what you find").

## The businesses

| Business | Audience | Skill (entry point) | Ideas and experiments | Mail |
|---|---|---|---|---|
| Apps: every released app on the Ouro and personal teams | People who download small apps | `app-marketing` in this repository (`skills/app-marketing/SKILL.md`). State in `astrojams1/app-sites` `marketing/` | `marketing/apps/<id>.json` in app-sites | Pitch emails through `/api/pitches` on the astrojams site. Every Ouro pitch email (first, follow-ups, answers) CCs Jinjin, James's wife and business partner, at her +ouro address; her messages are never counted as replies. |
| Vegas Microworks | Las Vegas small businesses | `astrojams1/vegas-microworks` `docs/outreach.md` (daily) and `docs/marketing.md` (weekly). Weekly page counts combine each path with and without its final slash. | `docs/experiments.md` | The site's `/api/outreach` sends from the personal Gmail under its gate. It blocks cold first emails and follow-ups for `their-checkup`. Replies to businesses that wrote first and the free local repair campaign follow their existing rules. |
| Money coaching | 18 to 29 year olds in Las Vegas | `astrojams1/money-coaching` `skills/lead-gen/SKILL.md` | `content/growth/experiments.json` | The site's `/api/outreach` answers incoming mail from the personal Gmail. New contact-form submissions, first emails to named staff and new Money Coaching Shorts were retired on 2026-11-27. |
| Clean Streets | Patrons, contracts and grants in San Francisco | `astrojams1/cleanstreets` `.claude/skills/` (`patreon-growth`, `inbox-processor`, `field-updates`, `site-refresh`, `skill-improver`, with shared rules in `README.md`) | `idea:` and `experiment:` lines in `.claude/skills/patreon-growth/LEDGER.md`. `scripts/ledger.py arms --skill patreon-growth --on YYYY-MM-DD` counts recorded human replies through the Pacific review date. | Clean Streets Gmail only. Patreon growth verifies the `Claude` label on each sent message, including replies. |
| Pipsqueak | Parents and caregivers, and school speech-language pathologists | The app-marketing Mac pass handles the App Store and parent Shorts. The school campaign follows `astrojams1/pipsqueak` `docs/go-to-market.md`. | `marketing/apps/pipsqueak.json` in app-sites for the app. `marketing/gtm/experiments.json` in Pipsqueak for schools. | School mail goes through `website/api/outreach.js` from the personal Gmail. Its workflow runs every half hour on school days. The sender rejects mail that mentions AI. The app’s copy rules allow a disclosure where Pip’s voice plays. |

Every business judges each new tactic as a provisional experiment, kept only if it works (James, 2026-11-13). Mailbox
rules for the personal Gmail are in `/Volumes/ssd/AGENTS.md`, "Which account sends email".

## Shared skills and parts

| Part | Where | What it does for marketing |
|---|---|---|
| `marketing-research` | `skills/marketing-research/` | Weekly research arm: grades case studies, papers and talks on agents in marketing, writes `ledger/briefs/latest.md`, hands every business ideas tagged `research:` and reads results back. Both local skill copies carry the [practice register](../skills/marketing-research/ledger/practices.md). |
| `article-intake` | `skills/article-intake/` | Judges an article the owner shares. A marketing idea becomes a business trial or a row in the research arm's practices register, and its changes update this map |
| `app-shorts`, `youtube-shorts`, `youtube-growth` | `skills/` | Make, frame, post and judge YouTube Shorts for apps and businesses. Every Short gets a verdict at 72 hours; a weak (under 500 views) or no-effect one goes back to private, and a format with 3 failed Shorts in a row is retired. No app is ever retired from Shorts. Uploads from an app-sites worktree read its app profiles with `--profiles DIR`. The address check also covers web products before their first series. The Mac registry holds episode measurements. The [experiment register](../skills/app-shorts/ledger/experiments.md) records trial results and the 72-hour and seven-day reads for new Shorts, including Giraffe Stretch’s quiet table, Nametag’s school night and LOB’s defensive move. The [Shorts guidelines](../skills/app-shorts/references/guidelines.md) record which rules the trials support. TikTok uses the post’s own-brand disclosure for our promotions and its AI label for realistic generated scenes. |
| `app-release`, `ouro-website`, `astrojams-website` | `skills/` | Marketing prepares store listing text and `app-release` submits it. Each app site's catalog can use `unlistedGuides` to omit selected articles from app-page recommendations, related links, search catalogs and sitemaps. |
| `vegas-microworks-marketing` | `skills/vegas-microworks-marketing/` | Starts Vegas's weekly pass from a fresh worktree (carried by the Mac pass) |
| `warm-lead-followup` | `skills/warm-lead-followup/` | Email follow-up for warm app leads; its Pipsqueak profile is inactive |
| `reddit-posting` | `skills/reddit-posting/` | Owner-approved Reddit posts and replies |
| LinkedIn (closed) | none | No business, skill, routine or engine ever posts, comments, reposts, shares or schedules anything on LinkedIn, on James's profile or any page (James, 2026-12-03; AGENTS.md "Never post on LinkedIn"). Reading it for research is allowed. |
| ChatGPT Business Hub | `skills/app-marketing/references/chatgpt-business-hub.md` | Profile claims, feature verification and the date range for insights. Check OpenAI’s guide on the first marketing run of each month |
| The gate | `bin/marketing_gate.py`, `bin/marketing_mcp.py`; protocol in [marketing-schedules.md](marketing-schedules.md) | Version 5: one lane per job, so independent jobs never wait for each other and two engines never hold the same job. The newest occurrence of a job supersedes an idle older one and inherits its checkpoint. Every engine registers each outward action. An uncertain action holds only its own object. Engines are plain names, and each job's primary engine and head start are stored in its group. |
| The shared worker | `bin/marketing_worker.py`, `bin/marketing_due.py`, `bin/marketing_pacing.py`; install on the Mac in `marketing-orchestration/` | Runs due marketing work on Codex by default, or on any agent CLI with `--engine NAME --agent-command`, when the primary has not started it. On Codex it also runs extra work paced by the weekly allowance. |

## What runs, and when

All times Pacific. Claude cloud routines read their skill from the repository's main branch, so a merged skill change
reaches the next run. The gate helpers are pinned to one commit in each gated routine's prompt; changing them needs
the re-pin procedure in the private `marketing-orchestration/README.md`.

| Run | Engine | When | Group and job | Reads |
|---|---|---|---|---|
| App marketing (daily) | Claude cloud, then Codex | 07:10 full, 13:10 midday, 17:10 reply; also on new app-sites issues | `app-marketing` / `app-marketing-cloud` | `skills/app-marketing/SKILL.md`, "A run" |
| App marketing Mac pass | Mac (Claude Desktop), then Codex | Daily 05:30. Carries Shorts, Show HN and the Vegas weekly pass (Wednesdays) | `app-marketing` / `app-marketing-mac` | [Mac pass](../skills/app-marketing/references/mac-pass.md) and [provider check register](../skills/app-marketing/references/problem-families.json) |
| Vegas Microworks outreach (daily) | Claude cloud, then Codex | Weekdays 04:55, 12:55, 16:55; also on new issues | `vegas-microworks` / `vegas-microworks-outreach` | `docs/outreach.md`, "Each daily run"; every pass works bid mail (`rfp_inbox`, `docs/rfps.md` "Bid mail") |
| Money coaching lead gen (daily) | Claude cloud, then Codex | 04:40, 12:40, 16:40; also on new issues | `money-coaching` / `money-coaching-lead-gen` | `skills/lead-gen/SKILL.md` |
| Clean Streets Patreon growth | Claude cloud, then Codex | Hourly 07:20 to 20:20 (09:20 full, 13:20 midday, 18:20 builds the next day's queue) | `cleanstreets` / `cs-patreon-growth` | `.claude/skills/README.md`, "A routine run" |
| Clean Streets inbox processor | Claude cloud, then Codex | 07:00, 10:00, 13:00, 16:00. Runs in its own lane beside Patreon and field updates. A newer inbox time takes over from an older idle inbox run. | `cleanstreets` / `cs-inbox-processor` | the same |
| Clean Streets field updates | Claude cloud, then Codex | Daily at 10:30 (full), 14:30 and 18:30 (X; goal 900 views a post with engagement from 2026-12-03, each piece passing the bar in `x-reach.md`, no slot filled for its own sake). Each pass starts with a Buffer channel check and reuses it for dry runs and submissions while it is current. | `cleanstreets` / `cs-field-updates` (Tuesday and Friday), `cs-field-updates-other` (all other days) | `.claude/skills/README.md` and `.claude/skills/field-updates/SKILL.md`, “A run” |
| Clean Streets site refresh | Claude cloud, then Codex | 11:40 on the 1st and 15th | `cleanstreets` / `cs-site-refresh` | the same |
| Clean Streets skill improver | See `.claude/skills/README.md` | Weekly | none | `.claude/skills/skill-improver/SKILL.md` |
| Pipsqueak go-to-market (daily) | Claude cloud, then Codex | 06:40 full, 12:40 midday, 16:40 late; also on new issues | `pipsqueak` / `pipsqueak-gtm` | `docs/go-to-market.md`, "Each daily run" |
| Marketing research (weekly) | Claude cloud only | Mondays 03:17 | none: it sends and posts nothing | `skills/marketing-research/SKILL.md`, "A run". A new week reads the open questions from the prior brief. A rerun carries the dated brief forward. |
| Extra work on spare allowance | Codex | When the weekly allowance is ahead of pace | `supplement.*` jobs per group | `marketing-orchestration/weekly-surplus-prompts.json` (private) |
| Marketing handoff recovery | macOS background job using the Codex CLI | Hourly | none | Checks the worker and queues against the latest checkpoint. Opens the recovery procedure for missing evidence, due retries and unresolved handoffs. Writes its reports to the private Mac log. |

"Then Codex" means Claude is the job's primary engine with the first 15 minutes of each occurrence. After that,
Codex or any other registered engine takes it if Claude has not
([marketing-schedules.md](marketing-schedules.md)). Other scheduled tasks are listed in this repository's `AGENTS.md`.

## How the parts feed each other

1. **Research (Monday).** `marketing-research` writes the brief, with at least two ideas for every business, each
   tagged `research:<week>#<practice id>`.
2. **Invent (weekly in each business).** Each business's Invent step reads the brief beside its own numbers, writes
   new ideas (at least one from the brief), builds the best one as a live experiment with a measure, a bar and a
   verdict date.
3. **Verdicts.** On its verdict date each experiment is kept, changed once, or retired, in its own register.
4. **Back to research.** The next research run reads each `research:` item's verdict into `ledger/practices.md`.
5. **Skill changes.** A finding that changes how agents should run becomes a skill change, made by the research run
   here, by a business's own run, or by Clean Streets' `skill-improver`. Each one updates this map.

## Where to read the current state

The map shows the structure. For what is happening today, read these. Commands run from this repository unless named.

| Question | Where |
|---|---|
| What changed lately, and who changed it | [Changes](#changes) below, then each repository's recent merged PRs |
| Who owns each business group right now; what is pending | `python3 bin/marketing_gate.py --repo <business checkout> --group <group> status`; on the Mac, `python3 inspect-queues.py` in `marketing-orchestration/` |
| What is due next on both engines | `python3 bin/marketing_due.py --catalog <private catalog> --plan` (on the Mac) |
| How each app is doing | `node skills/app-marketing/scripts/marketing.mjs learn` in app-sites and `marketing/LEDGER.md` there. Deep experiment pages combine views with and without the trailing slash on the same site |
| Whether agents use the showcases' catalog search | `marketing.mjs visits` in app-sites: channel `agent`, and the `agent-search` experiment lines |
| How agents find a public app, guide or tool on the two showcase sites | Each site advertises a public catalog search and a Markdown catalog. [app-sites#333](https://github.com/astrojams1/app-sites/pull/333) |
| How each business is doing | Its run log: app-sites `marketing/ledger.jsonl`, Vegas `docs/outreach.md` report and `docs/experiments.md`, money coaching `skills/lead-gen/ledger.jsonl`, Clean Streets `python3 scripts/ledger.py due`, Pipsqueak `marketing/gtm/runs.jsonl` |
| How to search a known publisher, recover a blocked page, or verify a submission | [Shared web access guide](web-access.md) and the business's rules for that channel |
| What the field learned this week | `skills/marketing-research/ledger/briefs/latest.md` |
| Each run on the Mac, from either engine | `/Users/astro/Library/Application Support/AgentActivityLedger/events.jsonl` (recent lines only) |

## Changes

Newest first. One line per change: date, engine, what changed, where (PR). Keep the last eight weeks; move older lines
to `docs/marketing-system-history.md` when this list passes about 60 lines.

| Date | Engine | Change | Where |
|---|---|---|---|
| 2026-12-06 | Codex | Registered the LOB defensive movement Short against the November 27 pullback trial. Read downloads December 9 and seven-day views December 13. | [Shorts experiment register](../skills/app-shorts/ledger/experiments.md#the-mac-pass-of-2026-12-06) |
| 2026-12-06 | Codex | Registered the Nametag school-night introduction Short against the holiday badge benchmark. Read downloads December 9 and seven-day views December 13. | [Shorts experiment register](../skills/app-shorts/ledger/experiments.md#the-mac-pass-of-2026-12-06) |
| 2026-12-06 | Codex | Registered the Giraffe Stretch quiet-table Short against the Night ABCs benchmark. Read downloads December 9 and seven-day views December 13. | [Shorts experiment register](../skills/app-shorts/ledger/experiments.md#the-mac-pass-of-2026-12-06) |
| 2026-12-06 | Codex | Registered the Pipsqueak listening-before-reading Short. Read downloads December 9 and seven-day views December 13. | [Shorts experiment register](../skills/app-shorts/ledger/experiments.md#the-mac-pass-of-2026-12-06) |
| 2026-12-06 | Codex | TikTok Shorts use the platform’s own-brand disclosure for our promotions. Realistic generated scenes use its AI label. Studio video IDs and review status are recorded as soon as available. | [App Shorts posting](../skills/app-shorts/references/posting.md#tiktok-cross-post-the-same-run-guidelines-29-to-32) |
| 2026-12-04 | Claude | Ouro email (Pipsqueak outreach and Ouro-site app pitches) CCs Jinjin, James's wife and business partner, at her +ouro address, and may mention her; Pipsqueak replies go to +ouro (an Ouro app). | app-marketing 1.42.0; pipsqueak and app-sites sender PRs |
| 2026-12-04 | Claude | No outreach or pitch email carries an opt-out line (James: "you don't need a opt-out message for a personal email"); any no is still honoured. Also: Pipsqueak cold mail may go to principals and directors, not only SLPs. | app-marketing 1.41.1; [pipsqueak#123](https://github.com/astrojams1/pipsqueak/pull/123), [pipsqueak#122](https://github.com/astrojams1/pipsqueak/pull/122); app-sites, ouro-apps, money-coaching senders |
| 2026-12-04 | Codex | Moved the hourly recovery check to a macOS background job. Reports and checkpoints stay on the Mac without creating Codex chats. | Private `marketing-orchestration/README.md` |
| 2026-12-04 | Claude | Practice P-044 (watching): competitors' long-running ads in the free Meta Ad Library as proof of hooks that sell, from a Virlo how-to. Virlo itself was skipped: every search costs paid credits, and its outlier-against-own-average judging, comment-driven episodes and hook and format research are already covered by `youtube-growth` and the free Volume source. | `skills/marketing-research/ledger/practices.md` |
| 2026-12-04 | Codex | The hourly Mac recovery check now runs in one Codex chat and keeps using its existing checkpoint. | Private `marketing-orchestration/README.md` |
| 2026-12-04 | Claude | Pipsqueak's daily run never drops a warm introduction: an introduced SLP is a `gtm` prospect (status `replied`, notes `WARM INTRO`) with their message in `replies`, so the sender's reply sync follows the thread; each pass answers them and books the call, and after 4 quiet school days sends one warm nudge (two at most). First case: Melissa Bright, introduced by Peter Wong. | [pipsqueak#119](https://github.com/astrojams1/pipsqueak/pull/119) |
| 2026-12-04 | Codex | The app sites now use the same catalog setting to choose which guides appear in recommendations and search. LOB uses it to feature game help and puzzles. | [app-sites#373](https://github.com/astrojams1/app-sites/pull/373) |
| 2026-12-04 | Claude | `marketing-research` source: Volume's free "What's working" page (short-form formats and hook formulas by niche, daily Markdown), read for Family and pets, Food and nutrition and Gaming, graded C to B because it counts only breakout posts. Volume's paid editor and TikTok scheduler were skipped. | this PR |
| 2026-12-03 | Claude | LinkedIn closed for good (James, 2026-12-03: "dont post on linkedin ever"): rule in AGENTS.md and the row above. An audit that day found no agent-made LinkedIn posts to delete; the Buffer sender posts only to X. | this PR |
| 2026-12-03 | Claude | Clean Streets X goal is 900 views a post with engagement (James), not the weekly total. `buffer_post.py views` prints `PERPOST` (baseline median 6, 0 engagements on 43 posts); every piece passes a five-test bar; formats are read weekly against milestones (median 30 by 12-17). | [cleanstreets#904](https://github.com/astrojams1/cleanstreets/pull/904) |
| 2026-12-03 | Claude (cloud run) | Clean Streets X: experiment `x-volume` (a piece every hour) stopped at its second read, Buffer 7-day views 405 against 930, views a post down from about 12 to under 7. The X passes go back to three pieces a pass, nine a day, the fallback the experiment set. | [cleanstreets#903](https://github.com/astrojams1/cleanstreets/pull/903) |
| 2026-12-03 | Claude | `app-shorts` 2.20.0: the script gate loops (judges' notes back to the writer, fresh judges, until it passes) instead of stopping the app's Short for the run; the bar stays | this PR |
| 2026-12-03 | Claude | Owner-only means a password, two-factor, payment or signature (AGENTS.md). `app-marketing` 1.41.0: the Mac pass reads the provider token, checks TikTok and emails the Hacker News moderators; `log` refuses other standing lines | this PR |
| 2026-12-03 | Claude | `app-marketing` 1.40.1: a directory form counts only with the site's own confirmation page; a submission sent without a receipt stays in the shared gate's `held` map and `reconcile`, not in `left_open` or a problem line each run | this PR |
| 2026-12-03 | Claude | `youtube-growth` 1.16.1: days before an app's first download are unknown, not zero downloads, so a Short posted before launch is judged on views, not on pre-launch zeros | this PR |
| 2026-12-03 | Claude | Shorts: every failed Short is retired, and no app is. `youtube-growth` 1.16.0 judges every Short at 72 hours: under 500 views is `weak`, then `lifted` or `no-effect` on downloads; `weak` and `no-effect` Shorts get `retire-short` (back to private). A day Apple leaves out of its reports counts as zero downloads, and `marketing.mjs lifetime --write` stores Apple's history as `asc-snapshot` rows, so 67 of 72 "inconclusive" verdicts become real ones. `retire-app` is gone; formats still retire after 3 failed Shorts. `app-shorts` 2.19.0 and `app-marketing` follow | [skills#378](https://github.com/astrojams1/skills/pull/378) |
| 2026-12-03 | Claude | Vegas Microworks reads bid mail: every pass works portal invitations, addenda and Jinjin's bid asks from the inbox (`rfp_inbox`), answers her in-thread, and says "nothing needs you" only when none is open. NGEM is no longer a registration blocker (James has the supplier account). | [vegas-microworks#204](https://github.com/astrojams1/vegas-microworks/pull/204) |
| 2026-12-02 | Claude | Practice P-043 (watching): short Short hooks that talk to the viewer, from a study of viral TikTok ad scripts against Claude drafts. No skill change: app-shorts hooks are already short and often questions, and the study found these traits do not separate high-view from low-view videos. Its trained script writer and views judge were skipped. | `skills/marketing-research/ledger/practices.md` |
| 2026-12-02 | Codex | The app register tracks missing GitHub Actions checks by PR and head commit during a provider outage. | [Problem register](../skills/app-marketing/references/problem-families.json) |
| 2026-12-02 | Codex | Both skill discovery folders now include the current Mac review steps and Shorts story and design rules. | [Mac pass](../skills/app-marketing/references/mac-pass.md) and [Shorts review](../skills/app-shorts/references/creative.md) |
| 2026-12-02 | Codex | Registered five new Shorts trials for December 9. The Vegas quote tool also has a December 16 decision on completed comparisons and inquiries. | [Shorts experiment register](../skills/app-shorts/ledger/experiments.md#the-mac-pass-of-2026-12-02) |
| 2026-12-02 | Codex | Restored the published P-042 row to both local copies of the marketing research register. | [Practice register](../skills/marketing-research/ledger/practices.md) |
| 2026-12-02 | Codex | The Mac pass can check the address of a live web product before it has a Shorts series. Room Planner’s address returned HTTP 200. | [App Shorts](../skills/app-shorts/SKILL.md) |
| 2026-12-02 | Codex | Added Pipsqueak’s parent campaign to the business map. Its App Store profile and Shorts run with the other apps. The school campaign keeps its own sender and register. | [Pipsqueak launch profile](https://github.com/astrojams1/app-sites/pull/350) |
| 2026-12-02 | Codex | YouTube uploads can use the same app profile and search phrase the maker checked in a worktree. | [YouTube growth](../skills/youtube-growth/SKILL.md) |
| 2026-12-02 | Claude | Shorts get judged gates (James, 2026-12-02, on the Rhythm "Tap to pause the drums" Short). `app-shorts` 2.18.0: a fresh story judge must find each script excellent and a fresh disclaimer counter must find none before any footage; a fresh designer must pass each cut; `record` and `upload` refuse a new Short without both. Sans-serif type only in Shorts. | skills `shorts-story-design` |
| 2026-12-02 | Claude | Shorts sell first (James, 2026-12-02, on the Pipsqueak Short that said "Pip's voice is computer-generated" and ended on "Pipsqueak Ouro"). `app-shorts` 2.17.0: every plan opens with the pitch, the bar scores "Sells" first, the buyer lens says whether they would download; no disclaimers or disclosures in any Short or its text (`cautionProblems`); the ending is the app's own name (`phrase`, `findability`). Pipsqueak discloses Pip's voice only inside the product; its App Store description loses the line at the next version; Importron's profile drops its "say not medical advice" rule and its phrase becomes "Importron". | skills `shorts-sell-first`, pipsqueak `no-voice-disclaimer`, app-sites `shorts-sell-first` |
| 2026-12-02 | Codex | Vegas combines visits to both forms of a page address when measuring weekly traffic and judging experiments. Events retain their own paths and each experiment’s QA exclusion. | [Vegas weekly playbook](https://github.com/astrojams1/vegas-microworks/blob/main/docs/marketing.md) |
| 2026-12-01 | Claude | Clean Streets X posts: "Sounds like a person" (machine tells to avoid, from a study of human against AI tweets) and experiment `x-short`: short, line-broken pieces alternate with long ones, judged 2026-12-09 from the 10:30 `views --split-chars` read. Practice P-042 records it. | [cleanstreets#874](https://github.com/astrojams1/cleanstreets/pull/874) |
| 2026-12-01 | Claude | Pipsqueak never mentions AI in anything an SLP, school or district reads (James, 2026-12-01, after an SLP was put off by the Nov 6 warm-lead email "AI tools and human speech expertise"). Rule in Pipsqueak's `AGENTS.md` and playbook; the outreach sender refuses such emails and the site check fails such pages; the warm-lead Pipsqueak profile and the app Shorts guidance carry the rule. | [pipsqueak#99](https://github.com/astrojams1/pipsqueak/pull/99), `skills/warm-lead-followup/assets/pipsqueak.json`, `skills/app-shorts/references/formats.md` |
| 2026-12-01 | Codex | Updated the Business Hub guide with the verification steps a profile shows, eligibility outside the US and the date range for insights. The app run also records missing submission receipts by provider. | [skills#367](https://github.com/astrojams1/skills/pull/367) |
| 2026-12-01 | Claude (cloud run) | `marketing.mjs visits` counts a deep experiment page with and without its trailing slash as one page, so exact-path verdicts stop undercounting (the Nametag maker showed under both) | [skills#367](https://github.com/astrojams1/skills/pull/367) |
| 2026-12-01 | Claude | Pipsqueak's Outreach workflow calls the sender every half hour instead of hourly: the hourly run fell just inside the hour after its own pair, so the 2-an-hour pace held every other run. Limits unchanged. | [pipsqueak#97](https://github.com/astrojams1/pipsqueak/pull/97) |
| 2026-11-30 | Claude | Money Coaching lead-gen reports a document needing James's signature as a `Sign:` Autograph link, never a For James item or a step only he can do; its AGENTS.md carries the shared Signatures and facts rules. | [money-coaching#222](https://github.com/astrojams1/money-coaching/pull/222) |
| 2026-11-30 | Claude | Signatures reach James as an Autograph link, never a blocker, and facts a run digs up go into `docs/facts.md` (James, 2026-11-30). The "Signatures and facts" block is in this repository's and each business repository's `AGENTS.md`; Vegas Microworks bids needing a signed W-9 or form are now worked, not skipped; app-marketing's midday and reply passes push a `Sign:` line. | [cleanstreets#855](https://github.com/astrojams1/cleanstreets/pull/855), [vegas-microworks#189](https://github.com/astrojams1/vegas-microworks/pull/189), [pipsqueak#95](https://github.com/astrojams1/pipsqueak/pull/95), [app-sites#340](https://github.com/astrojams1/app-sites/pull/340), [#365](https://github.com/astrojams1/skills/pull/365) |
| 2026-11-30 | Claude | The gate can save a claim's token to a private file (`--token-file`). Repeating a claim with that file returns the lease the caller already holds, and every later command reads the file. A run that loses its printed token no longer strands its job for 45 minutes, as happened to the 15:20 Clean Streets Patreon run. | [marketing-schedules.md](marketing-schedules.md) |
| 2026-11-30 | Codex | Consolidated the app Shorts experiment register. It now records the November review outcomes, the December 4 follow-ups and the evidence status of the tested guidelines. | [App Shorts experiment register](../skills/app-shorts/ledger/experiments.md#experiments-that-change-the-guidelines-set-2026-11-13) |
| 2026-11-30 | Codex | Clean Streets growth checks Gmail’s label on each outgoing message ID and backfills missed labels from its ledger. | [cleanstreets#851](https://github.com/astrojams1/cleanstreets/pull/851) |
| 2026-11-30 | Claude | Gate version 5 gives each job its own lane, so a long pass in one job never delays another. The newest occurrence supersedes idle older ones, and its checkpoint carries forward, so no backlog builds. An uncertain action holds only its object. Engine names are open (Claude, Codex, Gemini or any other), with a configurable primary and head start per job, which stays Claude for 15 minutes. The shared worker can drive any agent CLI. | [marketing-schedules.md](marketing-schedules.md) |
| 2026-11-30 | Claude | The shared gate can give one exact occurrence to one engine at the owner's word (`assign`). The other engine cannot take it as fallback, backlog or recovery. Used once, for the Clean Streets 13:00 inbox occurrence that day; every other slot keeps shared coverage. | [skills#358](https://github.com/astrojams1/skills/pull/358) |
| 2026-11-30 | Codex | Added a shared inbox calendar so a long Clean Streets pass or an old inbox slot can hand off at the next live inbox time. Claude and Codex each get a chance to take that exact slot. | [skills#357](https://github.com/astrojams1/skills/pull/357) |
| 2026-11-30 | Codex | Corrected the Clean Streets routine index to include both afternoon X passes. The morning pass covers all field-update outlets. | [cleanstreets#848](https://github.com/astrojams1/cleanstreets/pull/848) |
| 2026-11-30 | Codex | The Vegas Microworks sender enforces the November 27 decision to retire cold first emails and follow-ups for `their-checkup`. The machine outbox skips new drafts for that family. | [vegas-microworks#181](https://github.com/astrojams1/vegas-microworks/pull/181), [vegas-microworks#186](https://github.com/astrojams1/vegas-microworks/pull/186) |
| 2026-11-30 | Codex | Reconciled the Money Coaching row with its sender rules and the November 27 channel decisions. The Mac Shorts pass owns the pending product update in the Shorts registry. | [skills#340](https://github.com/astrojams1/skills/pull/340) |
| 2026-11-30 | Claude | First `article-intake` run (Cloudflare Search for Agents): answered `/.well-known/search` queries on both showcases are counted as channel `agent`; trial `agent-search` on Nametag and Space Worms judged 2026-12-28; practice P-041; `marketing-research` 1.4.0 asks each `Open question:` in the practices register | [app-sites#334](https://github.com/astrojams1/app-sites/pull/334), skills `agent-search-trial` PR |
| 2026-11-30 | Claude | New `article-intake` skill: an article the owner shares is checked against every skill, routine and automation, and applied, trialled, noted in the practices register, or skipped | skills `article-intake` PR |
| 2026-11-30 | Codex | Added version 3 group turns, fixed the lease for repeated checkpoints and let a Mac pass yield at the next scheduled cloud pass during a provider outage. | [skills#351](https://github.com/astrojams1/skills/pull/351) |
| 2026-11-30 | Claude | Research brief, week of 2026-11-30. From its findings: `youtube-growth` 1.15.0 marks a three-strike retirement "too few to tell" with pooled counts when under 18 downloads were expected; `app-marketing` 1.39.3 sums small counts before judging and has a model reviewer grade blind, never as a target. Handed to every business: blind grading, summed counts, Search Console's Generative AI report | [skills#349](https://github.com/astrojams1/skills/pull/349) |
| 2026-11-29 | Codex | The Ouro and astrojams showcases advertise a search endpoint and a Markdown catalog drawn from their public app, guide and tool listings. | [app-sites#333](https://github.com/astrojams1/app-sites/pull/333) |
| 2026-11-29 | Codex | Vegas, Money Coaching, Clean Streets and Pipsqueak use publisher search to locate eligible public source pages and verify the needed facts on those pages. | [vegas-microworks#183](https://github.com/astrojams1/vegas-microworks/pull/183), [money-coaching#211](https://github.com/astrojams1/money-coaching/pull/211), [cleanstreets#834](https://github.com/astrojams1/cleanstreets/pull/834), [pipsqueak#87](https://github.com/astrojams1/pipsqueak/pull/87) |
| 2026-11-29 | Codex | Weekly research and app coverage checks use publisher search when advertised and verify results on the canonical page. | [skills#347](https://github.com/astrojams1/skills/pull/347) |
| 2026-11-29 | Codex | Added a shared guide for blocked pages, partial reads and submissions with unknown outcomes in Vegas Microworks, Money Coaching and Clean Streets. | [skills#346](https://github.com/astrojams1/skills/pull/346) |
| 2026-11-29 | Codex | The hourly handoff check reads the latest checkpoint and groups new worker outcomes. It rechecks every queue and uses a blocker’s evidence until its dependency changes or its retry is due. | [skills#344](https://github.com/astrojams1/skills/pull/344), private `marketing-orchestration/hourly-recovery.md` |
| 2026-11-29 | Codex | Claude Code’s weekly research now opens the prior brief at its questions and reuses sources already read in the same run. | [skills#344](https://github.com/astrojams1/skills/pull/344) |
| 2026-11-27 | Codex | Clean Streets field updates now reuse the live channel check within each pass. This removes repeated Buffer lookups and keeps the budget for hourly X posts in line with the API calls the sender makes. | [skills#343](https://github.com/astrojams1/skills/pull/343) |
| 2026-11-27 | Codex | Clean Streets counts recorded human answers through the Pacific review date when comparing outreach. Price questions count as positive responses. | [cleanstreets#829](https://github.com/astrojams1/cleanstreets/pull/829) |
| 2026-11-27 | Claude | Money Coaching retired contact forms, first emails to named staff, and new Shorts after reviewing the three experiments. | [money-coaching#208](https://github.com/astrojams1/money-coaching/pull/208) |
| 2026-11-26 | Claude | First research brief (week of 2026-11-23). From its findings: `app-marketing` 1.39.0 judges experiments on the judge date by the measured number, never by the maker's opinion of its own work; `youtube-growth` 1.14.1 notes that public views now add TV co-views, so Shorts are compared on engaged views | skills#338 |
| 2026-11-26 | Claude | This map added, with the rule that every marketing change updates it, `tests/test_marketing_map.py`, and pointers from every business's `AGENTS.md`, the shared `AGENTS.md` and the Codex worker protocol | skills#336, app-sites#328, vegas-microworks#178, money-coaching#204, cleanstreets#821, pipsqueak#83 |
| 2026-11-26 | Claude | New weekly research arm `marketing-research` and its Monday routine; the Invent steps of apps, Vegas Microworks, money coaching, Clean Streets and Pipsqueak read its brief and take at least one idea from it | skills#335, vegas-microworks#177, money-coaching#203, cleanstreets#820, pipsqueak#82 |
| 2026-11-25 | Claude | Pipsqueak go-to-market gets its own daily routine and group `pipsqueak`; it may send cold mail from the personal Gmail under its own count | pipsqueak `docs/go-to-market.md` |
| 2026-11-24 | Claude | The eight gated cloud routines re-pinned to helper release `305d27c7` and verified | private `marketing-orchestration/README.md` |
| 2026-11-20 | Claude and Codex | Claude and Codex share every marketing schedule through the gate | [marketing-schedules.md](marketing-schedules.md) |
