# Channels

The skill picks the channels and uses them; none waits for a go-ahead or a sign-in (SKILL.md, Authority). A channel
that needs money, an account or a password is listed under [Not operable today](#not-operable-today), and no run
waits on it.

## How each channel is judged

Every channel is judged on first-time downloads. `marketing.mjs learn` computes the numbers from Apple's reports, the
Shorts registry and the ledger, and says when a result is too young to judge. Use what has moved downloads.

| Channel | The number |
|---|---|
| YouTube Shorts | App Store search and browse downloads in the 72 hours after a Short goes public (Shorts inside each other's 72 hours are one result), against the 7 days before. One YouTube referrer download counts as an effect |
| Search guides, site pages, directories | Web-referrer downloads, in 4-week blocks from 8 weeks after the app's first guide. `visits` shows sooner whether anyone arrives |
| Web products, cross-promotion, anything that only brings people to a page | Visits by channel tag (`visits`) |
| Pitch emails | Per approach: 30 first emails with no positive reply retire it. Per piece of coverage: web-referrer downloads in the 7 days after, or search and browse downloads against the 7 days before |
| Store text (keywords, subtitle, promotional text, description) | Impressions, then page views, then search and browse downloads, the 7 days after a change against the 7 before. Log the change's action with `changed` so `learn` finds it; a change that needs a version is a `listingTests` entry ([the funnel](#the-app-store-funnel)) |

**An effect** is at least 2 more downloads than expected, and at least half again as many.

**The kill rule.** Three mature results in a row with no effect stop that channel (or store item) for that app:
`learn --write` records it in the profile's `stopped`, and `next` skips that work. Log a `finding` with the three
results. In the same run, move the effort to a channel working for that app, or an open channel not yet tried. Only
new evidence lifts a stop, written as a new item with its reason.

Small numbers are honest numbers. Never round a result up, and never judge a window Apple has not finished.

**Core updates.** A Google core update moves search numbers on its own, and Google can announce one only after it
has run for days. Before judging a search guide or site page, check the dates on
[Google's status dashboard](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history). If the before or
after window overlaps a rollout, record the read as "core update in window" and read it again: the after window starts
a week after the rollout ended, and the before window, of the same length, ends before both the change and the
rollout began, so it stays untreated ([Google](https://developers.google.com/search/docs/ranking/stay-informed)).
Store text, Shorts and App Store search reads are not affected. Spam updates count too (one ran December 8 to 9,
2026). A pre-announcement on the dashboard is not a rollout: wait for the entry that says "Released".

## The App Store funnel

Every download so far came from App Store search or browse, so the listing is the channel with proven effect. `learn`
names each app's weakest stage on up to 14 days both reports cover, and `--write` puts the next change in its backlog.

| Stage | Weak when | Next change to try |
|---|---|---|
| Impressions | Under 100 impressions, or both stages below are in range | Keywords: all 100 characters, no word the name or subtitle already carries, leaning to the broadest terms the app truly fits ("Where the downloads came from"); then category. Ships as a metadata-only version the next morning |
| Tap-through (store page views / impressions) | Under 6% ([Adapty](https://adapty.io/blog/app-store-conversion-rate/)), from 100 impressions | Subtitle (search shows it beside the icon), then the first screenshot. Ships as a metadata-only version the next morning |
| Conversion (search and browse downloads / those page views) | Under 8.6% ([AppTweak, 2025](https://www.apptweak.com/en/aso-blog/average-app-conversion-rate-per-category)), from 20 page views | Promotional text, live today with `promo`; then the description opening and screenshot order |

Read the sources again before relying on a figure. Conversion can pass 100%: people tap Get in search results without
opening the page.

- **Changes may overlap; record each one.** A reach change (keywords, subtitle, category, languages) ships the day it
  is ready, even while another listing test on the app is in flight: new tactics go live at once as provisional
  experiments (James, 2026-11-13). Record every change in the profile's `listingTests`:
  `{ stage, field, from, to, prepared, version or live, before }`, where `before` is the window's numbers and the
  listing text (with the live version). `version: "next"` means whichever version follows the one in `before`.
- **Reading overlapping changes.** Changes that go live inside each other's read windows can only be judged together.
  Read them three ways and say which you used: against the app's baseline before the first of them; against apps that
  changed nothing in the same window; and by stage (keywords show first in impressions, a subtitle or screenshot in
  tap-through). Each experiment names those it overlaps. A verdict keeps or retires them together unless a stage read
  separates them; to learn one change's own effect, revert it alone and read again.
- **What changes today.** Promotional text is the only listing text that changes without a version, and it shows only
  on the product page. `promo --locale th` changes one listing language; without it, `promo` changes en-US. Run the conversion tests in `OKR.md` even when another stage is weaker. Keywords, subtitle, description and
  screenshots go into the app's store data (the file `app-release.config.json` names), merged.
- **A merged listing change ships now (owner, 2026-11-12),** never "with the next version". The app-release daily run
  (01:30 Pacific) submits store data that differs from the live listing as a metadata-only version, released on
  approval (app-release `references/daily-review-run.md`, "A listing change ships"). Record the test with
  `version: "next"`, and set `submitted` (a date) when `asc.mjs status` shows its version in review. `learn` flags a
  test `STALE` after 3 days unsubmitted: read that day's app-release evidence and close the gate it names, in this run.

## Where the downloads came from

Read 2027-01-01 with `marketing.mjs history` (every live app, through 2026-12-31). Re-run it on the Mac (`history --write`) when a lesson
here is in doubt; cloud runs read the `asc-history` lines.

- **App Store search is the channel that has worked:** 594 of 832 lifetime first-time downloads, then browse 103, other
  apps 63 and web referrers 52. In December, 393 downloads came in, against 170 in November. Füd has 320 of the total,
  Space Worms 172 and Data Center 140.
- **Reach decided Füd's total, not conversion.** In May 2025, with broad, heavily searched keywords (calorie counter,
  nutrition tracker, diet, GLP-1 drug names) and seven versions in six weeks, it drew 53,149 impressions and 159
  downloads. In November 2026, with family terms, it drew 432 impressions and 13 downloads: ten times the conversion
  at about 1% of the reach.
- **Most search downloads skip the product page** (131 of Füd's 159): the result row (name, subtitle, icon, first
  screenshots) is where people decide, so the subtitle and first screenshot matter more than the description.
- **What every app takes from it.** Fix an impressions weakness with the broadest terms people search that the app
  truly fits. A real update shipped often keeps a new app in front of search (`release-cadence-read` in Füd's ideas
  checks this). Web referrers were 12% of Füd's downloads, so guides, free tools and pages keep their place. Apple's
  reports carry no search terms, and the 2025 window, keywords and release pace overlap, so none of this says which
  mattered most.

## Listing languages

Most first-time downloads come from outside the United States (35 of 62 on 2026-11-04 to 11-17), and a person
searching in their own language cannot match an English-only listing. Every live app carries 24 more languages in
store data (2026-11-19).

- **What Apple reads.** Apple's [App Store localizations](https://developer.apple.com/help/app-store-connect/reference/app-information/app-store-localizations)
  table lists each storefront's languages (the US one: English plus nine more). That search matches keywords in each
  is what ASO firms report, not Apple; the experiment finds out.
- **Where it lives.** `listing.localizations` in the app's store data, one entry per locale (name, subtitle,
  keywords, description, promotional text, what's new). `app-release` ships it as a metadata-only version. Drafts and
  their notes are in `/Volumes/ssd/projects/app-marketing/localization/`.
- **Truth.** A localized listing says plainly, in that language, when the app itself is in English. It keeps every
  legal, credit and affiliation line of the en-US listing. No competitor names or trademarks in keywords.
- **The measure.** `learn`'s `countries` line. For each app, the 14 days after its languages go live against the 14
  before: downloads outside the US, and downloads in the US. Record it in the profile's `experiments` with the live date.
- **Upkeep.** A change to an app's en-US description, name or subtitle changes each language in the same pull
  request. A new app gets its languages with its first listing. Each language's keyword field uses its 100
  characters: words in that language the en-US listing supports, none the locale's name or subtitle carries. The app
  repository's own copy rules come first (Space Worms names no other game).
- **Keep the phrases that already rank.** Before any rewrite of a name, subtitle or keyword field, in any language,
  list the exact phrases the live text carries and keep the ones that bring impressions or a top 10 place. Where no
  rank is known, change one field at a time. One developer's agent took an app from 19 to 90 downloads a month with
  35 localized listings; its next rewrite dropped exact phrases and lost 21 top 10 places in a day
  ([Sonar, October 2026](https://trysonar.app/blog/ai-agent-app-store-localization-case-study), P-069).
- **A review of a draft checks** that each claim traces to the en-US listing, no word promises what the app lacks, no
  test, brand or service appears that the listing does not name, and nothing could read as making light of a real war
  or illness.
- **Keep or retire.** Read 2026-12-23, 14 days before against 14 after. Across the four apps with a full before window,
  downloads outside the US went from 15 to 37 and in the US from 25 to 21. Space Worms (9 to 29 abroad) and Füd (4 to
  7) passed the bar; seven others showed reach abroad but no download effect, or too little data to tell. The languages stay
  live everywhere, and a new app still gets them with its first listing. Rewriting a language that brings nothing is
  keyword work, which the growth review of 2026-12-21 ended (`OKR.md`), so none is rewritten while that stands.
  Importron reads on 2026-12-28.
- **Screenshots.** A language's screenshots can carry headlines in its own words (`localizedScreenshots` in store
  data; `app-release`, iOS, "Screenshots per language"); the captures stay as they are. Render no more: Hanzi Cards in
  Indonesian, Russian and Thai brought 9 downloads on 342 impressions (2.6%) against 2.8% in countries with translated
  text only (retired 2026-12-23, too few to tell). The three sets stay live.
- **Categories.** The primary category is where the app shows when people browse or filter search
  ([Choosing a category](https://developer.apple.com/app-store/categories/)); Apple says nothing of the secondary one.
  Experiment `secondary-category` (`listing.secondaryCategory`, read 2026-12-23 on browse page views, with Space Worms
  going from 6 to 18 without one): Newsworthy 10 to 39, Data Center 3 to 26 and Hanzi Cards 4 to 23 beat it; Nametag,
  Rhythm and LOB did not. Browse downloads barely moved, so expect views, not downloads. Space Worms gets one after its
  search image is read (its Mac item `secondary-category`). A new app names a secondary category with its first
  listing when one fits, never one the listing does not support (App Review's guidelines).

## Open

| Channel | Runner | How |
|---|---|---|
| YouTube Shorts | mac | A series on the owner's channel by `app-shorts`, public the moment each passes review (never scheduled), with no posting cap. A Short under 500 views or with no effect goes back to private, and a format with 3 failed Shorts in a row is retired; an app never is (`youtube-growth`, James 2026-12-03). Start from the Newsworthy format: its Shorts were followed by downloads and purchases while no other marketing ran (James, 2026-11-12) |
| Listing languages | cloud writes, app-release ships | [Listing languages](#listing-languages). Judged by country |
| App Store search | mac | Name, subtitle and keywords, where most downloads of an unknown app begin; ratings count too. Promotional text does not affect search rank ([Apple](https://developer.apple.com/app-store/search/)), so it never carries keywords; change it for conversion. The skill picks the words from the listing, competitors' names and Apple's search numbers, and merges them |
| Featuring nominations | mac | Free, and indie apps are eligible. For real updates only: new content or a feature a person would notice, never a rating prompt, fixes or listing translations. Nominate the update in store data when it is submitted (start: its expected release day), merge, and send it with `asc.mjs nominate --confirm` (app-release `references/promotion.md`). Experiment `featuring-new-content` |
| Shorts in other languages | mac | `yt-api.mjs localize` (youtube-growth) gives a live Short a title and description per language from the app's reviewed listing translations, with a line saying the app is in English. Experiment `shorts-localized-metadata` (Hanzi Cards, Data Center); other apps and new Shorts get it only on a keep |
| Holiday in-app events | mac | Opened by the owner (2026-11-19). A real, time-bound holiday thing in the app (a small in-app change gated to its dates), listed as store data `events`, created and submitted by app-release with the build that carries it ([promotion](../../app-release/references/promotion.md#in-app-events)). Each is an experiment: event impressions and App Store downloads over the window against the 14 days before. The search event card shows only to people who downloaded the app before; new searchers see screenshots ([Apple](https://developer.apple.com/app-store/search/)), so new downloads come through event search, Today-tab picks and recommendations. Apple shows an event's own downloads only from 5 first-time downloads; below that, write "too few to tell" |
| Custom product pages | mac | A page per audience, once a channel sends enough traffic to matter |
| Review replies | mac | They show on the product page |
| YouTube comment replies and channel settings | mac | The owner's own channel, by `youtube-growth` and `app-shorts`. A settings change logs the old value. Pinning a comment needs a Studio sign-in, so it is dropped, never left open |
| Search guides | cloud | Compounding traffic from people already looking. Judged at 8 weeks, not 8 days. Open each guide with one passage that answers the exact question searched, in plain words; a clearer answer beats added statistics or quotes for being cited in AI answers ([Ahrefs, 2026-12-08](https://ahrefs.com/blog/how-to-get-cited-by-chatgpt/); [AgentGEO](https://arxiv.org/abs/2603.09296)). ChatGPT first cites a new page after a median 76 days and drops most citations within a day, so an AI-citation read covers weeks of repeated checks, never one day |
| llms.txt and structured data | cloud | Generated, so it stays true and costs nothing. Count it as no measured reach: AI bots almost never fetch `llms.txt`, and adding schema showed no significant lift in ChatGPT citations ([Ahrefs](https://ahrefs.com/blog/how-to-get-cited-by-chatgpt/), [EZY](https://www.ezy.ai/research/do-ai-bots-read-llms-txt)). AI answers find pages through search indexes ([Google](https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality)), so the page text is the lever |
| Businesses in ChatGPT | cloud and mac | Runs keep the websites, `llms.txt` and schema.org data true, which ChatGPT cites. Claiming a profile is owner-only, so it is never open work ([the reference](chatgpt-business-hub.md)) |
| Press page | cloud | Inbound: makes it easy for anyone who finds the app to write about it |
| Directories and review sites | mac | No new app listings after the December 28 review. Keep [existing receipts](#directories-and-review-sites). |
| [Earned coverage](discovery.md) | cloud and Mac | Find the story and who already covers it. Work editorial invitations. Check replies, publication and the app's result separately. |
| Pitch emails | cloud | Answer incoming mail via [Pitch emails](pitches.md). Cold app mail stays off. |
| Cross-promotion | cloud | Every place one product has a visitor is free distribution for the others (owner, 2026-11-12). A small "more from the maker" strip of two or three picks matched by audience (games to games; Füd and Nametag to each other; Hanzi Cards to the HSK lists), on app pages and footers (app-sites `sites/<site>/src/data/more.json`) and on a web product's menu, game-over or about screen, never during play. Each link carries the source tag `xp-<site>-<from>` in the parameter its destination counts: `p` on the apps sites (`pitch_visits`), `a` on Vegas Microworks (`site_visits.approach`), `utm_source` elsewhere (money coaching's `events`). Read arrivals by source tag weekly; a pick that sends nothing in 14 days is swapped. A destination with no counter is judged by its downloads or plays |
| Show HN (developer tools only) | mac | Opened by the owner (2026-11-07); the skill posts it itself. `marketing.mjs hn` enforces Hacker News's limits. [Hacker News](hacker-news.md) |

### Directories and review sites

**GitHub resource lists** (catalog pattern 13) take pull requests, which the Mac's `gh`, signed in as the owner, can
open, so they are Mac work, not an owner step. Open one only on a list whose maintainer merged an outside pull request
in the last 90 days, at the bottom of the right section in the list's own format. Lists of public repositories cannot
take Plenty, which stays private.

Other sites must publicly invite app or game submissions through a form, with no account, no fee and no link-back
demand. Each live app gets a `directories` item. Fit the site to the audience in the profile:

- **Füd and Nametag:** parenting and family-organising app lists, reviews and newsletters, written for parents.
- **Hanzi Cards:** Mandarin and HSK learning resource lists, and language-learning newsletters that take suggestions.
- **Space Worms and Data Center:** indie game directories, review sites and "submit your game" pages for players.
- **Newsworthy and Importron:** app lists for their readers: calm news and widgets; Apple Health and lab results.

How:

1. Search for sites the audience reads that invite submissions. Read each site's submission page first.
2. Skip any that asks for an account, a sign-in, a payment, a review swap or a link back. Skip anything aimed at children.
3. Set up [the receipt record](receipts.md) before the click. Fill the form with facts from the live listing only: name, the App Store link, one or two plain lines, and the
   contact the app's support page already publishes. Submit once per site per app; never resubmit a site the ledger
   already shows.
4. Stay on the page until the site shows its own confirmation (a thank-you page, a message or a listing link), and
   save it. Skip a form with no confirmation page. Log an `action` with the site, what was sent and the confirmation as
   `evidence`. A run that finds no new site logs `ok` with that finding.
5. A submission already sent with no receipt stays on hold in the gate. Match the effect and slot
   to the last evidence in `reconcile`. For a [retired attempt](receipts.md#stop-work-on-an-old-attempt), keep the guard and skip the lookup.
   Use the [shared receipt check](../../../docs/marketing-schedules.md) before any new provider read.
   Record the missing proof and what would change the verdict. Resolve on a receipt or matching listing.
   Keep these holds out of `left_open`. A missing listing cannot prove failure (James's gate rules).

## Not operable today

Each needs a thing that does not exist today. No run waits on these, and none goes in `left_open`.

| Channel | The missing thing |
|---|---|
| TikTok | A connected account: the TikTok connector lists none, and connecting one is a sign-in |
| A "More from the maker" row inside the apps (except Füd) | The owner's yes: it is a change to the app itself (SKILL.md, Never), and the Space Worms, LOB and Importron repositories hold player-visible changes for him. Füd has the row (experiment `more-apps-row`, judge 2027-01-07); the other apps reach few people yet, so it is an owner option |
| Instagram, X, Discord, Product Hunt | A connected account or API credential named in any skill. Each needs a sign-in, and Product Hunt also a maker account |
| Hacker News beyond a developer tool's Show HN | Nothing to fix: Hacker News's guidelines make other self-promotion unwelcome |
| Apple Ads | Nothing: the owner declined it on 2026-11-19 ("no search ads"). Do not propose it again |
| Reddit | Nothing: the owner closed it on 2026-12-06 ("no reddit posts. reddit sucks"). No post, comment or reply, and no draft for him to post. Reading Reddit for research is fine. Do not propose it again |
| Paid placements, paid directories | A budget. None has been named |
| A free weekend or other price promotion (Newsworthy) | A tool that sets a price with an end date in one schedule. `app-release`'s `pricing` sets one standing price, and an open-ended price change is not a promotion |
| Campaign links (`pt=` provider token) | The token: only a signed-in App Store Connect session shows it, and the API key cannot read it. The Mac pass fetches it in the owner's signed-in Chrome (mac-pass step 6a); until then, the Standard report's source type and the Detailed report's referrers attribute site traffic |
