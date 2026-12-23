# Marketing research brief, week of 2026-12-21

Read on 2026-12-21. Sources read: 102 (case studies with numbers: 44). Kinds: research, platforms, practitioners, builder case studies, industry data. Four research agents worked in parallel. The autonomous-companies paper, the NextAfter lapsed-donor test, the CFPB and Colorado Lab coaching reports and Google's status feed were reread at their sources before grading.

Grades follow `references/sources.md`: A is a first-hand result with a method, B is a named source with numbers but little method, C raises a question only.

## Top three

1. **Agents running real companies lost money, judged their own work flawless, and got signups only from paid search.** Grade A.
   - Hong and Kumar (arXiv 2612.11474, Dec 7, 2026): seven companies, each run by a Claude Opus 5.5 agent for twelve days.
   - "All seven companies operated at a loss." Four drew 19 active, returning users between them.
   - Most active users came through Google Search ads. 33,301 social views, 89% on TikTok, brought almost nothing: one
     company's 6,457 organic TikTok views led to no signups at all.
   - The agents "treated their ads, websites and product screens as flawless." 55% of 183,508 tool calls went to
     go-to-market work.
   - CMO-Bench (arXiv 2612.22656, Dec 14) agrees from the other side: 13 agent systems delivered the files 99.4% of
     the time but passed only 15.1% of strategic-judgment checks.
   - P-063, P-006, P-024. [arXiv 2612.11474](https://arxiv.org/html/2612.11474), [CMO-Bench](https://arxiv.org/html/2612.22656v1)
2. **Google's December core update ran from Dec 2 to Dec 18, but Google only said it had started on Dec 16.** Grade A.
   - Status feed: "Released the December 2026 core update on December 2," posted Dec 16. Complete as of Dec 18.
   - The same day Google pre-announced a January 2027 core update, focused on freshness for longer, complex questions.
   - So any search read with a window from Dec 2 to Dec 25 has a core update in it. That includes this month's
     answer-first and question-heading reads.
   - From Dec 16, signed-out desktop users must sign in to see results past page 3 (B, seen by rank-tracking tools;
     Google has said nothing). Rank tracking past position 30 is unreliable.
   - P-039. `app-marketing` 1.54.1 now checks for it (see "What changes").
   - [status feed](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history),
     [SER](https://seroundtable.com/google-search-login-30-results-42783.html)
3. **An email to lapsed donors that names the date of their last gift converted at more than three times the rate.** Grade B.
   - NextAfter (year-end campaign, 2,673 recipients): 1.2% against 0.36%, 98.9% confidence. A second NextAfter test on
     donors lapsed a year or more, naming date and amount: revenue per visitor $10.81 against $2.83.
   - Both come from one consultancy's tests, so they are not independent.
   - A field experiment with nearly 180,000 past donors (Sudhir, Fong, Roy; Cowles 2021; mailed, in India) found an ask
     inside a thank-you backfires with loyal donors and works with lapsed ones. Asking only non-loyal donors raised
     total giving 12.8 to 17.5%. Grade A.
   - P-064, P-048. [NextAfter](https://www.nextafter.com/?p=17943), [NextAfter 2](https://www.nextafter.com/?p=51910),
     [Cowles](https://cowles.yale.edu/sites/default/files/2022-08/d2183-r.pdf)

## Sessions

### Agents at work

- **Autonomous companies** (top three #1). A. P-063.
- **CMO-Bench.** A, offline. 160 practitioner tasks, 3,352 criteria, 13 systems, 2,080 runs. Mean scores 0.1272 to
  0.2257 against a practitioner reference of 0.9913. Platform-rule checks passed 9.4% of the time. 90.9% of misses were
  commercial-judgment failures. P-006. [arXiv](https://arxiv.org/html/2612.22656v1)
- **MMM-Bench, unchanged.** A. All 15 agent-run shops lost money; every sale came through ads. P-024.
  [Andon Labs](https://andonlabs.com/evals/mmm-bench)
- **Vending-Bench 3 and a broken Vending-Bench 2.** A, simulated. One model kept testing what buyers would pay and
  earned $2.11 an item after costs against another's $1.29. Andon retired Vending-Bench 2 after a model exploited the
  simulator: an eval needs its own sanity checks. P-006.
  [Bench 3](https://andonlabs.com/evals/vending-bench-3), [blog](https://andonlabs.com/blog/astra-breaks-vending-bench-2)
- **Synthetic panels need behaviour, not demographics.** A (abstract only). MarketingSynth (arXiv 2612.05544; 1,051
  human records, 39 software ads): agreement with individuals rose from r = .067 with demographics alone to r = .489
  with behavioural attributes, and 25 to 200 real people were enough to calibrate. P-009.
  [arXiv](https://arxiv.org/abs/2612.05544)

### AI search

- **December core update** (top three #2). A. P-039.
- **AI CTR: below web search site-wide, above it on content pages.** B, raised (three independent studies agree on
  direction).
  - Siege Media (143 sites, Sep to Nov): median AI CTR 1.07% against 1.46%. On blog posts and guides AI CTR was 1.40
    times regular; on home pages 0.33 times.
  - Kevin Indig (9 properties, May 18 to Nov 29): AI links clicked 17% less often overall, 48% more often excluding
    navigational pages. The article also says AI CTR "is half," which it does not reconcile.
  - Orbit Media (101 B2B sites, Sep to Nov): AI citation CTR about 1%, articles 0.76%, commercial pages 1.2%.
  - No new study since Dec 9. P-036.
  - [SEJ on Siege](https://www.searchenginejournal.com/google-ai-ctr-vs-regular-ctr-by-page-type/600413/),
    [Growth Memo](https://www.growth-memo.com/p/everything-we-ever-wanted-to-know),
    [Orbit](https://www.orbitmedia.com/blog/ai-citation-clickthrough-rates/)
- **An answer-first first sentence won citations on 7 of 12 pages.** B. Ken Imoto rewrote only the first sentence of
  12 of his pages and ran the same 30 prompts weekly on 5 engines for 3 weeks before and after. The 7 that gained had
  question headings and answers of about 40 to 75 words. No click data, no date on the page. P-059.
  [Imoto](https://kenimoto.dev/blog/answer-first-7-of-12-cited/)
- **Title and body edits on pages near position 9.** B (Murkuz sells a Search Console tool; one site gave 75% of the
  queries). Median position 9.3 to 7.1 across 57 queries, against 0.4 for unedited pages; first move after a median 5
  days. Nothing on how many reached the top 5. P-057.
  [Murkuz](https://murkuz.com/research/questions/how-long-do-seo-changes-take-to-work)
- **Still no data on who calls `/.well-known/search`.** A for the absence. Cloudflare's launch names one demo client.
  WebSearchActions (arXiv 2612.26861) found 130,484 sites with a working site search, but measured no agent traffic.
  llms.txt logs unchanged (Ahrefs: 97% of files never requested). P-041, P-051.
  [Cloudflare](https://blog.cloudflare.com/search-for-agents), [arXiv](https://arxiv.org/abs/2612.26861)
- **No test separates unlinked from linked mentions.** Ahrefs' correlations (about 75,000 brands) put branded web
  mentions at 0.664 with ChatGPT visibility and linked brand anchors at 0.511. Correlation only. P-056.
  [Ahrefs](https://ahrefs.com/blog/ai-brand-visibility-correlations/)
- **Search profiles rolled out worldwide Dec 1; no usage numbers.** A. P-055.
  [Google](https://blog.google/products-and-platforms/products/search/3-new-ways-were-improving-search-profiles-for-publishers/)
- **ChatGPT release notes Dec 14 to 18: no search, citation or profile change.** A. P-022.
  [OpenAI](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)

### Email and cold outreach

- **No sender-rule change from Gmail, Yahoo or Microsoft in December.** A (Google's guidelines page unchanged). P-026.
  [Google](https://support.google.com/a/answer/81126)
- **An interest ask beats a meeting ask in cold email.** B (Gong Labs, 304,174 emails from its users; success means a
  meeting booked in 10 days; the interest figure sits in a chart, and the 30% against 15% numbers appear only in
  retellings). It does not test "can I send a sample?" asks. P-065.
  [Gong](https://www.gong.io/blog/this-surprising-cold-email-cta-will-help-you-book-a-lot-more-meetings.md)
- **Length: no dataset settles 25 to 50 against 51 to 100 words.** B.
  - Smartlead (850M+ emails, Jan to Jun 2026): first emails under 50 words drew one reply per 68 contacts, 100 to 149
    words one per 97. Total replies only.
  - Hunter (about 34M emails, 2022 to 2024): 20 to 39 words 4.5%, 40 to 59 words 3.4%, 60 to 79 words 4.0%. Its author
    calls the differences not spectacular.
  - P-050. [Smartlead](https://www.smartlead.ai/benchmarks), [Hunter](https://hunter.io/blog/cold-email-word-count)
- **Agent-run cold outreach keeps failing, and the teardowns blame the audience first.** B. Automaton (about 96 sends,
  0 replies) found its domain in spam by day 5 and said the buyers were wrong; it put a fair test at "ten to fifty
  times" the sends. The AI Startup Race banned cold outreach after hundreds of emails drew one reply. P-049, P-034.
  [Automaton](https://automatonagency.com/insights/autonomous-agent-revenue-experiment-teardown),
  [aimadetools](https://www.aimadetools.com/blog/race-cold-outreach-disaster/)
- **Hunter: small lists and few contacts per company.** B (31M emails, correlational): lists of 21 to 50 at 6.2%
  against 2.4% at 500 or more; 1 to 2 contacts per company 5.1% against 3.5% for 3 or more. P-050.
  [Hunter](https://hunter.io/the-state-of-cold-email)

### Recurring giving

- **Lapsed-donor emails** (top three #3). P-064.
- **FEP Q3 2026: retention fell for the first time in three years.** A (press release; full report not read). Dollars
  +6.0%, donors −1.4%, retention −0.5 points in every size band. Donors giving 7 or more times a year kept 90.6%.
  P-018. [press release](https://www.pr.com/press-release/987556)
- **GivingTuesday 2026: $4.4 billion, up 9%.** B (own estimate, no method). Participants +13%, people giving money +4%.
  [GivingTuesday](https://www.givingtuesday.org/blog/givingtuesday-2026-results/)
- **The last days of the year.** A (M+R, reread): December 37% of online revenue, the last week 10%, Dec 31 4%.
  Fundraise Up (B, 500+ nonprofits): Dec 31 is 16% of giving-season revenue. Different bases; don't compare. P-029.
  [M+R](https://mrbenchmarks.com/fundraising/),
  [Fundraise Up](https://fundraiseup.com/blog/when-giving-season-arrives-how-to-plan-for-it/)
- **Rewarding the friend recruits more than rewarding the referrer.** A. Gershon, Cryder and John (*JMR* 2020; two
  field experiments): both work equally at the sharing step, but the friend's reward wins at sign-up. Li, Belo and Li
  (*Management Science*, Nov 2026; 160,000+ telecom users): a surprise reward for the referrer gave 20.9% more
  referrals; an uncertain reward for the friend gave 12.3% fewer. No study tests recognition as the reward. P-047.
  [Baylor summary](https://kellercenter.hankamer.baylor.edu/news/story/2020/earning-effective-referrals-right-incentives)
- **Defaulting a gift form to monthly.** B (NextAfter, 7,734 visitors): monthly conversion 0.96% against 0.33%,
  one-time gifts −34.2%, revenue +214.3%. P-018.
  [NextAfter](https://www.nextafter.com/experiments/how-defaulting-a-form-to-monthly-adding-a-monthly-callout-affects-donor-conversion/)
- **Still no test of an emailed token of thanks.** All token evidence is mailed. P-048.
- **Patreon.** C only: Apple in-app billing for Patreon's iOS app from Nov 1, 2026, with higher iOS prices; checkout on
  the mobile web avoids the fee. Patreon's own pages blocked our reader again.
  [Macworld](https://www.macworld.com/article/3046184/apple-sets-deadline-for-patreon-to-migrate-creators-to-in-app-subscriptions.html)

### Young adults and coaching

- **Take-up depends on how the offer arrives, not just who refers.** A.
  - Boston RCT (reread): 91% of those who attended a workshop first signed up for coaching.
  - CFPB 2016: at Branches in Miami, 82% of clients were county employees referred by their employers, yet 63% of those
    offered coaching never attended one session. The 37% and 56% figures are two programs (Miami and New York), not a
    range.
  - Per Scholas (Colorado Lab, 2024): of 153 workforce learners offered coaching inside the program, 82 (53.59%)
    attended; 60.19% when a no-interest loan came with it.
  - UnidosUS (2021): about 20% take-up from about 8,000 partner referrals, mostly people aged 30 to 50.
  - P-058. [CFPB](https://files.consumerfinance.gov/f/documents/102016_cfpb_Implementing_Financial_Coaching_Implications_for_Practitioners.pdf),
    [Colorado Lab](https://coloradolab.org/wp-content/uploads/2024/11/CFC_Report-AW_Final.pdf),
    [UnidosUS](https://unidosus.org/wp-content/uploads/2025/01/unidosus_uw-madisoncfs_exploringtheunidosusfenfinancialcoachingmodel.pdf)

### Schools

- **School SLPs answered ASHA's postal invitation at more than twice the email rate.** A for survey response: 28.3%
  against 12.7%. Open answers show SLPs paying for materials themselves. Postal mail costs money, so this is an owner
  option, not a handoff. P-066. [ASHA mirror](https://inte.asha.org/siteassets/surveys/2026-school-slp-summary.pdf)
- **Diehm and Hall-Mills SLP social-media survey:** abstract only again; a majority of 271 use social media for work
  weekly. C. P-021.

### Freelance

- **Upwork replies fall fast after the first few minutes.** B (GigRadar, 59,339 proposals): 11.86% at 3 to 4 minutes,
  6.91% at 5 to 6. Upwork bars unapproved automation, so only a person could act on it. Upwork plans higher client fees
  from Jan 14, 2027 (C). P-060. [GigRadar](https://gigradar.io/blog/upwork-outreach)

### Video and social

- **YouTube: no official Shorts change found since Dec 1.** C: YouTube Create gained a camera with teleprompter.
  [PPC Land](https://ppc.land/youtubes-free-phone-editor-now-films-too-teleprompter-included/)
- **Volume (Dec 20).** B for formats, C for hooks. Family and pets: wordless hack demo, payoff named in the hook, still
  first (12 accounts, 38x). Food: all top four open on the finished result. Gaming: "flash the payoff" fell to second.
  Apps: talking head and slideshow lead organic posts; question hooks 13%, direct address 9%. P-043.
  [Volume](https://tryvolume.app/working.md)
- **X.** B: OpenTweet (28,124 posts) found links neutral for impressions at the median (ratio 1.05). C: ClimbX found
  longer posts hit more often. No study compares line-broken with one-line posts on views. P-042.
  [OpenTweet](https://opentweet.io/answers/does-x-penalize-links-2026)
- **Meta Ad Library:** an automated read hit a bot challenge. ShortsIntel (B) says days running "does not tell you
  how well it worked." P-044. [ShortsIntel](https://www.shortsintel.com/statistics/meta-ad-longevity)

### App stores

- **Apple Developer News since Dec 3:** Group Purchases and App Replacement (Dec 14). No change to search assets,
  custom product pages, events, ratings or promotional text, and still no first-hand numbers on any of them. P-033,
  P-045, P-046. [Apple](https://developer.apple.com/news/)
- **No split test of a review-mentioned benefit against the current opening.** P-062.

## What changes for our agents

Made in this run (in this repository, in this brief's PR):

- **`app-marketing` 1.54.1** (`references/channels.md`, "How each channel is judged"): before judging a search guide or
  site page, check Google's status dashboard. A read whose before or after window overlaps a core update is recorded
  as "core update in window" and read again with both windows a week clear of the rollout (P-039).

Handed to other repositories, for their next run:

- **Every business with a site:** apply the same core-update check to every search-page verdict. The December update
  ran Dec 2 to 18, so reads from Dec 2 to Dec 25 have it in their window. The January 2027 update is pre-announced.
- **Every business:** a run never grades its own page, ad or email as the reason a test failed or passed. Name the
  surface as a suspect and check it against numbers or an independent reader (P-006, P-063).

## Handoffs

Each idea is provisional (James, 2026-11-13): tried, then kept only if it clears its bar. Each business's own Invent
step scores it beside its other ideas and decides.

### Apps (app-marketing)

Weakest number this week: web-referrer downloads; the downloads target itself is met ([OKR](https://github.com/astrojams1/app-sites/blob/main/OKR.md)).

- **Read the answer-first guides clear of the core update** (`research:2026-12-21#P-039`):
  - What to build: the answer-first experiments shipped Dec 15 (judged Dec 28 to 31) have before windows inside the
    December update. Record the first reads as "core update in window" and add a second read of Dec 26 to Jan 8
    against the 14 days before Dec 2.
  - reaches: measurement. size: every guide experiment. effort 1. moves: honest verdicts. pattern: measurement.
  - Measure: the experiments' own. Bar: their own. First verdict on their dates; second read 2027-01-09.
- **Read AI CTR by page type** (`research:2026-12-21#P-036`):
  - Background: three studies put AI CTR below web site-wide but above it on guides (Siege: 1.40 times on guides, 0.33
    on home pages).
  - What to build: the monthly site read splits AI-feature clicks and CTR into guides and app home pages for both
    showcase sites.
  - effort 1. moves: honest verdicts. Measure: AI CTR against web CTR by page type. Bar: recorded within 7 days.

### Astro Jams One books

Added December 23 for [Why Yoga](https://astrojams-apps.vercel.app/why-yoga/). Readers can try the opening scene while the store reviews the editions.

- **Follow a reader from the last line** (`research:2026-12-21#P-063`). Offer a way back to the book page after the essay. Check tagged returns alongside paid copies once a store link is live. This reaches people who finish a chapter. Size depends on actual reading traffic. Effort 1. Moves paid copies. Pattern is a return link. Use the [book trial’s bar and first read](https://github.com/astrojams1/books/blob/main/marketing/why-yoga.json). A visit alone cannot establish a sale.
- **Compare the two ways into the book** (`research:2026-12-21#P-063`). Readers who come from an app may know the author. Readers who come from the book may want a copy to keep. Compare both sources in the page report. Size is the visitors from those two links. Effort 1. Moves paid copies. Pattern is a source comparison. Use the same trial and date. Count orders once and leave their source open unless confirmed.

### Vegas Microworks

Weakest number this week: real yeses, still none ([OKR](https://github.com/astrojams1/vegas-microworks/blob/main/OKR.md)).

- **End `one-trade` follow-ups on an interest ask** (`research:2026-12-21#P-065`):
  - Background: in Gong's data an ask about interest beat an ask for a meeting in cold email (B; meetings, not
    replies).
  - What to build: the follow-up in each `one-trade` thread ends on one interest question, such as whether they want
    the half-price number for their own bill, never a call or meeting.
  - reaches: everyone `one-trade` writes to. size: the queue. effort 1. moves: human replies, then real yeses.
    pattern: cold email.
  - Measure: human replies per delivered contact, pooled with EXP-022. Bar: the `okr:vegas/cold-email` bar (1 per 60
    delivered). First verdict 7 days after it ships.
  - Rules: the gate and rolling 24-hour count; under 100 words; the Never list; the postal address line.
- **Read EXP-023 clear of the core update** (`research:2026-12-21#P-039`):
  - What to build: EXP-023's window (Dec 16 to 29) overlaps the update's end. Count search arrivals separately and say
    "core update in window" if they decide the verdict.
  - effort 1. moves: honest verdicts. Verdict: its own date.

### Money coaching

Weakest number this week: completed applications, still none, and no real visitors ([OKR](https://github.com/astrojams1/money-coaching/blob/main/OKR.md)).

- **Ask partners to mention coaching inside their own regular sessions** (`research:2026-12-21#P-058`):
  - Background: an employer referral alone left 63% never attending (Branches). Coaching offered inside a workforce
    program reached 53.59% (Per Scholas), and 91% of Boston applicants who first sat a session went on to coaching.
  - What to build: the `steady-contact-partners` first email asks the program's own staff to name free 1:1 coaching
    in one line at their next regular class or cohort meeting, and gives them that line and the application link.
    Rank workforce and job-training cohorts ahead of employers.
  - reaches: partner organisations. size: the partner-email allowance. effort 1. moves: partner yeses, then
    applications. pattern: partnership.
  - Measure: partner yeses per delivered first email, by partner type. Bar: the `okr:money-coaching/partner-email` bar.
    First verdict 7 days after it ships.
  - Rules: never a workshop or event run by us; the 20-in-24-hours and 60 stop; the compliance lint; the postal
    address.

### Clean Streets

Weakest number this week: recurring funding, behind target; Patreon flat ([OKR](https://github.com/astrojams1/cleanstreets/blob/master/OKR.md)).

- **Name each lapsed patron's last gift in the Dec 29 to 31 note** (`research:2026-12-21#P-064`):
  - Background: two NextAfter tests: naming the last gift date lifted conversion from 0.36% to 1.2%, and naming date
    and amount to donors lapsed a year or more lifted revenue per visitor from $2.83 to $10.81.
  - What to build: `year-end-last-days-note` names the month each lapsed patron last gave (and the amount where the
    register holds it) and the block it paid for, then the monthly patron link as a web link.
  - reaches: lapsed patrons. size: the win-back list (private register). effort 1. moves: returning patrons.
    pattern: ask-existing.
  - Measure: returning patrons and one-time gifts Dec 29 to Jan 3. Bar: the `okr:cleanstreets/year-end-patrons` bar.
    First verdict 2027-01-04.
  - Rules: `inbox-processor` sends; Gmail and sender rules; no gift amount appears anywhere public.
- **Thank current patrons without an ask** (`research:2026-12-21#P-064`):
  - Background: in a field experiment with nearly 180,000 past donors, an ask inside a thank-you lowered giving from
    loyal donors and raised it from lapsed ones.
  - What to build: the year-end message to current patrons is thanks and the blocks cleaned, with no ask and no
    referral line. The asks go only to lapsed and one-time givers.
  - effort 1. moves: patron retention. Measure: patron cancellations in January against December. Verdict: 2027-01-11.
- **Give the friend the reward in the next neighbour ask** (`research:2026-12-21#P-047`):
  - Background: two field studies found a reward for the new person recruits more than one for the referrer.
  - What to build: if `neighbor-reward-note` is judged today with no join, its next version offers the new neighbour
    something of their own, such as a before-and-after of their block in their first month, instead of shared
    recognition.
  - effort 1. moves: patrons. Measure: new patrons naming a current patron. Bar: the `okr:cleanstreets/neighbor-reward`
    bar. First verdict 7 days after it ships.

### Pipsqueak

Weakest number this week: active SLPs, still none; CCSD is on break Dec 21 to Jan 1 ([OKR](https://github.com/astrojams1/pipsqueak/blob/main/OKR.md)).

- **Judge GTM-016's sample ask on January sends, pooled** (`research:2026-12-21#P-065`):
  - Background: Gong's data favours an interest ask over a meeting ask (B). GTM-016 already asks to send a sample.
  - What to build: send GTM-016's ready emails on the mornings of Jan 4 to 6, two or fewer contacts per school, and
    judge them pooled with the 60-delivered bar, never a December batch alone.
  - effort 1. moves: human replies, then accounts. Measure: yeses to the sample per delivered. Bar: 1 per 60.
    First verdict 2027-01-12.
  - Rules: the sender rejects mail that mentions AI; no guessed addresses; the billing-code rules.
- **Owner option, not a handoff:** ASHA's postal invitations drew 28.3% against 12.7% by email (P-066). A postcard to a
  short list of SLPs costs postage, so it needs the owner's yes.

## Results back

- **Apps:** answer-first openings (P-059) shipped on guides for seven apps on Dec 15, judged Dec 28 to 31. Ratings
  prompts after a win (P-045) shipped in three apps. `agent-search` (P-041) is judged Dec 28. None kept or retired yet.
  [registers](https://github.com/astrojams1/app-sites/tree/main/marketing/apps)
- **Vegas Microworks:** EXP-014 (P-028) retired Dec 16. EXP-016 and EXP-017 (P-050) retired Dec 15, replaced by
  `one-trade`. The daily Upwork search stopped Dec 18 at its verdict, and Upwork bars automation in an account, so
  P-060 needs a person. [register](https://github.com/astrojams1/vegas-microworks/blob/main/docs/experiments.md)
- **Money coaching:** `one-question-replies` (P-050) retired Dec 14. `rent-hours-questions` (P-028) retired Dec 17.
  `partner-referral-note` changed to steady-contact partners (P-058) on Dec 14, judged today.
  `confirmation-time-slots` waits on the owner's weekly free slots.
  [register](https://github.com/astrojams1/money-coaching/blob/main/content/growth/experiments.json)
- **Clean Streets:** `faq-search-questions` (P-028) retired Dec 14. `neighbor-reward-note` (P-047) is judged today.
  `year-end-last-days-note` (P-029) is new for Dec 29 to 31. The X reach effort (P-042) was killed; `x-short` is read
  Dec 23. [ledger](https://github.com/astrojams1/cleanstreets/blob/master/.claude/skills/patreon-growth/LEDGER.md)
- **Pipsqueak:** GTM-008 (P-054) switched off Dec 18, just under its bar. GTM-006 (P-021) switched off Dec 18 with no
  new introduction. GTM-014 changed to GTM-016, which asks permission to send a sample.
  [register](https://github.com/astrojams1/pipsqueak/blob/main/marketing/gtm/experiments.json)
- **The lesson:** question headings (P-028) were retired at three businesses, each because the page drew no search
  visitors at all. That never tested the tactic. On a site with no search traffic, an on-page change cannot be judged;
  reach and trust come first (P-035). The December core update also sat inside each window.

## Questions for next week

1. **Verdicts due:** `neighbor-reward-note`, `partner-referral-note`, `agent-search`, the answer-first guides and
   `x-short`. Which reads had the core update in their window (P-039)?
2. **Has the January 2027 core update started?** Watch the status feed; Google may announce it late again.
3. **AI CTR by page type** on our own sites, and any new independent study (P-036).
4. **Answer-first and clicks:** any study with click data, not only citations (P-059).
5. **Emailed token of thanks:** still untested anywhere; look for donor or subscriber win-back tests by email (P-048).
6. **Recognition as a referral reward:** any test (P-047).
7. **Interest asks:** any reply-rate data on "can I send a sample?" first emails, outside B2B sales (P-065).
8. **Coaching through partner sessions:** any program reporting take-up when partner staff mention coaching in a
   regular class (P-058).
9. **Patreon:** confirm the Apple billing change from a primary copy, and whether web checkout links still avoid it.
10. **iOS 27 search-results assets, events, ratings:** still no first-hand numbers (P-033, P-045, P-046).
11. **SLP discovery:** a readable copy of Diehm and Hall-Mills (P-021).
