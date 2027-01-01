# youtube-growth — ledger

The skill's own record: versions, experiments and lessons. Append rows; never rewrite them. The numbers live in the
app-shorts registry; each run goes in the owner's activity ledger.

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-11-04 | Initial skill: reads at 3, 7 and 28 days; `evaluate.mjs` with sourced `rules.json` (channel quantiles, low-confidence fallbacks); `yt-api.mjs` (OAuth into 1Password, analytics, comments, upload and scheduling); API, metrics and policy references from research dated 2026-11-04. | The owner asked for a skill that follows up on every Short and works to maximise the channel's metrics across all apps. |
| 1.0.1 | 2026-11-06 | Uploads, pins and metadata edits on a released app's Shorts follow the standing instruction in `app-shorts`. | The owner does not approve each app's Shorts. |
| 1.1.0 | 2026-11-06 | Comment replies and channel settings need no go-ahead. | The owner removed these last approvals. |
| 1.2.0 | 2026-11-06 | `yt-api.mjs unanswered` and `reply`: list open comments on live Shorts and answer one, refusing links, long text and threads already answered. | Replies had no way to post unattended; the owner wants them to run without them. |
| 1.3.0 | 2026-11-10 | Rewritten in the house style from `skill-writing`; no behavior change. The run rules block applies when a scheduled pass runs this skill | The owner asked that every skill read as one author wrote it, plainly |
| 1.4.0 | 2026-11-11 | `yt-api.mjs unschedule --episode ID [--reason R] --confirm`: takes a scheduled Short back to private with no publish time, keeps its other status fields, and marks the episode `pulled` with the old time. | The owner rejected Shorts already scheduled; there was no way to take one back. |
| 1.5.0 | 2026-11-11 | `unschedule --live` takes a live Short down to private; every unschedule reads the video back and fails unless it is private with no publish time; a second run keeps the first run's saved time. | The update response for fud-cereal echoed the old publish time, and a retry overwrote the saved time. |
| 1.6.0 | 2026-11-12 | `yt-api.mjs update --episode ID [--publish-at T] [--not-for-kids] --confirm` changes a Short's publish time or audience, keeping its other settings. Every Short is "not made for kids". | Three Giraffe loops had been uploaded as made for kids and spread one a day; the owner wants comments on and no posting cap. |
| 1.7.0 | 2026-11-12 | Each Short gets a download verdict (`lifted`, `no-effect`, `inconclusive`): first-time downloads from App Store search and browse in the 72 hours after it goes public against the app's prior 7-day daily mean, from app-marketing's metrics (`rules.json` `downloads`). `double-down` needs lifted downloads or is marked provisional; views without downloads iterate. Pulled Shorts do not count for `produce`. `update --description-file --search-phrase` replaces a description, keeping the old one. Comment pinning and Related video dropped as not operable. | The audit found Shorts were judged on views alone and none had shown a download; the owner wants every marketing skill to run without his go-aheads or sign-ins (2026-11-12). |
| 1.8.0 | 2026-11-12 | `yt-api.mjs unschedule --hold` marks the episode `held` (private, no publish time, waiting for its app to go on sale) instead of `pulled`. `upload` and `update --publish-at` refuse an app not on sale; `update --publish-at` on a held Short checks the phrase and marks it `scheduled`. `evaluate.mjs` gives an app not on sale no `produce` action. | app-shorts 2.8.0: only an app on sale gets Shorts. The owner: "why have we been creating giraffe stretch youtube shorts if the app is not even released in the app store yet?" |
| 1.8.1 | 2026-11-12 | `yt-api.mjs update --title T` replaces a scheduled or live Short's title (checked like a record) and keeps the old one as `wasTitle`. `unschedule` reads the video back up to six times, 3 s apart, before calling it failed. | The pre-publish check had to fix titles and `update` could only change the description. All five unschedules in that pass reported failure and skipped the registry write: YouTube's first read still showed the old `publishAt`, which cleared seconds later. |
| 1.9.0 | 2026-11-12 | `yt-api.mjs upload` refuses a Short whose rules checklist (app-shorts 2.9.0) fails, leaves a rule unmarked or misses one, and re-reads the registry after the upload so it writes only that episode. | The review panel approved a Short that broke a written profile rule; parallel makers write the registry while a video uploads, and the old write replaced their changes. |
| 1.10.0 | 2026-11-12 | `yt-api.mjs publish` makes a scheduled Short public now (privacy public, `publishAt` cleared, read back) and marks it live from that moment; `upload` always uploads public; `update --publish-at` is refused. `evaluate.mjs` enforces decommissioning: an app whose last 3 judged Shorts are no-effect, or a format with 3 no-effects in a row across apps, is retired (`retire-app`, `retire-format`, no `produce`; `--record` writes the reason to the registry); Shorts of one app public within one 72-hour window are one judgement; inconclusive verdicts carry `missing` and `dueAt` and never count; Vegas Microworks is judged on site visits and leads (`site-visits` rows); a recorded `shortsReturn` lets an app count again. | The owner (James, 2026-11-12): "you're spending lots of time SCHEDULING shorts so by your own design you're not going to see their impact for a long time ... if you wanted to test a short you should have released it right away. And we DO have evidence they work. we previously posted the NEWSWORTHY shorts and those produced downloads/purchases because I haven't done any marketing. I hope that we decommission shorts that are not proving working." |
| 1.11.0 | 2026-11-13 | `yt-api.mjs comment` posts the channel's first comment on a Short (no links) and records it; `update --tags` replaces tags (compared as a set on read-back); `show` prints tags. Feed metrics are read in Chrome, signed in to Studio; experiments live in `app-shorts/ledger/experiments.md` and their verdicts edit `app-shorts/references/guidelines.md`. Pinning and Related video are done in Chrome and recorded with `shorts.mjs mark`. | The owner asked for comments, links and tags on the Shorts (2026-11-13); the 2026-11-12 note that they were not operable was wrong: Studio was signed in. Applied the same day to 28 public Shorts: tags, 17 descriptions (hashtags led by the product's own), 28 pinned comments, 28 Related videos. |

| 1.14.0 | 2026-11-19 | `yt-api.mjs localize --episode ID --file F --confirm` adds translated titles and descriptions (`videos.localizations`), merged over any already there and read back; each title names the app in its first 40 characters and each description's first line gives the search phrase, as for the default text. The registry records `localizations` and `localizedAt`. | Most first-time downloads of Hanzi Cards (16 of 17) and Data Center (6 of 8) come from outside the US (learn's countries line, 2026-11-18), and every Short was English only. |
| 1.14.1 | 2026-11-26 | "Compare Shorts with the channel, on engaged views" notes that public views now add a TV co-view estimate, which engaged views leave out | marketing-research brief 2026-11-23 (P-023): YouTube Help, answer 12220281, grade A |
| 1.15.0 | 2026-11-30 | `evaluate.mjs` `decommission`: a retirement carries `pooled` (downloads against expected, summed over the three windows) and `tooFew`; under `decommission.lowPowerExpected` (18) its reason says "too few to tell". The decision is unchanged (the owner's rule). One test added | marketing-research brief 2026-11-30 (P-030): at 1 expected download per window a Short that doubles downloads reads no-effect 3 times running with probability 0.638 |
| 1.15.1 | 2026-12-02 | Pass `--profiles DIR` to check a video against the maker’s app-sites worktree. | A new app reached the worktree before the main checkout. |
| 1.16.0 | 2026-12-03 | Every Short gets a verdict: `weak` (under 500 views at 72 hours), `lifted`, `no-effect`, `kept-on-views` (500+ views, downloads never knowable) or `pending` (not due, or inside Apple's 3-day lag). No `inconclusive`. A day Apple leaves out inside the covered span is zero downloads; `asc-snapshot` rows (Apple's history) cover older Shorts. New action `retire-short` takes every public `weak` or `no-effect` Short back to private (`yt-api.mjs unschedule --live`, `pulledReason` "Retired (...)"); its verdict still counts against its format. `retire-app`, `shortsRetired` and `shortsReturn` are gone; `retire-format` counts weak and no-effect. On the 2026-12-03 data: 0 inconclusive (was 67 of 72), 62 Shorts to retire, 3 formats retired. | The owner (James, 2026-12-03), after 67 of 72 Shorts read "inconclusive" and none had been retired: "poor performing shorts should be retired. such a high inconclusive rate is unacceptable. retire-app is wrong. you are shit at making good shorts so trying 3 ideas has near certainty to have no effect. because you are so shit you need to keep trying new ideas forever." |
| 1.16.1 | 2026-12-03 | A day before an app's first-ever download is unknown, not zero: the app was not on sale, so it is no baseline and a Short then could not lift anything. Such Shorts with 500+ views are `kept-on-views`. | The first real run of 1.16.0 marked three Shorts no-effect on pre-launch zeros: Giraffe "Calm and cute ABCs" (1,302 views, posted before the app was on sale), Giraffe night (launch day, a baseline of pre-launch zeros) and the Newsworthy Short the owner credited with downloads (James, 2026-11-12). |
| 1.17.0 | 2026-12-06 | Agent text audit: cut restated text. SKILL.md drops the file table, the verdict definitions and thresholds (`evaluate.mjs`, `assets/rules.json`) and gotchas the scripts and tests enforce; step 3 keeps what to do per action. References drop history and restated script behavior. No behavior change. | Text the code or data already holds goes stale. |
| 1.18.0 | 2026-12-09 | Harness anti-pattern audit: the weekly review no longer runs `shorts.mjs plan`, which was removed in app-shorts 2.10.0 and now exits with an error. `references/policy.md` says how beds vary today (a fresh score per Short, `shorts.mjs claim`) instead of the retired `soundtrack.mjs` seed. Its "a human approves each concept" line is flagged for the owner, not changed | Anthropic's "Unhobbling agent harnesses" (2026-12-08): instructions the harness contradicts send a run down dead paths; an approval line is the owner's to remove |
| 1.19.0 | 2026-12-09 | `references/policy.md`: no person approves a concept or a final cut; the app-shorts script gate and reviewer panel judge them | James, 2026-12-09, in chat: "no human approval", on the gates the harness anti-pattern audit flagged |
| 1.20.0 | 2026-12-09 | Comment replies: "brief and factual" dropped; replies are in the owner's voice, with no private data | James, 2026-12-09, after a cold note read as a feature list and a value pitch: "find and fix the copy rules that are breaking your ability to sound genuine and approachable ... better to delete than to add." The shared standard is the neighbor test in /Volumes/ssd/AGENTS.md, Marketing |
| 1.20.1 | 2026-12-10 | Bound zero-download days by the app’s own Apple report. Keep the existing grace window when its rows are still missing. | A newer report for another app made the Giraffe Stretch quiet-table Short look ready to retire while its download report was still pending. |

## Experiments

| started | format | hypothesis | change | episodes | result |
|---|---|---|---|---|---|
| 2026-11-19 | Hanzi Cards and Data Center Shorts | A title and description in the viewer's language finds more viewers outside English-speaking countries | 12 languages (es, pt, fr, de, it, ru, ja, ko, id, tr, vi, ar) built from the reviewed App Store listing translations, with a line saying the app is in English; files in `/Volumes/ssd/projects/app-marketing/localization/shorts/` | kqR2BRXm_Gk, EfJG_BiVFSY, N4OVQ7qiO6E, hej_84aP4eg | Judged 2026-12-03 in app-marketing (experiment `shorts-localized-metadata`) |

## Lessons

- 2026-11-04: Research found no credible published decision rules or benchmarks for Shorts; the thresholds are
  proposals judged against the channel's own numbers. Revisit `rules.json` once the channel has 8+ judged Shorts.
- 2026-11-04: YouTube lifted the private lock on unaudited API uploads on 2026-11-02 and added Shorts thumbnails
  to the API on 2026-11-03, two days before this skill. Check the Data API revision history before relying on
  either.
- 2026-11-04: The first Füd series (3 Shorts) shared one synthesised bed; `soundtrack.mjs` now varies it per Short
  because the spam policy names identical background music across many videos.
- 2026-11-12: `yt-api.mjs show` now prints `publishedAt` and `uploadStatus`, so a run can read the real go-live time
  back from YouTube and record it, instead of the upload's local clock (importron-calm-v5c went public 23:46:09Z,
  20 s after the upload call returned).

- 2026-11-13 (1.12.0): `yt-api.mjs update` with only `--description-file` keeps an older Short's title even when it
  fails the 40-character name rule (the October Newsworthy Shorts), and still requires the search phrase on the new
  description's first line; a new `--title` must still name the app.
- 2026-11-13: three October Newsworthy Shorts (JFt-A5Uj8WY, UvhTPPfBF3c, h-SzwKCzPqQ) are the same video as
  EB6GGrACO10, re-uploaded. The registry marks them `sameVideoAs`, and `evaluate.mjs` now reads and judges such a
  re-upload once, under the original. They stay public.


## 1.21.0 · 2026-12-19

Return audience evidence to the next Astra brief (James, 2026-12-19).

## 1.22.0 · 2026-12-20

Pass voice notes into the brief and check the exact file on upload. James flagged clipped lines and rushed speech in One More Book.

## 1.23.0 · 2026-12-28

Compare the first reads of original Shorts, including those later taken private.
A strong opening and a lift in downloads can come from different Shorts.
Adapted from [Max Levoshin’s review](https://x.com/MaximLevoshin/status/2134111191274328459).

## 1.24.0 · 2026-12-28

Match production roles to the uploaded file. Compare audience and business results by team.
A model can make the film, write the words, handle sound or judge someone else’s work.

## 1.24.1 · 2026-12-28

Use frames from the test file to score brief faults after the blind review.

## 1.25.0 · 2026-12-31

Read the watch curve against the finished scene. Ask for the ratio alone when other metrics
hide it. Separate the channel's own comments from audience threads. Both checks are read-only.
Prompted by [Theo’s case study](https://x.com/theoardley/status/2138447157740839143).
