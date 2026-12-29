# Invent: new ways to reach people, built and judged

Read this on any run where `next` lists an `invent` or `judge-` item. There are many ways to market besides
cold email and Shorts: wild, creative ideas are wanted, and the skills keep improving too (James, 2026-11-12).

## When it runs

`next` lists `<app>/invent` for every live profile, web products included, every week, and the next day again while
the app has no experiment waiting on a verdict. It lists `<app>/judge-<experiment id>` once a `judge` date has come.
`learn` prints every experiment with its state: `DUE`, `in flight` or its last verdict.

## The Invent step

Do it for every app `next` names, in the same run.

1. **Read the growth plan first** (growth retro, James 2026-12-06). `OKR.md` at the root of app-sites holds two
   goals, downloads and App Store reviews for each app, and their efforts with their bars. Each idea and experiment
   names the effort it serves in an `okr` field (such as `apps/web-seo`) with its expected lift in downloads a week or
   in ratings. An idea that fits no effort gets `okr: "new:apps/<slug>"` or `okr: "new:app-reviews/<slug>"` for the retro
   to adopt or drop. An idea that serves neither goal isn't built.
   Read each experiment no more than 7 days after it ships: that read can retire a dead one (no visits, no use), but
   nothing is called a winner before its `judge` date.
2. **Read five things.**
   - **The [audience search](discovery.md)** and the nearest verdicts, including failed or uncertain attempts.
     Use the catalog below for prompts. Look outside it before choosing.
   - **What the app uniquely has:** its data, its users, its physical presence, its content, its screens, its
     highest-traffic page (from `site-visits` or the site's analytics).
   - **What worked in the owner's other skills this week,** with their numbers: `marketing.mjs learn` here, and
     `marketing/ledger.jsonl` for other apps' experiments; Clean Streets `.claude/skills/patreon-growth/LEDGER.md` and
     `ledger.py due` in `astrojams1/cleanstreets`; Vegas Microworks `docs/outreach.md` and `docs/marketing.md` in
     `astrojams1/vegas-microworks`; money coaching `skills/lead-gen/ledger.jsonl` in `astrojams1/money-coaching`. On
     the Mac, also the recent lines of the shared activity ledger
     `/Users/astro/Library/Application Support/AgentActivityLedger/events.jsonl`. In the cloud, read them with
     `gh api repos/astrojams1/<repo>/contents/<path>`.
   - **The news and the calendar:** a season, a holiday, a local event, an exam date, a policy or platform change
     that fits the app's audience. Search for it that day.
   - **This week's research brief** from `marketing-research`:
     `https://raw.githubusercontent.com/astrojams1/skills/main/skills/marketing-research/ledger/briefs/latest.md`
     (in a checkout of this repository, `skills/marketing-research/ledger/briefs/latest.md`). Read its "Top three"
     and the "Apps" handoff (the owner, 2026-11-26).

   A source you cannot read is noted in the `invent` action's `evidence`, never a reason to stop.
3. **Write at least five new ideas** for the app into its profile's `ideas`, so step 5 picks from a real spread. At
   least three go beyond cold email and Shorts (James, 2026-11-12). Compare distinct ways to reach people.
   A change of title or outlet alone does not make a new idea. Check prior failures and say what changed. At least one comes from the brief's "Apps"
   handoff, or from a brief finding that fits the app better; keep its tag (`source: "research:YYYY-MM-DD#P-NNN"`) on
   the idea and on any experiment built from it, so the research run can read the result back.
4. **Compare before scoring.** Check the leading idea against the basic fix and the peer choice in the weekly brief.
   What could one person leave for the next? Check the last exchange, who answered and what changed.
   For a new group, name the first useful exchange and how the first people will find it.
   Use our own sites for these groups (James, 2026-12-29). A suggestion box alone gives members no reason to meet.
   Surface the strongest paid choice under step 8 even when a free test can ship first. For a shared
   need, record one option and name all the products it serves. Check the prior decision and what we own.
   **Score each honestly:** `reaches` (who), `size` (about how many, with where the number came from), `effort` (1 to
   5), `moves` (the one number it should move, such as page visits, downloads, sign-ups or links in), and `pattern` (a
   catalog name, or `new`).
5. **Launch the strongest test now.** Compare expected gains on the goal per effort, who can reach the audience
   and the evidence for each estimate. An editor can take time to decide. A confirmed submission from
   `discover` can launch the trial. Reuse its ID and receipt. If a lead is blocked, pursue the next viable route.
   Keep the current growth cuts, spending and account rules. Ship and verify as in `SKILL.md`.
6. **Record it as an experiment** in the profile's `experiments`:
   `{ "id", "idea", "pattern", "url", "measure", "shipped", "judge" }`. `measure` names the number and where it is
   read. Give the threshold and first check within seven days. For editorial work use the invitation URL and
   [story receipt](discovery.md), then add the published link if it appears. By default `judge` is 14 days after `shipped`; a longer wait needs `judge_reason`, such as a search page that takes 8
   weeks to rank. Set the idea's `status` to `shipped`.
7. **Log one `action`** with `item: "invent"`, `channel: "invent"`, `status: "ok"`, `experiment` (the id) and
   `evidence` (the live URL and the ideas' ids).
   When the growth plan or an outside check closes every free route, launch nothing for show. Log the item `deferred`
   with `blocked_by: "outside"`, an operation that starts "No new test:", the routes checked as `reason` and the next
   dated read as `retry_after`. Keep the ideas it produced.
8. **The owner's options list.** An idea that needs a person (the owner, a crew, a partner) or money gets
   `needs: "person"` or `needs: "money"`, with `cost` and `returns` (what it would likely bring, with the basis).
   It never blocks the run; it goes in the report's options line. Build the best idea that needs neither.

`check` and `log` refuse an idea, experiment or invent action that lacks these fields; their messages say what to add.

## Judging an experiment

When `next` lists `judge-<id>`, read the measure, then add a verdict to the experiment's `verdicts`:
`{ "on", "verdict", "evidence" }`, and log an `action` with `item: "judge-<id>"`.

- **`keep`:** it moved the number. Grow it: give the app a backlog item that does more of it, and add the pattern's
  result to the catalog example list below if it is new.
- **`change`:** it moved little, and one clear change could fix it. Make the change in this run and set a new `judge`
  date. An experiment changes once; the next verdict is `keep` or `retire`.
- **`retire`:** it did not move the number. Take it down if it costs anything to keep, and say why in `evidence`.

How to judge (research briefs of 2026-11-23, P-006 and P-007, 2026-11-30, P-030, and 2026-12-28, P-068):

- **Judge on the `judge` date, not before.** Stopping early when it looks good finds false winners.
- **Hold to the bar as written.** Copy the `measure` and `threshold` recorded at launch into `evidence`, then read the
  numbers against them. A different number that rose keeps nothing. A bar that was met is a `keep`, even when the
  result feels thin: in a 2026 simulation the strongest models turned down over half of the real wins until fixed
  checks gave the verdict ([arXiv 2612.31884](https://arxiv.org/html/2612.31884v1), P-068).
- **The number decides, never a model's opinion of the work.** Write the counts in `evidence`. When they are too small
  to show anything either way, say "too few to tell" beside the verdict.
- **Sum small counts before judging.** Add the counts across the experiment's windows and compare the total with the
  summed expectation.
- **A model reviewer grades blind.** It gets the rubric and the output, with no label saying who wrote it, and a
  deterministic check (links, facts, word counts, rules) overrides it. Never tune copy to raise a model's score.

## Keep the catalog alive

- **Add a pattern** when a kept experiment does not fit any below. Write it in the same shape.
- **Cut a pattern** after three of its experiments, across all apps, are retired and none is kept. Note the cut in
  the skill ledger.

## The pattern catalog

**Cut for the apps on 2026-12-22,** by the rule above: 1 (public data story, 4 retired), 2 (a page for every searchable
item, 4 retired), 4 (printables and templates, 22 retired) and 12 (timely hooks, 7 retired), with none kept. Build no
new experiment on them. Trials already open run to their judge dates, and one `keep` brings its pattern back. The December 28 review stopped new guides and app directory listings.
Direct editorial work has its own results. Pattern 3 (free tools) stands on one keep against 31 retired, so build one
only where people already arrive.

Each row says when it fits, the smallest real version one run can ship, what to measure, and an example.

| Pattern | When | Smallest version | Measure | Example |
|---|---|---|---|---|
| 1. Public data story | Open data the audience cares about sits beside the product | One dated page that turns the data into a ranked or mapped answer to a question people ask, source linked; pitched to two reporters on the topic | Page visits, links in, press mentions | Clean Streets' "How clean is your block?" report card from San Francisco's 311 data |
| 2. A page for every searchable item | The product holds many named things people search for (words, places, levels, foods, tools) | One plain, useful page per item from the product's own data, each linking to the app; never near-copies | Search impressions and visits to the item pages; web-referrer downloads | Hanzi Cards' page for every HSK word |
| 3. Free self-serve tool | The audience has one small job the product's skill can do in a browser | One page, no sign-up, that does the job and links to the product | Tool uses, then clicks through | Vegas Microworks' free instant website checkup; the tipped workers' take-home pay estimator |
| 4. Printables and templates | The audience uses paper, signs, lists or forms | A printable PDF or page with a QR code or short link to the product | Downloads, and visits from the QR link's `?p=` or path | The printable money-coaching flyer; the free name tag maker with a page per use |
| 5. Free downloads and open-source pieces on GitHub | The product has a list, dataset, asset set or small library others would reuse | A public repo with the file, a clear README and a link back, listed where such files are shared | Stars, clones, visits from github.com | Hanzi Cards' free HSK lists |
| 6. Embeddable widget or badge | Other sites would show something the product computes (a score, a streak, a status) | A copy-paste snippet or image URL that shows it and links back | Sites embedding it, visits from embeds | A "checked by Vegas Microworks" site-health badge |
| 7. Public leaderboard, index or scorecard | A number can be compared across places, teams or products and updated on a schedule | A dated ranked table with the method stated, refreshed by a script | Visits, citations and links in, return visits | The "state of local small-business websites" report |
| 8. Cross-promotion across the owner's own things | Another app, site, channel or list of the owner's reaches the same people | One line, card or link where it fits (an about page, a footer, `/play/`, an end screen) | Visits or downloads with that referrer | Web products given profiles and pages on the apps site |
| 9. What the product already shows people | Always: its screens, store features (in-app events, custom product pages, promotional text), release notes and busiest page | One change to one surface (a seasonal in-app event, a custom product page for one audience, a call to action on the busiest page) | That surface's views and the downloads or sign-ups after it | A store in-app event timed to an exam or holiday |
| 10. Ask existing users for one small thing | The product has users, patrons or customers who like it | One specific ask, one link, where they already look (a review prompt the store allows, "share with one friend") | The asked-for action's count | Asking Clean Streets patrons to forward the block report card to a neighbour |
| 11. Partnerships where each side gains | Another group serves the same people and lacks something the product has | A written offer of one concrete trade (free data, a tool for their members, a page about them), already built, to one partner | Partner yes, then visits or downloads from their link | Offering a neighbourhood group the block report card for its newsletter |
| 12. Timely hooks | A season, local event, deadline, rule change or news story touches the audience | A page, printable or post tied to that moment, shipped before it peaks | Visits in the window against the weeks before | A tax-season version of the tipped-worker pay estimator |
| 13. Public resource lists that welcome additions | A curated list (awesome-list, directory, library guide) invites submissions and the product fits its rules | One pull request or submission that follows the list's rules exactly | Accepted or not, then visits from that list | Adding the HSK lists repo to a Chinese-learning resource list |
| 14. Physical world (owner's options list) | The product has a physical presence (a crew, a shop, an event) or a partner who does | None in a run: it needs a person or money, so write the idea with `needs`, `cost` and `returns` for the options line | QR scans or a code on the item | Clean Streets crew door hangers; a chalk stencil on cleaned sidewalks; sponsors' window stickers |
