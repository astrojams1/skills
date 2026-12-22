# Marketing research brief, week of 2026-12-07

Read on 2026-12-07. Sources read: 74 (some in part or from search snippets only; marked "part" or "snippet").
Case studies with numbers: 11. Kinds: research, platforms, practitioners, builder case studies, industry data.
Four research agents worked in parallel. The Gmail policy, Apple's search page and the NBER paper were rechecked at
their sources.

Grades follow `references/sources.md`: A is a first-hand result with a method, B is a named source with numbers but
little method, C raises a question only.

## Top three

1. **Gmail's own policy bans unsolicited commercial mail sent from Gmail, and a long run of zero replies is not
   enough to diagnose a delivery problem on its own.** Grade A (Google's rules, last updated Oct 20, 2026). Google's policy says not to use Gmail for
   "spam or unsolicited commercial mail". Belkins (B) counted replies per email sent. At its
   0.45% rate, independent sends would give zero replies about 84% of the time in 40 attempts and **26% in 300**
   (0.9955 raised to the number sent). The same person can get several emails. Check delivery and placement
   directly before drawing conclusions about a list or an opening line. Keep each business's counts private. P-049.
   [Gmail policy](https://support.google.com/mail/answer/16734397),
   [Belkins](https://belkins.io/blog/cold-email-response-rates),
   [Smartlead](https://www.smartlead.ai/benchmarks/state-of-cold-email)
2. **Asking a donor to bring a friend did almost nothing. A reward paid only when the friend came worked about ten
   times better.** Grade A. Sun, Gao and Jin (*Management Science* 2019, NBER w21704) randomized 80,000 past blood
   donors. With a friend request alone, 1.05% brought a donating friend. With a reward paid only if they donated with
   a friend, 10.85% did. The group reward was about four times as cost-effective as an individual reward. P-047.
   [NBER](https://www.nber.org/papers/w21704)
3. **In App Store search, an In-App Event card shows only to people who downloaded the app before. Promotional text
   does not affect rank. Ratings do.** Grade A (Apple's search page, read 2026-12-07). Searchers who never downloaded
   the app see screenshots instead of the event card. An event's own download count appears only once it reaches 5
   first-time downloads. `app-marketing` 1.45.1 now says both (see "What changes"). P-045, P-046.
   [Apple search](https://developer.apple.com/app-store/search/),
   [event metrics](https://developer.apple.com/help/app-store-connect-analytics/acquisition/in-app-events/)

## Sessions

### Email and cold outreach

- **Gmail and Yahoo sender rules.** A.
  - Every sender needs SPF or DKIM and TLS.
  - Spam reports must stay under 0.3%; Google recommends under 0.10%.
  - Google: "Don't send messages to people who didn't sign up." Yahoo warns that unsolicited commercial mail hurts
    reputation.
  - Bulk means 5,000 or more a day, so our senders are not bulk.
  - Postmaster Tools needs a verified domain, so a personal @gmail.com sender gets no data from it.
  - No Google rule change found for Nov or Dec 2026. P-026, P-049.
  - [Google guidelines](https://support.google.com/mail/answer/81126),
    [FAQ](https://support.google.com/a/answer/14229414),
    [Postmaster setup](https://support.google.com/a/answer/9981691), [Yahoo](https://senders.yahooinc.com/best-practices)
- **Benchmarks: reply rates under 1%, falling.** B (each source sells cold email; methods stated).
  - Sales.co: 1,279,153 contacts from Apr 2025 to Sep 2026. 0.83% sent a human reply and 0.25% a positive one. The
    monthly rate fell from 2.36% to 0.45%, and first emails drew 79.4% of replies.
  - Smartlead (H1 2026): median reply rate 0.74%. First emails under 50 words needed 68 contacts per reply; at 100 to
    149 words, 97. Typical bounce rate 1.54%.
  - Lemlist (C, correlational): reply rates fell with each added link and when open tracking was on. P-050.
  - [Sales.co](https://sales.co/research/cold-email-statistics), [Lemlist](https://www.lemlist.com/blog/links-in-cold-email)
- **AI-written cold email: an agent sending alone got zero, and human-written beat raw AI.** A, small sample.
  - Automaton Agency (Jul 31, 2026): a Claude Cowork agent sent about 96 emails to 25 law firms and got 0 replies.
  - Its domain was landing in spam by day five.
  - Expired logins went unnoticed while the agent kept reporting all clear.
  - Saleshandy (B, vendor, 12,000 leads in three arms):
    - Unedited AI email: 4.1% replies, 7.8% spam flags.
    - Human-written: 10.4% replies.
    - AI research plus a human writer: 14.7% replies.
  - P-005, P-049.
  - [Automaton](https://automatonagency.com/insights/autonomous-agent-revenue-experiment-teardown),
    [Saleshandy](https://www.saleshandy.com/blog/ai-vs-human-cold-emails/)
- **No paid tool is needed to check placement.** A for the tools' own rules.
  - mail-tester gives 3 free tests a day. It does not show whether Gmail puts the mail in the inbox or spam.
  - Gmail's "Show original" with Google's header tool shows authentication.
  - Sending to the business's own Gmail, Outlook and Yahoo test addresses shows the folder. P-049.
  - [mail-tester](https://www.mail-tester.com/faq), [Show original](https://support.google.com/mail/answer/29436)
- **School leaders are flooded with pitches.** B. Chalkbeat (Apr 29, 2026): five superintendents got 90 pitches from
  79 companies in one day. No data on SLPs or on December.
  [link](https://projects.chalkbeat.org/2026/ed-tech-marketing-emails-bombard-superintendents/)

### Agents at work

- **MMM-Bench: frontier agents ran real shops for 77 hours, and none made a profit.** A.
  - Andon Labs, from Nov 30, 2026: three models each ran 5 businesses with $1,000.
  - Every sale came from Google Ads; cold outreach was forbidden.
  - Best result: 11 sales from 645 clicks.
  - One model's ads account was suspended for missing verification.
  - Another filed 21 requests to humans, nearly half for tasks it could have done itself.
  - P-024. [link](https://andonlabs.com/evals/mmm-bench)
- **Agent-run messaging kept its lift over a held-out group, smaller once people stopped curating.** B (an RCT whose
  authors sell the system).
  - Jeunen et al. (arXiv 2604.08621): 8.8M inactive users over 11 months, with a 10% group that never got messages.
  - App opens rose 65.3% while people curated and 57% once the agent ran alone.
  - Days with a conversion rose only 0.3% and 0.2%.
  - The two phases ran one after the other, so time confounds the comparison. P-053.
  - [arXiv](https://arxiv.org/html/2604.08621)
- **E-Commerce Bench: no model led on every dimension of a simulated year of running a store.** A, part
  (simulation). [arXiv 2608.30730](https://arxiv.org/abs/2608.30730)

### App stores

- **Apple's search rules.** A.
  - Ranking uses text relevance (name, subtitle, keywords, primary category) and user behaviour (downloads, ratings,
    reviews).
  - Promotional text "doesn't affect your app's search ranking."
  - The ratings prompt shows at most 3 times in 365 days; ask after a completed task.
  - P-045, P-046. [search](https://developer.apple.com/app-store/search/),
    [ratings](https://developer.apple.com/app-store/ratings-and-reviews/)
- **In-App Events.** A.
  - Up to 10 published and 15 approved at a time, each up to 31 days, promoted up to 14 days before it starts.
  - Events also show in editorial picks, recommendations and event search.
  - Per-event download data appears only from 5 first-time downloads.
  - Phiture (C, an agency with no counts) saw about 50% more impressions during two events in 2021; the second event's
    download gain was slight. P-046.
  - [events](https://developer.apple.com/app-store/in-app-events/),
    [Phiture](https://phiture.com/asostack/in-app-events/)
- **The ratings prompt can bring ratings fast.** B (2017). Serial Reader got "nearly 200 new ratings" in 8 days after
  adding the system prompt, triggered after 5 or more visits. It gave no download or rank numbers.
  [link](https://mschmitt.org/blog/using-apples-new-skstorereviewcontroller/)
- **An indie developer's metadata log.** B. Lukyanov (Oct 2026), volumes scaled by an undisclosed constant:
  - Renaming SafeYourEye and changing its subtitle moved "eye strain" from 130 to 9 in the UK and from 170 to 39 in
    the US.
  - Its "20-20-20 rule" rank fell out of the top 200.
  - New installs stayed at zero.
  - His method: judge one to two weeks after release and ignore the last 2 to 3 days, which Apple backfills.
  - [link](https://dev.to/klukyanov/aso-on-my-own-apps-what-actually-moved-app-store-impressions-in-a-month-4jpi)
- **No first-hand tap-through result for iOS 27 search-results assets yet.** Apple Developer News since Nov 30 has
  only the App Store Award winners (Dec 3). P-033. [link](https://developer.apple.com/news/)

### AI search

- **Text that matches the question beats markup, now in two large studies.** A (abstracts).
  - Moore and Dunne (arXiv 2609.35077): about 2M citations across four engines. Overlap between a page's text and the
    prompt was the top page-level predictor.
  - In the same study, FAQ blocks, structured data and Core Web Vitals looked positive overall but reversed or fell to
    zero within a domain. Domain authority weighed about 6 times more.
  - This agrees with Chen and Koudas (last week). P-028.
  - [arXiv 2609.35077](https://arxiv.org/abs/2609.35077)
- **AI answer lists change from run to run.** A (abstract). Busch-Geertsema et al. (arXiv 2611.30819, 60,000
  responses):
  - The first-named item differed 32% of the time.
  - Finding a clear leader took 7 to 8 runs.
  - A close leader was found only 60% of the time, even after 25 runs.
  - P-052. [link](https://arxiv.org/abs/2611.30819)
- **llms.txt is almost never fetched by AI.** A (two log studies).
  - Ahrefs (Jun 2026, 137,210 domains): about 97% of llms.txt files got no requests at all. SEO audit tools made 21.7%
    of the requests; AI retrieval bots 1.1% and AI assistants 2.5%.
  - EZY Research (83 sites, Apr to Jul 2026):

    | Bot | robots.txt fetches | llms.txt fetches |
    |---|---|---|
    | OpenAI | 3,990 | 7 |
    | Anthropic | 3,120 | 9 |
    | PerplexityBot | 775 | 0 |
  - No log data on `/.well-known/search` endpoints.
  - P-041, P-051. [Ahrefs](https://ahrefs.com/blog/llmstxt-study/),
    [EZY](https://www.ezy.ai/research/do-ai-bots-read-llms-txt)
- **Search Console now shows clicks and CTR for AI Overviews and AI Mode.** A. Google, Dec 1, 2026, rolling out
  gradually. The report also adds query groups, shown only above 100 impressions. A companion post says Google's
  existing SEO guidance still holds. P-036.
  [link](https://developers.google.com/search/blog/2026/12/search-generative-ai-insights)
- **AI Mode does not read a page's raw JSON-LD when answering. Structured data still helps with exact prices and end
  dates.** B (slides from Search Central Live Zurich, Dec 4; presenter unnamed).
  [link](https://www.searchenginejournal.com/google-shows-how-structured-data-reaches-ai-mode-answers/600308/)
- **The November core update ended after 13 days 20 hours. The December update has no date.** A (Google Search Status
  Dashboard, and a Google spokesperson's "not imminent"). It will focus on longer, complex questions and on
  personalized results. SISTRIX found no sector pattern in the UK. P-039.
  [dashboard](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history),
  [SER](https://www.seroundtable.com/google-december-2026-core-update-42615.html),
  [SISTRIX](https://www.sistrix.com/blog/november-2026-core-update-radar-visibility-analysis/) (part)

### Local and young adults

- Whitespark 2026 (C via summaries) and Sterling Sky (C, page blocked) add nothing usable on Google Business Profile.
  Studio 053's promised Dec 1 follow-up was not found.
- **Gen Z uses AI and YouTube for money advice.** C. A Wells Fargo 2026 survey, reported by the ABA Banking Journal
  with no sample size: 38% of Gen Z used AI for financial advice and 44% relied on YouTube. It raises a question;
  it is not an idea. [link](https://bankingjournal.aba.com/2026/04/bank-surveys-find-consumers-increasingly-turning-to-ai-for-financial-advice/)

### Recurring giving

- **GivingTuesday 2026: $4.4B in US giving, up 9%.** A (GivingTuesday Data Commons, 56 data partners). Participants
  were up 13%, but people giving money were up only 4%.
  [link](https://www.givingtuesday.org/blog/givingtuesday-2026-results/)
- **December gifts are spread across the month.** B (vendor data with caveats). Neon One, 3,805 organizations:
  - 47.71% of GivingTuesday donors tracked gave again before December ended.
  - 96.5% of December donors gave on a day other than GivingTuesday or the month's last three days.
  - Recurring donors were retained at 78 to 80%, one-time donors at 32.41%.
  - 71.6% of donors surveyed want a human involved in the messages they get.
  - P-018, P-029. [link](https://neonone.com/resources/blog/givingtuesday-2026-results/)
- **FEP Q2 2026: retention 26.4%.** A, read from a press-release copy. Only 11.3% of first-time 2025 donors had
  given again by mid-2026, and donors who gave 7 or more times were retained at 90%. [link](https://www.pr.com/press-release/983077)
- **What brings lapsed donors back.** A.
  - Seed packet (Woolley and Yoon, *Psychological Science* 2024; 22,468 alumni): a postcard with a seed packet
    costing under $3, against the postcard alone. Lapsed donors were 88% more likely to give; no effect on regular
    donors. Read in coverage, not the paper; base rates not found.
  - Thank-you calls (Samek and Longfield, *AEJ: Applied* 2023; 500,000 new donors): a precisely estimated null.
  - Naming another donor's large gift (Jackson, *Voluntas* 2015; part): lapsed donors gave $14.95 more, but 4.1% fewer
    gave.
  - P-048.
  - [Chronicle](https://www.philanthropy.com/news/small-thank-you-gifts-encourage-uncommitted-lapsed-donors-to-give-study-finds/),
    [AEA](https://www.aeaweb.org/doi/10.1257/app.20210068),
    [Mercatus](https://mercatus.org/students/research/journal-articles/effect-social-information-giving-lapsed-donors-evidence-field)
- **Bring a friend.** A. Top three #2. Symbolic badges also raised referrals among about 400,000 World Community Grid
  members (A, snippet; the PDF blocked our reader). P-047.

### Schools

- **ASHA 2026 Schools Survey, read in full from a mirror.** A. 4,569 respondents, a 17.0% response rate.
  - Median caseload 50; median manageable caseload 40.
  - 89.7% regularly serve speech sound disorders.
  - Each week: 21.3 hours of direct work and 5.1 of documentation.
  - Top challenges: paperwork 73.3%, meetings 59.0%, paying for materials out of pocket 46.6%.
  - P-054. [link](https://inte.asha.org/siteassets/surveys/2026-school-slp-summary.pdf)
- **Teachers hear about classroom tech from colleagues.** B.
  - Speak Up (2022 to 2023, sample not stated): 77% learn about new technology from teachers in their school or
    district.
  - EdWeek Market Brief (2021, about 350 leaders): 64% are swayed by peers in their own system.
  - P-021. [Speak Up](https://www.tomorrow.org/how-teachers-are-learning-about-new-technologies-today/),
    [EdWeek](https://marketbrief.edweek.org/sales-marketing/testimonials-from-these-district-sources-matter-the-most-to-k-12-buyers/2022/03)
- **Where SLPs find materials.** A, snippet. In Florida and Ohio surveys, 19 to 25% of SLPs use Facebook and 15 to 18%
  use Pinterest. No data on Teachers Pay Teachers, and no case of free printables driving sign-ups.

### Measurement

- **An exact test for before-and-after counts with no control group.** A. The conditional test for two Poisson rates
  (Przyborowski and Wilenski 1940; Krishnamoorthy and Thomson 2004): given the total, the "after" count is binomial.
  In R it is `poisson.test(c(k1, k2), c(t1, t2))`; Fay's vignette works an example. At single-digit counts almost no
  week-over-week change passes, so pool weeks or apps first. P-030.
  [paper](https://userweb.ucs.louisiana.edu/~kxk4695/JSPI-04.pdf),
  [exactci](https://cran.r-project.org/web/packages/exactci/vignettes/exactci.pdf)
- **A cold-email cut rule at 0 of 60 retires angles on noise.** A (arithmetic). At 0.45 to 0.74% human replies, 0
  replies in 60 delivered happens 64 to 76% of the time. By the rule of three, 0 of 60 rules out only a rate above 5%.
  P-030, P-049.

### Video

- Nothing new from YouTube since Nov 30. Volume's Dec 6 snapshot (C, outperforming posts only): show the finished
  result first. In Gaming, flashing the payoff in the first seconds: 12 accounts, about 15x. In Family and pets,
  a hook naming the problem it solved: 12 accounts, about 35x.
  [Volume](https://tryvolume.app/working.md)

### December 12 evidence check

- **Apps.** A. Google's [December core update notice](https://status.search.google.com/incidents/AXrqxXXdtSjj3672ux7X)
  still says preannounced. The [December 8 spam update](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history)
  is separate. Keep the core-update comparison open. P-028.
- **Money coaching.** A. The [CFPB evaluation](https://www.consumerfinance.gov/data-research/research-reports/financial-coaching-strategy-improve-financial-well-being/)
  randomized access to two coaching programs. It studied clients' outcomes. To assess a partner's
  ability to bring people in, count actual applications from that partner separately. P-037.
- **Clean Streets.** A. [GivingTuesday](https://www.givingtuesday.org/blog/givingtuesday-2026-results/)
  estimates that 19.9 million of 43 million US participants gave money. The larger figure includes volunteers.
  Keep monthly gifts separate from other participation when reading the year-end effort. P-029.

## What changes for our agents

Made in this run (in this repository, in this brief's PR):

- **`app-marketing` 1.45.1** (`references/channels.md`):
  - The App Store search row drops promotional text as a ranking lever. It stays a conversion surface (P-045).
  - The holiday in-app events row says the search card reaches only past downloaders.
  - It also says Apple shows an event's own downloads only from 5 first-time downloads, so below that the verdict is
    "too few to tell" (P-046).

Handed to other repositories, for their next run:

- **Every business sending cold email from a personal Gmail** (Vegas Microworks, money coaching, Pipsqueak):
  - Check placement before a family or angle is judged: one send to the business's own Gmail, Outlook and Yahoo test
    addresses, with the folder recorded.
  - Hold bounces under 2% by checking each address before the first send.
  - Judge on pooled human replies, never on zero from a few dozen sends (P-049, P-030).
  - Gmail's policy bars unsolicited commercial mail; this report names it for the owner, who opened these lanes.
- **Every business with a site:** read the new AI Overview and AI Mode clicks in Search Console monthly, beside the
  impressions (P-036). Check whether you're cited in AI answers only over repeated runs, at least 8 per question, never
  from one check (P-052).

## Handoffs

Each idea is provisional (James, 2026-11-13): tried, then kept only if it clears its bar. Each business's own Invent
step scores it beside its other ideas and decides.

### Apps (app-marketing)

Weakest number this week: first-time downloads, behind the cycle's target ([OKR](https://github.com/astrojams1/app-sites/blob/main/OKR.md)); search brings most of them.

- **Keywords out of promotional text** (`research:2026-12-07#P-045`):
  - What to build: for the six apps in `okr:apps/search-keywords`, put the search words only in name, subtitle and
    keywords. Promotional text carries one line that converts: what is new, or the holiday event.
  - reaches: App Store searchers. size: the six apps' impressions. effort 1. moves: tap-through, then search
    downloads. pattern: store text.
  - Measure: page views per impression and search downloads, 7 days after against 7 before.
  - Bar: tap-through not lower, and more downloads after the seasonal lift.
  - Verdict: 14 days after it ships. Rules: Mac pass; `marketing.mjs promo`.
- **Judge holiday events on what Apple can show** (`research:2026-12-07#P-046`):
  - What to build: each holiday event's record names its first-time route: event search, Today-tab picks and
    recommendations. Returning users are the ones who see the search card.
  - Write the event's name as the phrase a person would search for ("snow day", "holiday levels").
  - Read Event Page Views (Unique) and App Opens. Read downloads by event only once Apple shows them (5 or more).
  - reaches: App Store browsers and searchers. size: the 4 event apps. effort 1. moves: first-time downloads.
    pattern: store features.
  - Measure: event page views and the app's first-time downloads over the window against the 14 days before.
  - Bar: the `okr:apps/in-app-events` bar (100 event page views a week combined by Dec 21).
  - Verdict: 2026-12-21.
- **Ratings prompt after a completed win** (`research:2026-12-07#P-045`):
  - What to build: Apple says ratings feed search rank and the prompt shows at most 3 times in 365 days. Trigger it
    after a completed level or task, never at launch.
  - Joins `okr:apps/ratings-prompt`. effort 2. moves: ratings, then search rank.
  - Measure: ratings gained per app. Bar: the effort's bar (5 or more across the four apps by Dec 28).
  - Verdict: 2026-12-28.

### Vegas Microworks

Weakest number this week: human replies to cold email, still none ([OKR](https://github.com/astrojams1/vegas-microworks/blob/main/OKR.md)).

- **Placement check before the next family is judged** (`research:2026-12-07#P-049`):
  - What to build: before `bill-check` (EXP-016) is judged, send its first email to the business's own Gmail, Outlook
    and Yahoo test addresses. Record the folder each lands in, and run mail-tester once.
  - reaches: everyone `bill-check` writes to. size: the 19-a-day queue. effort 1. moves: honest verdicts.
    pattern: measurement.
  - Measure: the folder per provider in `docs/experiments.md`.
  - Bar: inbox at all three. If it lands in spam, a family's zero replies says nothing about its words.
  - Verdict: before EXP-016's first read.
  - Rules: the gate, the mailbox ceiling, the Never list. Gmail's policy on unsolicited commercial mail is in the
    report for James.
- **First emails under 50 words, no link, no tracking** (`research:2026-12-07#P-050`):
  - What to build: `bill-check` already carries no link. Cut its body to under 50 words, ending on the one question.
  - Smartlead: first emails under 50 words needed 68 contacts per reply; at 100 to 149 words, 97.
  - reaches: the next contacts. size: the queue. effort 1. moves: replies. pattern: new.
  - Measure: human replies per delivered first email, pooled.
  - Bar: the `okr:vegas/cold-email` bar (1 per 60 delivered).
  - Verdict: EXP-016's date. Rules: the postal address line stays.
- **Bounces under 2%** (`research:2026-12-07#P-049`):
  - What to build: drop any address whose domain has no MX record, or that came from a guessed pattern, before it
    is queued.
  - effort 1. moves: sender standing.
  - Measure: bounce rate per family. Bar: under 2% (last family was above it). Verdict: 14 days after it ships.

### Money coaching

Weakest number this week: real visitors (none since Nov 17) and applications (0).

- **Don't count llms.txt as reach** (`research:2026-12-07#P-051`):
  - Two log studies found AI bots almost never fetch llms.txt. When `coaching-search-answers` is read on Dec 13,
    judge it only on real visitors and the free-offer page's Search Console impressions. Name llms.txt as "no
    measured effect expected".
  - Spend the next site hour on question-matched text (P-028) on the application page.
  - reaches: Google and AI searchers. size: the application page's impressions. effort 1. moves: real visitors.
    pattern: data-story.
  - Measure: real visitors with a Google or AI referrer. Bar: the channel's bar (10 in 7 days).
  - Verdict: 2026-12-13.
- **Short partner emails that ask one question** (`research:2026-12-07#P-050`):
  - What to build: partner first emails under 80 words, plain text, no tracking. Put the link only in the reply to a
    yes, and end on one question ("Would your young adults want this?").
  - reaches: the partner organisations. size: the 20-a-day allowance. effort 1. moves: partner yeses.
    pattern: partnership.
  - Measure: human replies per delivered first email.
  - Bar: the `okr:money-coaching/partner-email` bar.
  - Verdict: 2026-12-14.
  - Rules: the 20-in-24-hours and 60 stop, the compliance lint, the postal address.
- **Placement check on the personal Gmail** (`research:2026-12-07#P-049`):
  - What to build: one test send to the business's own Outlook and Yahoo addresses before the first partner batch,
    with the folder recorded. Hold bounces under 2%.
  - effort 1. moves: honest verdicts.
  - Measure: the folder per provider. Bar: inbox. Verdict: before the first read.

### Clean Streets

Weakest number this week: Patreon patrons, flat since early November ([OKR](https://github.com/astrojams1/cleanstreets/blob/master/OKR.md)).

- **"Bring one neighbor" with a thank-you that needs both of you** (`research:2026-12-07#P-047`):
  - Background: a bare friend request moved 1.05% of donors; a reward paid only when the friend came moved 10.85%.
  - What to build: in the December note to current patrons, offer a recognition both people get only when the
    neighbour joins. For example: both names on the next field update for their block, and the block photographed
    that week.
  - The study's reward was material and ours is symbolic, so this is a provisional transfer.
  - reaches: current patrons and their neighbours. size: current patrons (private register). effort 1. moves: new patrons. pattern: referral.
  - Measure: new patrons naming a current patron.
  - Bar: the `okr:cleanstreets/year-end-patrons` bar (2 new or returning by Dec 21).
  - Verdict: 2026-12-21.
  - Rules: field-updates' privacy rules; a name is shown only with that person's yes.
- **A small token in the win-back note, not a call** (`research:2026-12-07#P-048`):
  - Background: a gift costing under $3 made lapsed donors 88% more likely to give, and thank-you calls did nothing.
  - What to build: each former patron gets a before-and-after photo of a block their pledges paid for,
    with the patron link.
  - Untested: whether a digital token works like a mailed one.
  - reaches: former patrons. size: former patrons (private register). effort 1. moves: returning patrons. pattern: ask-existing.
  - Measure: returning patrons by Dec 31. Bar: the same effort bar. Verdict: 2026-12-21, then 2027-01-07.
  - Rules: `inbox-processor` sends; sender rules.

### Pipsqueak

Weakest number this week: active SLPs and human replies, both still none ([OKR](https://github.com/astrojams1/pipsqueak/blob/main/OKR.md)).

- **Lead with paperwork time and speech-sound work** (`research:2026-12-07#P-054`):
  - Background: ASHA 2026 found paperwork is the top challenge for 73.3% of school SLPs, and 89.7% regularly serve
    speech sound disorders.
  - What to build: the next cold-email angle's first line names the paperwork Pipsqueak saves. The free printables
    in `okr:pipsqueak/slp-communities` start with articulation sets for speech sound disorders.
  - reaches: Clark County SLPs. size: the queue. effort 1. moves: replies, then accounts. pattern: new.
  - Measure: human replies per delivered first email, pooled across angles. Bar: the cold-email bar. Verdict: 2026-12-18.
- **Read the cut rule as pooled, and check placement first** (`research:2026-12-07#P-049`):
  - Background: 0 replies in 60 delivered happens 64 to 76% of the time at benchmark rates, so the cut tells angles
    apart only when a reply comes.
  - What to build: keep rotating angles as the rule says, but judge `okr:pipsqueak/cold-email` on all angles pooled.
  - Run one placement check (own Gmail, Outlook, Yahoo), and include a district address if a friendly contact will
    say where the mail landed.
  - effort 1. moves: honest verdicts. pattern: measurement.
  - Measure: pooled human replies per delivered. Bar: 1 per 60 pooled. Verdict: 2026-12-18.
  - Rules: no guessed addresses; CCSD winter break Dec 21 to Jan 1.
- **Warm intros inside the district first** (`research:2026-12-07#P-021`):
  - Background: 64% of school leaders are swayed by peers in their own system.
  - What to build: ask the Bonner pilot SLP and each warm contact for one Clark County colleague by name.
  - Joins `okr:pipsqueak/warm-intros`. effort 1. moves: active SLPs.
  - Measure: introductions. Bar: 2 by Dec 14. Verdict: 2026-12-14.

## Results back

- **Apps:** 13 apps logged a question-heading idea (P-028), and 8 logged a search-results asset idea (P-033). All are
  still `new`, `open` or `idea`, with none shipped yet. The `agent-search` experiment (P-041) is judged 2026-12-28.
  This week's llms.txt log studies (P-051) say to expect little from llms.txt; the endpoint has no data either way.
  [registers](https://github.com/astrojams1/app-sites/tree/main/marketing/apps)
- **Vegas Microworks:** EXP-014, the software quote comparison (P-028), has run since Dec 2 and is read Dec 15. The
  P-028 headings idea as handed off waits for page-level query data.
  [register](https://github.com/astrojams1/vegas-microworks/blob/main/docs/experiments.md)
- **Money coaching:** `rent-hours-questions` (P-028) is running, with its verdict on 2026-12-17. `partner-session-kit`
  (P-037) is in the backlog. [register](https://github.com/astrojams1/money-coaching/blob/main/content/growth/experiments.json)
- **Clean Streets:**
  - `faq-search-questions` (P-028) shipped and is judged 2026-12-14.
  - `year-end-giver-note` (P-029) is new under `okr:cleanstreets/year-end-patrons`.
  - `patreon-gift-link` (P-018) is an option waiting on James to create the link.
  - The [field updates ledger](https://github.com/astrojams1/cleanstreets/blob/master/.claude/skills/field-updates/LEDGER.md)
    records an inconclusive Dec 9 read of `x-short` (P-042). Both groups were below the sample goal. Read again Dec 16.
  - [ledger](https://github.com/astrojams1/cleanstreets/blob/master/.claude/skills/patreon-growth/LEDGER.md)
- **Pipsqueak:**
  - GTM-001's preset cut (P-034) fired with no human reply. That is the practice working as written: the cut
    was set before sending. At these counts it says nothing about the angle (P-049).
  - GTM-006 (P-021) is due Dec 18. GTM-007 (P-038) stopped Dec 9 because it repeated a first line.
    It ended before the test could establish the effect of the offer.
  - [register](https://github.com/astrojams1/pipsqueak/blob/main/marketing/gtm/experiments.json)
- No practice is kept or retired yet.

## Questions for next week

1. **Did our cold email land in the inbox?** Each business's placement check (P-049). Then, are human replies above
   zero once mail is placed?
2. **Search Console's AI clicks:** what do our sites show now that clicks are reported (P-036)?
3. **Has the December core update started?** Judge it a week after it ends.
4. **Holiday events:** do event page views reach 100 a week, and does any event show downloads (5 or more)?
5. **Do promotional text changes move conversion,** now that keywords are out of it?
6. **Year-end giving:** FEP Q3 2026, M+R's year-end numbers, and any test of a digital token for lapsed donors.
7. **Symbolic referral rewards:** read the World Community Grid badge paper from a readable copy.
8. **Young adults and money advice:** the Wells Fargo Money Study's own method, and any measured free-coaching
   outreach to 18 to 29 year olds.
9. **Free printables for SLPs:** any count of sign-ups from a free resource, and Teachers Pay Teachers usage data.
10. **iOS 27 search-results assets:** still no first-hand result; check again.
11. **Studio 053's Dec 1 follow-up,** if published.
