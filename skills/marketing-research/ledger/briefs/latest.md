# Marketing research brief, week of 2026-12-14

Read on 2026-12-14. Sources read: 104 (case studies with numbers: 36). Kinds: research, platforms, practitioners, builder case studies, industry data. Four research agents worked in parallel. Ahrefs' Dec 8 citation study and the Boston coaching trial were reread at their sources before grading. Some pages are last week's, reread to check for changes.

Grades follow `references/sources.md`: A is a first-hand result with a method, B is a named source with numbers but little method, C raises a question only.

## Top three

1. **Pages get cited in AI answers for answering the exact question clearly, not for adding statistics.** Grade A
   (two independent sources).
   - Ahrefs (Dec 8, 2026; about 760 questions, 3K pages): 54% of pages ChatGPT cited had a passage that directly
     answered the question, against 22% of pages it skipped.
   - AgentGEO (arXiv 2603.09296, NeurIPS 2026; a simulated engine, 204 pages): adding statistics, quotes or citations
     moved the inline citation rate only from 56.6% to about 59 to 61%. A plain "easy to understand" rewrite reached
     71.1%. These table figures come from a write-up; the abstract was checked on arXiv.
   - Ahrefs also found ChatGPT first cited a new page after a median 76 days. 59% of citations were gone the next day,
     and added schema brought a 2.2% rise that was not significant.
   - P-059. `app-marketing` 1.50.2 now says it (see "What changes").
   - [Ahrefs](https://ahrefs.com/blog/how-to-get-cited-by-chatgpt/), [arXiv](https://arxiv.org/abs/2603.09296)
2. **Which partner recruits a young adult predicts whether they show up; a third of applicants never came.** Grade A.
   - Boston Youth Credit Building Initiative (*Journal of Consumer Affairs* 2019): an RCT recruiting working 18 to 29
     year olds through 18 organisations, with 300 eligible applicants randomized.
   - Only 67% of the treatment group attended anything. Those who didn't were more often recruited by "atypical"
     organisations, meaning ones without regular, strong contact with the person.
   - The CFPB's coaching initiative (2021; 23,005 clients) found host organisations referred only about half of
     clients. Over 90% had never had coaching, so explaining what coaching is was part of the work.
   - P-058. [RCT](https://aliciasassermodestino.com/wp-content/uploads/2019/04/2019-JOCA-Boston-Youth-Credit-Building-Initiative.pdf),
     [CFPB](https://files.consumerfinance.gov/f/documents/cfpb_financial-coaching-initiative-lessons-learned_report_2021-05.pdf)
3. **AI-feature clicks are now in Search Console, and two independent studies find their CTR below web results.**
   Grade A for the feature, B for the studies (raised one step for agreeing on direction).
   - Google (Dec 1): clicks and CTR for AI Overviews and AI Mode together, already inside Search totals, back to
     May 18. The Search Console API added `scope=generativeAi` on Dec 9. A GA4 Generative AI report followed.
   - Siege Media (143 client sites, Sep to Nov): median AI CTR 1.07% against 1.46%; AI was higher at 43% of sites.
   - Nati Elimelech (10 sites, Oct 30 to Nov 28): 2.7% against 7.1%.
   - Google says half of sites with daily AI impressions see a higher AI CTR (site by site, no method published).
   - P-036. [Google help](https://support.google.com/webmasters/answer/16984139?hl=en),
     [Siege via SEO.co](https://seo.co/embed/graphics/ai-overviews-ctr-statistics/),
     [SEJ](https://www.searchenginejournal.com/google-ai-ctr-vs-web-search-10-site-check/599708/)

## Sessions

### AI search

- **December core update: announced Nov 24, not started as of Dec 13.** A.
  - Google: "We don't have a date yet… It's not imminent." Rollout will be announced the day it starts.
  - The December spam update ran Dec 8 to Dec 9 (1 day 4 hours). P-039.
  - [dashboard](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history),
    [SER](https://www.seroundtable.com/google-december-2026-core-update-42615.html)
- **How Google's AI answers pick links.** A. The Search index first, then related searches ("query fan-out"); claims
  are checked against web results and the Knowledge Graph. AI Mode gained aggregator and supplier features (Dec 4).
  P-028. [Google](https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality),
  [updates log](https://developers.google.com/search/updates)
- **Retrieval decides citations more than page properties.** A (Chen and Koudas, arXiv 2610.15033; 158,099 answers):
  retrieval explained 32% of citation variation, page properties 2.8%. Agrees with AgentGEO that on-page tweaks matter
  little next to answering the question. P-028, P-059. [arXiv](https://arxiv.org/abs/2610.15033)
- **AI Overviews cut CTR about 24% in France.** A (Ahrefs, 31,612 keywords with a control set, June against October;
  desktop only). P-011. [Ahrefs](https://ahrefs.com/blog/ai-overviews-ctr-france/)
- **Answer lists change run to run.** A (Busch-Geertsema et al., arXiv 2611.30819, reread). The first-named item
  differed 32% of the time. P-052. [arXiv](https://arxiv.org/abs/2611.30819)
- **`/.well-known/search`: no log shows any assistant calling it.** A for the docs. Cloudflare bills semantic
  queries past 1,000 a month from Dec 1, and the endpoint is public. Flavio Copes (B) tested only Cloudflare's own
  endpoints. P-041. [Cloudflare](https://developers.cloudflare.com/ai-search/how-to/search-for-agents/),
  [Copes](https://flaviocopes.com/cloudflare-search-for-agents/)
- **llms.txt.** A (EZY logs reread; Ahrefs 97% of files never requested). P-051.
  [EZY](https://www.ezy.ai/research/do-ai-bots-read-llms-txt)
- **No test separates unlinked from linked mentions.** Ahrefs (B, correlational, 10,000 brands): mentions on Reddit,
  web pages and news correlate 0.67 to 0.75 with AI visibility, 0.34 to 0.54 within a brand-size band. P-056.
  [Ahrefs](https://ahrefs.com/blog/mention-types-ai-visibility/)
- **Pages at positions 8 to 13: one-page wins exist, and the noise is large.** B.
  - Iain Macleod (one page, no control): average position 11.5 to 4.9 over about 13 weeks after adding headings and
    jump links.
  - SEOmonitor (404k keywords tracked daily for 41 days): 66.3% of keywords at positions 11 to 20 moved across a
    range of 10 or more positions.
  - So a single page's before and after needs weeks and a comparison. P-057.
  - [Macleod](https://www.iainfmacleod.com/improving-page-rank-for-a-blog-post-a-case-study/),
    [SEOmonitor](https://www.seomonitor.com/learning-hub/dynamic-depth-crawling-research)
- **ChatGPT Business Hub counts a "mention" only when ChatGPT links to or cites the site.** A (OpenAI help).
  Claiming a profile "doesn't guarantee more visibility." P-022.
  [OpenAI](https://help.openai.com/en/articles/20001635-setting-up-your-business-on-chatgpt)
- **Links moving lower inside AI Overviews.** C (Peec AI, via PPC Land): first inline link in the top third fell from
  76.8% to 51.8% of Overviews, Sep to Nov. A question, not an idea.
  [PPC Land](https://ppc.land/google-preannounces-a-december-core-update-as-ai-overview-links-slide-down/)

### Email and cold outreach

- **No sender-rule change from Gmail, Yahoo or Microsoft in Nov or Dec 2026.** A (Google's FAQ still names Nov 2025
  as the last enforcement step). A personal Gmail account stops at more than 500 emails a day, resuming within 1 to
  24 hours. P-026. [Google FAQ](https://support.google.com/a/answer/14229414),
  [limits](https://support.google.com/mail/answer/22839)
- **December is only slightly weaker for cold email.** B, raised (two sources agree).
  - Hunter (14,500 senders, 2021 to 2025, each against its own typical month): Nov and Dec about 5% below normal in
    the Americas, in 4 of 5 years.
  - lemlist (586,310 campaigns): US campaigns launched in December 2025 drew 3.16% replies against 3.00% on average
    for Oct to Feb. No data on the last two weeks of December.
  - P-040. [Hunter](https://hunter.io/blog/is-email-outreach-seasonal/),
    [lemlist](https://www.lemlist.com/blog/cold-email-in-december)
- **Hunter's 2026 outreach report: follow-ups and no tracking go with more replies.** B (31M emails from its users,
  correlational): three-message sequences 6.8% against 3.3% for one email; open tracking off 7.4% against 4.4%; lists
  of 21 to 50 at 6.2% against 2.4% at 500 or more. Length showed no clean short-beats-long result. P-050.
  [Hunter](https://hunter.io/the-state-of-cold-email)
- **Free placement checks.** C (reply.io guide): send the real email to your own Gmail, Outlook and Yahoo accounts and
  record the folder; with 4 seeds, one email moving shifts the result 25 points. No guide covers a personal Gmail
  sender with no domain. P-049. [reply.io](https://reply.io/blog/how-to-run-an-inbox-placement-test/)

### Agents at work

- **MMM-Bench, read in full.** A. Three models ran 15 real businesses for 77 hours with $1,000 each; none made a
  profit, and every sale came through Google Ads. Fable's ads converted 1.7% of clicks against a human 4.0%. Andon
  says the samples were too small to show any change mattered. P-024. [Andon Labs](https://andonlabs.com/evals/mmm-bench)
- **An LLM judge's agreement depends on which humans it is compared with.** A (arXiv 2611.39969, abstract): one judge
  correlated 0.43 to 0.61 with experts and 0.03 to 0.07 with crowdworkers; a 64x larger judge did not close the gap.
  A judge's score is no stand-in for how recipients react. P-006. [arXiv](https://arxiv.org/abs/2611.39969)
- **A sales chat agent in a randomized trial raised revenue per visitor 10% over no agent, and converted no better
  than human associates.** B (arXiv 2610.25461; 14.8M visitors on 100 sites; authors appear to be the vendor).
  P-024. [arXiv](https://arxiv.org/abs/2610.25461)
- **LLM personas mis-predict demand.** B (arXiv 2612.11150, 2611.08840, abstracts): agent shoppers bought more often
  than people did. Do not price from simulated customers. P-009. [arXiv](https://arxiv.org/abs/2612.11150)
- **Vendor agent claims.** C: Klaviyo's Composer (attributed revenue, no holdout), incident.io's ad skill via Growth
  Unhinged (no sample). Neither becomes an idea.
  [Klaviyo](https://www.klaviyo.com/newsroom/bfcm-2026), [Growth Unhinged](https://www.growthunhinged.com/p/5-gtm-plays-working-right-now)

### Recurring giving

- **Symbolic referral badges doubled referrals from a tiny base.** A. World Community Grid field experiment (*Oxford
  Economic Papers* 2023; 384,168 members in four arms): 0.034% referred anyone with badges against 0.014% without.
  Only 157 recruits in all, and no one reached the first badge. P-047.
  [OUP](https://academic.oup.com/oep/article/75/4/923/7236830)
- **The year's last week carries 10% of online revenue, the last day 4%.** A (M+R 2026, 2025 data). Monthly donors
  retained 71% at 12 months against 24% for new donors. P-029, P-018. [M+R](https://mrbenchmarks.com/fundraising)
- **FEP Q3 2026 is not out.** Q2 stands: retention 26.4%. No 2026 December figures yet.
  [FEP](https://publications.fepreports.org)
- **No test of an emailed token for lapsed donors.** The mailed seed-packet study (P-048) is still the closest.
- **Patreon:** no confirmed change. Its support pages blocked our reader again (403).

### Local, young adults and freelance

- **Wells Fargo Money Study method.** A for the method: Versta Research, online, 3,773 adults plus 215 teens, fielded
  Nov 19 to Dec 17, 2025, weighted. 38% of Gen Z adults used AI for money ideas. The Gen Z age range is not defined.
  [Wells Fargo](https://newsroom.wf.com/news-releases/news-details/2026/Wells-Fargo-2026-Money-Study-Reveals-Americans-Redefining-the-American-Dream-Gen-Z-leaning-on-Parents-for-Financial-Support/default.aspx)
- **Young-adult coaching recruitment.** A. Top three #2. P-058.
- **Reviews.** B (BrightLocal 2026; 1,002 US adults, vendor's own survey): 47% won't use a business with fewer than 20
  reviews, and 74% weigh only the last 3 months. Use of AI tools for local recommendations rose to 45%. P-020.
  [BrightLocal](https://www.brightlocal.com/research/local-consumer-review-survey/)
- **Upwork replies come faster and more often from new, small clients.** B (GigRadar, 133,872 agency proposals,
  Dec 2025 to Feb 2026; sells proposal tooling): mean reply rate 7.45%, Web Development 5.80%; clients with $1 to 1k
  past spend 8.15%, $500k or more 3.85%; proposals sent 4 to 5 minutes after posting 8.99%. P-060.
  [GigRadar](https://gigradar.io/blog/upwork-market-report-2026)
- **Studio 053's Dec 1 follow-up is not published.** Nothing measured on free directory listings or bookkeeper
  referrals.

### Schools

- Nothing new with numbers on SLP sign-ups from free resources, Teachers Pay Teachers use, or "one colleague" asks.
  The Diehm and Hall-Mills SLP social-media survey was blocked (bot check). P-021, P-054.

### Video and social

- **YouTube: no official Shorts change since Dec 1.** Custom Shorts thumbnails reached all creators (Nov 24, C).
  P-032. [Social Media Today](https://www.socialmediatoday.com/news/youtube-enables-custom-shorts-thumbnails/875687/)
- **Hooks.** B on this point (Paekivi and Karjus, arXiv 2606.16053; about 10,000 brand TikToks, likes and saves,
  no views): direct address and clear hooks went with saves and likes; content explained little beyond follower
  count. No test of 3-second retention. P-043. [arXiv](https://arxiv.org/abs/2606.16053)
- **Volume (Dec 13).** C, breakouts only. Gaming: flash the payoff first (11 accounts, 15x). Family and pets: a
  wordless hack demo with the payoff named in the hook (12 accounts, 37x). Food: show the finished bite before any prep
  (18 accounts, 11x). Apps: talking head and slideshow most common. [Volume](https://tryvolume.app/working.md)
- **On X, one-line posts drew more likes than line-broken posts for small accounts.** B (Promptslove, 21,864 AI-niche
  posts above a like floor; 6,521 from accounts under 25K followers): 170.7% more median likes, 37.2% fewer
  bookmarks. No views data. P-042. [Promptslove](https://promptslove.com/blog/studied-viral-x-tweets-research/)

### App stores

- **Apple Developer News: nothing since Dec 3.** No first-hand result on iOS 27 search-results assets, event
  benchmarks, promotional text or ratings and rank. Two ratings-timing stories are C (no counts). P-033, P-045, P-046.
  [Apple](https://developer.apple.com/news/)

### Measurement

- **Borrowing strength from past experiments.** B (arXiv 2611.27655, abstract): pool past results only when a test
  says they don't differ; simple pooling fails when past experiments are biased. P-030.
  [arXiv](https://arxiv.org/abs/2611.27655)

## What changes for our agents

Made in this run (in this repository, in this brief's PR):

- **`app-marketing` 1.50.2** (`references/channels.md`):
  - Search guides open with one passage that answers the exact question searched, in plain words. AI-citation reads
    span weeks of repeated checks, never one day (P-059, P-052).
  - The llms.txt and structured data row no longer says assistants read them. It stays generated and true, and counts
    as no measured reach (P-051).

Handed to other repositories, for their next run:

- **Every business with a site:** read AI-feature clicks beside impressions in Search Console's Generative AI report,
  or through the API's `scope=generativeAi`. Expect AI CTR below web CTR at most sites (P-036).
- **Every business judging a single page's search move:** read it over at least 6 weeks against the site's other
  pages. Keywords at positions 11 to 20 swing 10 positions on their own (P-057).

## Handoffs

Each idea is provisional (James, 2026-11-13): tried, then kept only if it clears its bar. Each business's own Invent
step scores it beside its other ideas and decides.

### Apps (app-marketing)

Weakest number this week: first-time downloads, behind the cycle's target ([OKR](https://github.com/astrojams1/app-sites/blob/main/OKR.md)).

- **Answer-first openings on the guides that already earn downloads** (`research:2026-12-14#P-059`):
  - What to build: for each guide that has sent a web-referrer download, rewrite its first passage to answer the
    searched question in two plain sentences, naming the app. No added statistics.
  - reaches: searchers and AI answers. size: those guides' impressions. effort 1. moves: web-referrer downloads.
    pattern: what-people-already-see.
  - Measure: web-referrer downloads and the guides' Search Console clicks, 7 days after against 7 before.
  - Bar: the `okr:apps/web-seo` bar. First verdict 7 days after it ships; read again at 8 weeks (guides compound).
  - Rules: `okr:apps/web-seo` allows guides only for apps with a web-referrer download.
- **Read AI-feature clicks separately** (`research:2026-12-14#P-036`):
  - What to build: the monthly site read records AI-feature clicks and impressions for both showcase sites from the
    Generative AI report, next to web clicks, so web-seo verdicts stop mixing the two.
  - reaches: measurement. size: both sites. effort 1. moves: honest verdicts. pattern: measurement.
  - Measure: AI clicks and CTR beside web clicks. Bar: recorded within 7 days. Verdict: 2026-12-21.

### Vegas Microworks

Weakest number this week: real yeses and human replies to cold email, both still none ([OKR](https://github.com/astrojams1/vegas-microworks/blob/main/OKR.md)).

- **Upwork: newest jobs first, small-spend clients first** (`research:2026-12-14#P-060`):
  - Background: in GigRadar's data, proposals sent 4 to 5 minutes after a job posted drew 8.99% replies against a
    7.45% mean, and clients with $1 to 1k past spend replied more than big spenders.
  - What to build: in EXP-021's daily search, sort Las Vegas-area jobs by time posted and propose on the newest first.
    Among fits, prefer clients with under $1k past spend.
  - reaches: Upwork clients near Las Vegas. size: the daily search's fits. effort 1. moves: replies, then contracts.
    pattern: new channel.
  - Measure: client replies per proposal in `docs/upwork.md`. Bar: 1 reply per 14 proposals (the market mean).
    First verdict 7 days after the change.
  - Rules: no spending beyond the Connects already bought; EXP-021's rules.
- **Two follow-ups, no tracking, on the live families** (`research:2026-12-14#P-050`):
  - Background: Hunter's 2026 data had three-message sequences at 6.8% replies against 3.3% for one email, and open
    tracking off at 7.4% against 4.4% (correlational).
  - What to build: if `bill-check` or `bookkeeper-intro` sends fewer than two follow-ups, add them, each a few lines
    in the same thread, never a new pitch.
  - reaches: everyone the families write to. size: the queue. effort 1. moves: human replies. pattern: cold email.
  - Measure: human replies per delivered contact, pooled, counting replies to follow-ups.
  - Bar: the `okr:vegas/cold-email` bar (1 per 60 delivered). First verdict 7 days after it ships.
  - Rules: the gate and the rolling 24-hour count include follow-ups; the Never list; the postal address line.
- **Keep sending through December** (`research:2026-12-14#P-040`):
  - Background: two datasets put Nov and Dec only about 5% below a normal month.
  - What to build: no pause for the holidays. Judge EXP-016 and EXP-017 on pooled counts, not on December being slow.
  - effort 1. moves: honest verdicts. Measure and bar: unchanged. Verdict: their Dec 15 reads.

### Money coaching

Weakest number this week: applications and real visitors, both still none ([OKR](https://github.com/astrojams1/money-coaching/blob/main/OKR.md)).

- **Write to partners in steady, regular contact with young adults** (`research:2026-12-14#P-058`):
  - Background: in an RCT recruiting 18 to 29 year olds through 18 organisations, people recruited by organisations
    without regular contact more often never showed up. Host organisations referred only about half of coaching
    clients in the CFPB's program.
  - What to build: rank the partner queue so workforce programs, employers of young staff and college programs
    people attend every week come first, ahead of drop-in or one-off contacts. The first email says in one line what
    free 1:1 coaching is, since most people have never had any.
  - reaches: partner organisations. size: the partner-email allowance. effort 1. moves: partner yeses, then
    applications. pattern: partnership.
  - Measure: partner yeses per delivered first email, by partner type, in `content/growth/experiments.json`.
  - Bar: the `okr:money-coaching/partner-email` bar. First verdict 7 days after it ships.
  - Rules: never a workshop or event; the 20-in-24-hours and 60 stop; the compliance lint; the postal address.
- **Offer a time in the application's confirmation** (`research:2026-12-14#P-058`):
  - Background: a third of applicants in the RCT never came to anything, even though free.
  - What to build: the confirmation to a fitting applicant offers the first session's time slots at once, and a
    second note goes after 48 hours with no booking.
  - reaches: every applicant who fits. effort 1. moves: applications that become first sessions.
  - Measure: applicants who book within 7 days. Bar: 2 of 3. First verdict 7 days after the first application.
- **Answer-first passages on the application page** (`research:2026-12-14#P-059`):
  - What to build: in the `okr:money-coaching/question-page` work, each question gets a two-sentence plain answer
    under it. Clarity beat added statistics for AI citations.
  - effort 1. moves: real visitors from Google or AI answers. Measure and bar: that effort's. Verdict: 7 days after it
    ships.

### Clean Streets

Weakest number this week: Patreon patrons and recurring funding, both flat ([OKR](https://github.com/astrojams1/cleanstreets/blob/master/OKR.md)).

- **Send the year-end note's last ask on Dec 29 to 31** (`research:2026-12-14#P-029`):
  - Background: M+R found the year's last week brings 10% of online revenue and the last day 4%.
  - What to build: `year-end-giver-note` gets a short second send to past one-time givers and lapsed patrons on
    Dec 29 to 31, naming the blocks cleaned this month, with the monthly patron link.
  - reaches: past givers and lapsed patrons. size: the win-back list (private register). effort 1. moves: patrons.
    pattern: ask-existing.
  - Measure: new and returning patrons, and one-time gifts, Dec 29 to Jan 3.
  - Bar: the `okr:cleanstreets/year-end-patrons` bar. First verdict 2027-01-04.
  - Rules: `inbox-processor` sends; Gmail and sender rules; no gift is shown without the person's yes.
- **Read the neighbor ask honestly** (`research:2026-12-14#P-047`):
  - Background: symbolic referral badges among 384,168 members took referrals from 0.014% to 0.034%. At our size,
    zero from a symbolic reward is the expected result.
  - What to build: on Dec 21, if no neighbour has joined, write "too few to tell" for `neighbor-reward-note`, and
    don't extend it. Put the next ask's effort into the year-end note above.
  - effort 1. moves: honest verdicts. Measure and bar: the effort's. Verdict: 2026-12-21.
- **Judge the street-cleaning page over weeks** (`research:2026-12-14#P-057`):
  - Background: 66.3% of keywords at positions 11 to 20 swing 10 or more positions in 41 days on their own.
  - What to build: read `street-cleaning-search` on Dec 17 as a first look only, beside the site's other pages. Make
    the keep call at 6 weeks.
  - effort 1. moves: honest verdicts. Measure: the page's clicks and position against the site's. Verdict: 2026-12-17,
    then 2027-01-28.
- **x-short read: record likes as well as views** (`research:2026-12-14#P-042`):
  - Background: Promptslove found one-line posts drew 170.7% more median likes than line-broken posts for small
    accounts, with fewer bookmarks. It had no views data.
  - What to build: the Dec 16 read records views and likes per post for both arms. If views stay inconclusive and
    one-line posts lead on likes, keep one-line posts.
  - effort 1. Measure: views and likes per post. Bar: the `okr:cleanstreets/x-reach` bar. Verdict: 2026-12-16.

### Pipsqueak

Weakest number this week: active SLPs, still none ([OKR](https://github.com/astrojams1/pipsqueak/blob/main/OKR.md)).

- **Keep the paperwork angle in the pooled read** (`research:2026-12-14#P-054`):
  - Background: GTM-008, the paperwork angle from last week's brief, drew its first human reply, under 60 delivered.
  - What to build: keep GTM-008 live to the Dec 18 pooled read. Answer the reply within the day, and ask that SLP
    for one colleague (GTM-006).
  - effort 1. moves: active SLPs. Measure: pooled human replies per delivered; accounts within 14 days.
    Bar: 1 per 60 pooled. Verdict: 2026-12-18.
- **Two short follow-ups in the thread** (`research:2026-12-14#P-050`):
  - Background: Hunter's 2026 data had three-message sequences at 6.8% replies against 3.3% for a single email.
  - What to build: each first email gets two follow-ups of a few lines in the same thread, if it has fewer.
  - reaches: Clark County SLPs. size: the queue. effort 1. moves: human replies. pattern: cold email.
  - Measure: human replies per delivered contact, pooled. Bar: 1 per 60. First verdict 7 days after it ships.
  - Rules: the sender rejects mail that mentions AI; no guessed addresses; the billing-code rules.
- **Keep sending on school days; skip only the break** (`research:2026-12-14#P-040`):
  - Background: Belkins found weekday mornings best; December is only slightly weaker, but CCSD is closed Dec 21 to
    Jan 1.
  - What to build: keep sending every ready first email on school-day mornings through Dec 18. Only mail that would
    land Dec 21 to Jan 1 moves, to the mornings of Jan 4 to 6. Nothing ready is held back before the break.
  - effort 1. moves: replies. Measure: human replies per delivered, January batch against December. Verdict: 2027-01-12.

## Results back

- **Apps:** 42 ideas carry `research:` tags (P-028, P-033, P-045, P-046, P-047, P-052). All are still `new`, `open` or
  `idea`, with none shipped. The `agent-search` experiment (P-041) is judged 2026-12-28.
  [registers](https://github.com/astrojams1/app-sites/tree/main/marketing/apps)
- **Vegas Microworks:**
  - EXP-014 (P-028) is read Dec 15.
  - The placement check (P-049) went to the daily outreach routine, due before the Dec 15 verdicts.
  - The under-50-word trial (P-050) became under 100 words on James's word (Dec 9).
  - [register](https://github.com/astrojams1/vegas-microworks/blob/main/docs/experiments.md)
- **Money coaching:**
  - `one-question-replies` (P-050) is running, with its verdict today.
  - `rent-hours-questions` (P-028) is judged Dec 17.
  - `gmail-placement-check` (P-049) is an owner option: it needs two test mailboxes, and creating accounts is off
    limits for runs.
  - [register](https://github.com/astrojams1/money-coaching/blob/main/content/growth/experiments.json)
- **Clean Streets:**
  - `neighbor-reward-note` (P-047) shipped, judged Dec 21.
  - `before-after-token` (P-048) is new.
  - `faq-search-questions` (P-028) is judged today.
  - `street-cleaning-search` (P-057) is judged Dec 17.
  - `x-short` (P-042) is read again Dec 16.
  - [ledger](https://github.com/astrojams1/cleanstreets/blob/master/.claude/skills/patreon-growth/LEDGER.md)
- **Pipsqueak:**
  - GTM-008 (P-054) has its first human reply; the pooled read is Dec 18.
  - GTM-006 (P-021) is due Dec 18.
  - GTM-007 (P-038) stayed stopped.
  - [register](https://github.com/astrojams1/pipsqueak/blob/main/marketing/gtm/experiments.json)
- No practice is kept or retired yet. The first verdicts land Dec 14 to 21.

## Questions for next week

1. **First verdicts:** what did `faq-search-questions`, `one-question-replies`, EXP-014, EXP-016 and EXP-017 show, and
   did placement checks land in the inbox (P-049)?
2. **Has the December core update started?** Judge it a week after it ends (P-039).
3. **AI-feature clicks on our sites:** what does the Generative AI report show now that clicks are in (P-036)?
4. **Does an answer-first rewrite move a guide's clicks** in its first weeks (P-059)?
5. **Partner type:** do steady-contact partners say yes more often than drop-in ones (P-058)? Read the UnidosUS and
   Miami-Dade coaching take-up reports (20%, and 37 to 56%, unverified) from readable copies.
6. **Year-end giving:** December 2026 numbers from Blackbaud or M+R, and any test of an emailed token for lapsed
   donors (P-048, P-029).
7. **Upwork:** does proposing on the newest jobs first raise replies (P-060)?
8. **X:** any study of views per post by format (P-042).
9. **iOS 27 search-results assets and holiday events:** still no first-hand numbers; check again (P-033, P-046).
10. **Patreon changes:** support pages blocked again; try another copy.
11. **SLP discovery:** the Diehm and Hall-Mills survey from a readable copy (P-021).
