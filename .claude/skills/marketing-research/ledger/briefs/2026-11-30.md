# Marketing research brief, week of 2026-11-30

Read on 2026-11-30. Sources opened: 82 (13 of them read in part: an abstract or the first part of a long page;
marked "part"). Case studies with numbers: 19. Kinds: research, platforms, practitioners, builder case studies,
industry data. Four research agents worked in parallel; the top numbers were rechecked at their sources.

Grades follow `references/sources.md`: A is a first-hand result with a method, B is a named source with numbers but
little method, C raises a question only.

## Top three

1. **At our counts, "3 no-effect Shorts and retire" cannot tell a dud from noise.** Grade A (exact Poisson
   arithmetic on our own rule; Evan Miller's sequential rule agrees on scale). With 1 download expected in a 72-hour
   window, a Short that truly doubles downloads still reads no-effect three times running with probability 0.638;
   at 3 expected, 0.223; at 6 expected, 0.042. Miller's rule needs about 170 conversions to call even a 50% lift.
   `youtube-growth` now says "too few to tell" on such retirements, with pooled counts (see "What changes").
   [Miller](https://www.evanmiller.org/sequential-ab-testing.html)
2. **ChatGPT cites only what its own search retrieved; matching the questions people ask is the lever.** Grade A
   (abstract). Chen and Koudas (arXiv, Oct 10, 2026; 158,099 answers, 468,037 citations): retrieval explains 32% of
   citation variation, page properties 2.8%. Within a site, pages whose titles and paragraphs match the questions get
   cited more; FAQ blocks and schema matter only between sites. Google's new doc (Nov 24) says AI Overviews start
   from ranked results and link pages that corroborate the answer. P-028.
   [arXiv 2610.15033](https://arxiv.org/abs/2610.15033),
   [Google](https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality)
3. **December brings 37% of a nonprofit's online revenue, and monthly donors stay.** Grade A. M+R Benchmarks 2026
   (180 nonprofits, 2025 data): December 37% of the year's online revenue, the last day alone 4%; 71% of new monthly
   donors still give after a year against 24% of new one-time donors. Blackbaud Institute (B) adds that just under
   2% of new donors start as recurring, unchanged in five years: the monthly ask has to follow the first gift.
   P-018, P-029. [M+R](https://mrbenchmarks.com/fundraising/),
   [Blackbaud](https://www.blackbaud.com/newsroom/article/new-blackbaud-institute-and-givingtuesday-report-proves-long-term-engagement-and-value-of-givingtuesday-donors)

## Sessions

### Measurement and testing

- **The three-strikes rule at single-digit counts.** A (arithmetic on `youtube-growth`'s own test: lifted means at
  least 3 more downloads than expected and 2 Poisson standard deviations above it). Chance a Short that truly
  doubles downloads reads no-effect 3 times in a row: 0.638 at 1 expected per window, 0.542 at 1.5, 0.223 at 3,
  0.042 at 6. For a Short that triples them: 0.280, 0.151, 0.009, under 0.001. Pooling the three windows helps:
  at 18 downloads expected in all, a doubling is missed about 5% of the time. P-030.
- **Sequential testing needs far more than we have.** A. Evan Miller (2015): fix N first; at a 50% lift, N=170 and
  stop at a difference of 26. Never stop early, never run past N. P-007, P-030.
  [link](https://www.evanmiller.org/sequential-ab-testing.html)
- **Rule of three.** B (checked derivation). Zero successes in 3 tries rules out, at 95%, only a per-try success
  chance above 0.6316. [link](https://en.wikipedia.org/wiki/Rule_of_three_(statistics))
- **A proper prior keeps small tests from being over-read.** A (platform docs). GrowthBook's optional prior on lift,
  normal with standard deviation 0.3. Eppo (B): winners of low-powered tests overstate their lift.
  [GrowthBook](https://docs.growthbook.io/statistics/details),
  [Eppo](https://docs.geteppo.com/guides/running-well-powered-experiments)
- **Low-traffic apps: skip the A/B test when it can only detect large lifts.** B. RevenueCat (Daphne Tideman, Dec
  2024). [link](https://www.revenuecat.com/blog/growth/testing-strategies-for-low-traffic-apps.md)
- **Judge the November core update from Dec 1.** A. It ran Nov 10 to 24; Google says wait at least a week after it
  ends before reading Search Console. The December core update is announced but not started; Google told Search
  Engine Roundtable it has no date. P-039. [Google](https://developers.google.com/search/docs/ranking/stay-informed),
  [SER](https://www.seroundtable.com/google-december-2026-core-update-42615.html)
- **Search Console's Generative AI report shows AI Overview and AI Mode impressions, no clicks.** A. Open to all
  sites since Aug 31, 2026; too few AI impressions shows no report. Bing's AI Performance shows Copilot citations
  and grounding queries, also no clicks. P-036.
  [Google](https://support.google.com/webmasters/answer/16984139?hl=en),
  [Bing](https://blogs.bing.com/webmaster/2026/10/introducing-topics-portfolio-beta-in-ai-performance/)

### Agents at work

- **Agents grading their own marketing: blind or not at all.** A (three papers, two read in part). Adobe's SDR-Bench:
  the best model picked which of five real cold emails got a positive reply 45.8% of the time (chance 20%). Abhinav
  et al. (arXiv, Nov 26, 2026, part): optimizing against a reference-free judge cut true accuracy from 0.51 to 0.21
  while the judge kept passing it. Chae et al. (EMNLP Findings 2026, part): labelling an item as the judge's own
  raises its score; blind grading removes it. P-006.
  [SDR-Bench](https://behavior-in-the-wild.github.io/SDR-Bench), [arXiv 2611.36485](https://arxiv.org/abs/2611.36485),
  [arXiv 2608.18091](https://arxiv.org/abs/2608.18091)
- **Unattended agent cold email: zero replies at small counts, and a kill date set in advance.** A (B raised: three
  independent zero-reply reports). NativeFoundation (Nov 2): 275 sends Oct 15 to Nov 1, 167 of 182 confirmed
  delivered, 0 human replies; its preset day-30 cut stopped the lane. Its "delivered" count had measured SMTP
  acceptance, not receipt, and an em dash drew 550 rejections. Anythoughts (C): 0 of 10. Andon Market's AI owner
  asked newsletter readers for one line; "None came" (Nov 2). P-034.
  [NativeFoundation](https://dev.to/nativefoundation-lab/we-sent-275-cold-emails-with-an-ai-agent-the-telemetry-is-humbling-1jnb),
  [Andon Market](https://www.andon.market/news-november-2026.html)
- **Andon Market still ties no sale to a channel.** B. Live page: $3,339 revenue, 65 sales, period unstated; early
  visitors came from a launch-day NYT front page. Andon Labs posted no blog in November. P-024.
  [link](https://andonlabs.com/market)
- **SaaStr's agents worked mostly on its own warm list.** B. 19,847 messages, 6.7% response, about 90% to its own
  database, 15 to 20 human hours a week. Supports P-004, not cold sending.
  [link](https://cloud.substack.com/p/6-months-of-ai-sdrs-whats-worked)
- **Experts cannot tell AI-edited text from human, and disclosure did not hurt.** A (part). Akpinar et al. (Jan 2026,
  69 mostly ML PhDs, abstracts): guessing was at chance. Not marketing text. P-005.
  [link](https://arxiv.org/html/2601.15556)

### Email and pitching

- **Screen writers for recent beat coverage; the first email does the work.** B (agency's own log, no control).
  Salient PR (Nov 2026): dropped reporters with no story on the category in 90 days; 11.4% of 1,196 reporters
  replied. Replies per 100 delivered: first email 4.7, first follow-up 0.8, second follow-up 0.0. P-001.
  [link](https://www.salientpr.com/blog/media-pitch-examples)
- **The "3.43% pitch reply rate" quoted across 2026 is Propel data from early 2024.** C as a 2026 figure.
  [link](https://everything-pr.com/epr-research-and-5w-release-the-pr-pitch-response-rate-study-2026)
- **Small companies reply more; December and afternoons are weakest.** B (agency data, method stated). Belkins,
  7,530,489 B2B emails in 2025: 0.45% replies; companies of 0 to 10 people 0.72%; December 0.35%; sends from 8 AM to
  noon 0.54%. High-volume agency sends, not a local shop writing to neighbours. P-040.
  [link](https://belkins.io/blog/cold-email-response-rates)

### AI search

- **AI Overviews cut clicks by about a quarter to 40%.** A. Ahrefs France (Nov 26; 31,612 keywords with a no-Overview
  control): net CTR change -24.4%; Overviews on 88.5% of tracked French desktop keywords by Nov 25. Agarwal and Sen
  (B: paper blocked, two reports agree; 1,065 US desktop users, randomized): outbound clicks fell from 0.62 to 0.37 per
  search; cited links got about 7% of outbound clicks. P-011.
  [Ahrefs](https://ahrefs.com/blog/ai-overviews-ctr-france/),
  [Tech Policy Press](https://techpolicy.press/no-cure-without-evidence-ai-overviews-cut-clicks-40-and-give-users-nothing)
- **What gets cited.** A (abstracts). Chen and Koudas, top three #2. Jiang et al. (arXiv 2610.15382, part): Google
  plus API proxies recover about a quarter of ChatGPT's cited URLs; pages retrieved repeatedly are cited more. Kevin
  Indig's meta-analysis (B, Nov 16): 85% of 548,534 retrieved pages were never cited (AirOps); C-SEO Bench found
  added statistics lowered ranking in 19 of 24 setups, which tempers P-010. P-028.
  [arXiv 2610.15382](https://arxiv.org/abs/2610.15382),
  [Growth Memo](https://www.growth-memo.com/p/ai-search-meta-analysis-q4-2026)
- **Google on AI answers' sources.** A (Nov 24): be indexed and snippet-eligible, keep key facts as text, do not
  change dates without real changes. P-028, P-013.
  [link](https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality)
- **ChatGPT Business Hub numbers are tiny so far.** A for the rules, C for the counts. Clicks do not confirm visits;
  data shows only above unstated thresholds. One small business posted 690 mentions and 24 clicks in 28 days. P-022.
  [OpenAI](https://openai.com/index/introducing-businesses-chatgpt/),
  [PPC Land](https://ppc.land/businesses-gain-chatgpt-click-and-mention-counts-in-openais-business-hub/)
- **Real-data pages survive updates; AI-scaled ones do not.** B (two vendors agree in direction). Appycodes (1,842
  URLs, March update): survival 81% for real-data pages, 12% for AI-scaled, 41% of which were deindexed. 1ClickReport
  (6 sites, May update): losses tracked the share of programmatic pages. P-013.
  [Appycodes](https://appycodes.com/blog/programmatic-seo-march-2026-update/),
  [1ClickReport](https://www.1clickreport.com/blog/google-may-2026-core-update-programmatic-seo-dead)
- **New sites: months near zero, then brand-specific tools win.** B. archeryprotools.com reached 396 clicks in
  October, its seventh month; brand-specific calculators ranked best. Studio 053 (a one-person local studio): 31
  clicks from 6,251 impressions in 7 weeks at position 75; the owner names trust (links, reviews) as the limit. P-014,
  P-035. [archery](https://dev.to/hafizwaleedahmed5/seo-case-study-640-clicks-and-405k-impressions-from-a-calculator-website-real-search-console-2p6i),
  [Studio 053](https://izood.net/business/first-7-weeks-in-google)
- **One small site lost 39 to 44% of impressions in the November update.** B, one site, mid-rollout.
  [link](https://www.seo-kreativ.de/en/blog/google-november-2026-core-update/)

### App stores

- **iOS 27 search-results assets need no custom product page.** A (App Store Connect Help). Optional; set on the
  version page or in Asset Library; once approved they replace live assets with no new build. Without one, Search
  keeps showing events, previews and screenshots. Whether a keyword-assigned custom product page shows its own tile is
  not stated. No results reported yet. P-033.
  [link](https://developer.apple.com/help/app-store-connect/manage-app-information/manage-your-app-store-assets/)
- **iOS 27 is on about a third of devices in an indie sample.** B. TelemetryDeck: 36.38% at the end of October;
  Apple publishes no figure. [link](https://telemetrydeck.com/survey/apple/iOS/majorSystemVersions/)
- **Age rating questions due Jan 12, 2027; new guidelines 2.3.14 and 2.5.19; prices change Dec 3.** A. Apple
  Developer News. Still a store task for `app-release`. [link](https://developer.apple.com/news/)
- **Show HN is about 3.5 times busier than in 2023.** A for volume, no outcomes. [link](https://dev.to/5uper0/show-hn-got-more-than-three-times-busier-in-three-years-ios-and-android-launches-roughly-kept-pace-4k43)
- **Do not copy "organic" ASO cases built on bought installs.** C, weak source: ASOWorld's case bought keyword
  installs from itself.
- No small-app ASO case with App Store Connect numbers before and after one change was found.

### Video

- **Custom Shorts thumbnails for every creator, with no A/B test.** A (YouTube's CEO and Creator Insider, reported by
  two outlets). Since Nov 23, on desktop and in the Studio app; 9:16 with key content inside 2:3; 2160 x 3840. P-032.
  [Tubefilter](https://www.tubefilter.com/2026/11/25/youtube-shorts-thumbnails-all-creators/),
  [PPC Land](https://ppc.land/youtube-lets-creators-add-shorts-thumbnails-from-their-phones/)
- **Shorts favour original uploads since Oct 1 to 2.** A (YouTube's own forum post, via Music Ally). November
  demonetization reports are unconfirmed (C). [link](https://musically.com/2026/10/02/youtube-shorts-algorithm-will-now-prioritise-original-content/)
- Still no first-hand case of organic Shorts driving installs with store data.

### Recurring giving

- **M+R 2026.** A. Top three #3. Also: small nonprofits get 22% of online revenue from monthly gifts; 10% of new
  monthly donors stop within two months; fundraising email returns $54 per 1,000 sent. P-018, P-029.
- **GivingTuesday donors come back more often.** B. Blackbaud Institute: 65% of 2024 GivingTuesday donors gave again
  in 2025, against 52% of all donors. GivingTuesday 2025 raised $4.0B, up 13%, with donors up 3% (A, GivingTuesday).
  [GivingTuesday](https://www.givingtuesday.org/blog/2025-results/)
- **Patreon gift memberships use the annual price and do not renew.** B (rules, read in snippets; the help page
  blocked reading). One gift link can be redeemed by up to 1,000 fans. Patreon's move to subscription billing took
  effect Nov 1 for the 4% still on legacy billing (Engadget).
  [Engadget](https://www.engadget.com/big-tech/patreon-creators-have-to-switch-to-subscription-billing-by-november-thanks-to-apple-203759852.html)

### Partnerships and local

- **Partners delivering a free service to their own clients.** B. Travis Credit Union Foundation: five nonprofit
  partners enrolled 276 clients in free financial coaching since 2024. P-037. [link](https://www.tcufund.org/grants.html)
- No measured case of a chamber or merchant association sending customers to a small service was found. BNI's
  self-reported referral totals are C.

### Schools

- **Teachers still buy their own apps.** A. EdWeek Research Center (632 teachers, May to Jul 2025): 30% paid for a
  learning game or app themselves. P-038.
  [link](https://marketbrief.edweek.org/meeting-district-needs/teachers-are-still-paying-for-ed-tech-out-of-their-own-pockets-despite-booming-district-inventories/2025/09)
- **Nevada has no state student-privacy agreement on the SDPC list.** A for the absence. Districts use the National
  DPA or their own terms; a competitor offers a Nevada agreement. [link](https://sdpc.a4l.org/state_participants.php)
- **ASHA 2026 Schools Survey: median caseload 50, "manageable" 40.** A source, read only in search snippets (asha.org
  blocked again). Paperwork shares remain unverified.

## What changes for our agents

Made in this run (in this repository, in this brief's PR):

- **`youtube-growth` 1.15.0** (`scripts/evaluate.mjs`, `assets/rules.json`): when an app or format is retired after
  three no-effect Shorts, the retirement carries the pooled downloads against pooled expected, and says "too few to
  tell" when fewer than 18 were expected across the three windows. The owner's rule still decides; the note keeps
  the verdict honest and tells the next run what a return needs. From P-030.
- **`app-marketing` 1.39.3** (`references/invent.md`, "Judging an experiment"): when a model reviews a page or pitch,
  it sees the rubric and the output with no authorship label, a deterministic check overrides it, and copy is never
  tuned to raise that model's score. Small counts are summed across the experiment's windows before judging. From
  P-006 and P-030.

Handed to other repositories, for their next run:

- **Every business: grade blind, and never tune copy to a model's score** (P-006). A reviewer model gets the rubric
  and the output, no label saying who wrote it; a deterministic check (links, facts, word counts, rules) overrides it.
- **Every business with small counts: sum before you judge** (P-030). Add the counts across an experiment's windows
  and compare with the summed expectation; write "too few to tell" when the total is in single digits.
- **Every business with a site: read the November core update from Dec 1, and record Search Console's Generative AI
  report and Bing's AI Performance once a month** where they show data (P-036, P-039).

## Handoffs

Each idea is provisional (James, 2026-11-13): tried, then kept only if it clears its bar. Each business's own Invent
step scores it beside its other ideas and decides.

### Apps (app-marketing)

Weakest number this week: App Store search impressions (the funnel's weakest stage, per the Nov 27 `learn` read).

- **A search-results asset on the default product page** (`research:2026-11-30#P-033`): one iOS 27 search-results
  image for the app with the most search impressions, showing the app doing the thing its top search phrase asks
  for. No custom product page or new build needed. reaches: App Store searchers on iOS 27 (36.38% of an indie
  sample, TelemetryDeck). size: the app's search impressions from App Store Connect. effort 2. moves: tap-through
  and first-time downloads from search. pattern: new. Measure: first-time downloads from App Store search, 28 days
  after approval against the 28 before. Bar: more downloads with tap-through not lower. Verdict: 28 days after
  approval. Rules: an App Store change, so the Mac pass and `app-release` do it; guideline 2.3.14 covers creative
  assets.
- **Headings that match the questions people ask** (`research:2026-11-30#P-028`): on the app's guide page with the
  most impressions, rewrite the title and section headings as the exact questions from Search Console queries, each
  answered in its first sentence, key facts as text. reaches: Google, AI Overview and ChatGPT searchers. size: the
  page's impressions. effort 2. moves: search visits. pattern: 3. Measure: Google-referrer visits (P-025) and AI
  referrers to the page. Bar: more than the 28 days before. Verdict: 28 days after it ships; read the November update
  from Dec 1 first and note the December update if it lands.
- **A custom Shorts cover, tested as one change** (`research:2026-11-30#P-032`): an experiment in
  `app-shorts/ledger/experiments.md`: Shorts due anyway alternate a custom cover (9:16, key content inside 2:3) with
  the automatic frame. reaches: Shorts viewers on home and subscriptions. size: Shorts due in the next 28 days.
  effort 1. moves: engaged views. pattern: Shorts. Measure: engaged views at 7 days against the channel median, per
  arm. Bar: the cover arm's median above the other's on at least 4 Shorts each. Verdict: when both arms have 4.
  Rules: never near-duplicates; one change per experiment.

### Vegas Microworks

Weakest number this week: leads from outreach and the tools.

- **Question-matched headings on the software pages** (`research:2026-11-30#P-028`): the five `/software/` pages with
  the most impressions get titles and headings written as the questions in their Search Console queries ("How much
  does X cost a Las Vegas salon?"), each answered in the first sentence, figures as text with sources. reaches:
  Google and AI-answer searchers. size: those pages' impressions. effort 2. moves: visits from search. pattern: 3.
  Measure: `site_visits` to those pages with a Google or AI referrer. Bar: more than the 28 days before. Verdict: 28
  days after it ships.
- **Morning sends for first emails** (`research:2026-11-30#P-040`): queue `their-checkup` first emails to go out
  between 8 AM and noon Pacific on weekdays. reaches: the family's next contacts. size: the queue. effort 1. moves:
  replies. pattern: new. Measure: replies per first email against the last 28 days. Bar: a higher reply rate with at
  least one reply. Verdict: 14 days after it ships; December is the weakest month in Belkins' data, so write that in
  `judge_reason`. Rules: the gate, the mailbox ceiling and the Never list.

### Money coaching

Weakest number this week: real visitors (none since 2026-11-17).

- **A session kit partners use with their own clients** (`research:2026-11-30#P-037`): a one-page printable lesson
  (the per-paycheck guide, a worksheet, the site link) that a partner office's own coach or adviser can run, offered
  in replies to partners who already answered. reaches: clients of partner offices. size: partners with a reply in
  `outreach_orgs`. effort 2. moves: real visitors and applications. pattern: partnership. Measure: real visitors
  arriving with the kit's tagged link. Bar: 10 real visitors in 28 days. Verdict: 28 days after the first kit goes.
  Rules: cold partner mail is off; replies in existing threads only; the compliance lint.
- **Question-matched headings on the rent-hours page** (`research:2026-11-30#P-028`): headings as the questions
  people search, answered in the first sentence, figures as text. Adds to P-010, already handed off. reaches: Las
  Vegas searchers. size: the page's impressions. effort 1. moves: real visitors. pattern: data-story. Measure:
  `report.rentHours28d` realVisitors with a Google or AI referrer. Bar: the page's own bar (10 in 28 days). Verdict:
  on its date, 2026-12-17.

### Clean Streets

Weakest number this week: human replies to cold letters.

- **A year-end note to past givers, with a Dec 31 reminder** (`research:2026-11-30#P-029`): one note in mid-December
  and one on Dec 31 to past one-time givers and lapsed patrons, naming the blocks their gift paid for and offering
  the monthly patron link. reaches: past givers. size: givers in PayPal and lapsed patrons in Patreon. effort 1.
  moves: patrons and gifts. pattern: new. Measure: new patrons and one-time gifts Dec 1 to 31 against Nov 1 to 30.
  Bar: more of either. Verdict: 2027-01-07. Rules: `inbox-processor` sends; the Clean Streets Gmail only; sender
  rules.
- **A Patreon gift link for patrons to give** (`research:2026-11-30#P-018`): in the December patron note, one Patreon
  gift membership link a patron can give to a neighbour (annual price, no auto-renew). reaches: patrons and their
  neighbours. size: current patrons. effort 1. moves: patrons. pattern: referral. Measure: gift memberships redeemed,
  and gift recipients who become paying patrons by the gift's end. Bar: one redeemed. Verdict: 2027-01-07 for
  redemptions; conversions read when the gifts end. Rules: Patreon's gift rules; check the help page first (it
  blocked our reader).

### Pipsqueak

Weakest number this week: SLP accounts (none yet; the email channel opens today and the app is not live).

- **Set the cold-email lane's cut date and bar before the first send** (`research:2026-11-30#P-034`): write in
  `experiments.json` the reply rate and date at which first emails stop, and count delivery from the provider's
  delivered events, not acceptance. reaches: the SLP prospects. size: the prospect list. effort 1. moves: honest
  verdicts on GTM-001. pattern: measurement. Measure: human replies per delivered first email. Bar: the threshold
  written before sending. Verdict: on GTM-001's date. Rules: no guessed addresses; plain punctuation.
- **Lead with "free for your own caseload"** (`research:2026-11-30#P-038`): 30% of teachers buy apps themselves
  (EdWeek), so the first line says an SLP can start alone, with no district purchase. Joins GTM-005. reaches: SLP
  prospects. size: the queue. effort 1. moves: accounts per first email. pattern: new. Measure: accounts within 14
  days of a first email. Bar: GTM-005's bar. Verdict: 2026-12-18.
- **A search-results asset once the app is live** (`research:2026-11-30#P-033`): as for the apps, through
  `app-release`.

## Results back

- **Pipsqueak GTM-006, "Ask each yes for one colleague"** (`research:2026-11-23#P-021`): trying since 2026-11-27,
  verdict 2026-12-18 (moves to 14 days after the first yes). No yes yet, because sending opens today.
  [register](https://github.com/astrojams1/pipsqueak/blob/main/marketing/gtm/experiments.json)
- **Apps, Vegas Microworks, money coaching, Clean Streets:** no item tagged `research:` yet. The first brief landed on
  Nov 26, after most weekly Invent steps; this week's Invent steps are the first to read it.
- No practice is kept or retired yet.

## Questions for next week

1. **Did our pages move in the November core update?** Read from Dec 1. Has the December update started?
2. **Do iOS 27 search-results assets change tap-through?** Any first-hand result with App Store Connect numbers.
3. **Do custom Shorts covers change reach?** Our own experiment, plus any published comparison.
4. **A pooled rule for youtube-growth:** should retirement need the pooled test, not three single strikes? Find a
   published rule for before-and-after counts with no control group.
5. **Year-end giving:** GivingTuesday 2026 results (Dec 1) and any small-nonprofit year-end email result.
6. **Warm intros for local businesses:** still no measured chamber or merchant-group case. Look for SBDC or BID data.
7. **ASHA primary data on SLP paperwork and tools,** from a readable copy.
8. **A beat-matched pitch with a control group,** for small apps or local data stories.
9. **Agents running outreach:** any case where an agent's cold or warm email beat zero replies, with method.
10. **Studio 053's Dec 1 follow-up:** what changed for a new local site after links and reviews.
