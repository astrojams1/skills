# Businesses in ChatGPT (Business Hub)

OpenAI opened this in beta on 2026-11-10. A business claims its profile in ChatGPT and keeps its details current. It can
connect a product feed and see how often ChatGPT mentions it. If eligible, it can publish a Business Agent that
answers customers' questions. James, 2026-11-10: every one of our businesses uses it, and this file is kept up to date.

This file covers all of them, not only the apps: Ouro, astrojams, Vegas Microworks and Clean Streets. Their own
instructions link here.

**Last checked against OpenAI’s pages on 2026-12-01.** The feature is in beta and its rules will move. Re-read the
sources below on the first run of each month. Also re-read them whenever a claim, verification or agent step behaves
differently from this file. Then correct this file in the same run and change the date.

## Sources

- Overview: https://openai.com/business/businesses-in-chatgpt
- Setup steps (the one to re-read): https://help.openai.com/en/articles/20001635-setting-up-your-business-on-chatgpt
- Profile rules: https://openai.com/policies/businesses-in-chatgpt/
- Business Agent rules: https://openai.com/policies/business-agents-policy/
- Product feed format: https://developers.openai.com/commerce/specs/file-upload/products
- Product rules: https://openai.com/policies/commerce-policies/
- Business Hub itself: https://chatgpt.com/business-hub (needs the owner's ChatGPT sign-in)

openai.com and help.openai.com refuse plain fetches (403). Read them in a browser.

## How it works

1. **Claim.** The owner opens Business Hub, finds the matching listing and chooses an available verification method.
   Options include a business phone, email, website DNS record or Shopify. Eligible online businesses can add a
   profile if needed. Some existing local listings outside the US offer phone or domain verification.
   Local stores generally need an existing listing. Check the claim decision on that listing.
2. **Verify identity when prompted.** Check the feature the owner wants to use. It shows any Persona check it needs.
   Persona may ask for government ID, business records and proof of authority. A blue check shows that a verified
   representative manages the profile. When Persona approves a new profile created through this route, it goes live.
3. **Profile.** OpenAI reviews changes to details such as the website, description, logo and return policy.
   Published profiles stay visible. The owner can delete an unpublished draft.
4. **Product feed.** Sellers can upload a CSV, provide its hosted URL or use their linked Shopify catalog.
5. **Insights.** Record the date range shown with mentions, website clicks and discovery topics. Some profiles offer
   both 7 and 28 days. Online mentions count references to the website. Local mentions count appearances of the
   location. Treat blank values as unavailable. The figures are totals across customers.
6. **Business Agent.** Eligible online services and ecommerce businesses with websites can set up an agent,
   including outside the US where supported. The owner previews its answers, completes the checks shown and
   publishes it. It answers questions and directs customers to the business website to act.

**Adding the DNS record.** Copy the host and value shown in the current claim. Clean Streets used Squarespace
Domains on 2026-11-10. Its Name field took `openai-business-claim.www` and added `cleanstreets.io`.
Check the public record with `dig +short TXT openai-business-claim.www.cleanstreets.io` before
choosing Verify domain. Use the deadline shown for the current attempt.

Each brand has its own profile. A profile admin can add teammates with their own ChatGPT accounts.
The owner manages the profiles in Business Hub.

## Who does what

**Only the owner** signs in to ChatGPT, starts a claim, and receives and enters a verification code. Only the owner
does the Persona identity check, accepts OpenAI's terms and publishes a Business Agent. A run never does these, never enters a
code or an ID, and never creates an account. Since the owner's rule of 2026-11-12 ("every marketing skill needs to
be able to run autonomously (i.e. without me giving go-aheads or signing in to things)"), a run never logs a claim,
code, check or Insights read as open work, and never lists one in `left_open`. Owner-only steps are dropped: the run
keeps the websites, `llms.txt` and schema.org data true, which is what ChatGPT cites with or without a claim.

**Agents, every time it applies:**

- Keep the facts a profile shows true at their source, so the profile and the website never disagree. Those facts
  are business name, description, category, website, logo, contact, prices and policies. The sources are in the table below.
- When one of those facts changes, update the website the same day. Record in the table that the profile needs the
  same change. Such changes include an app released, renamed or removed, a new price or policy, or a site's new
  address.
  An unclaimed profile needs nothing more. A claimed one is changed in Business Hub only by the owner, signed in.
- Keep each website easy for ChatGPT to cite, since mentions are counted from website citations. `robots.txt` allows
  all crawlers and lists a sitemap. Pages carry schema.org data that matches the profile. The app sites keep
  `/llms.txt` current.
- Insights need the owner's sign-in, so runs do not read them. When the owner pastes or shares them, record the date range,
  mentions, website clicks and discovery topics in that business's metrics. Turn a discovery topic nobody has written for into a
  guide or tool, under the usual content rules.
- Keep this file's table and date current.

## Our businesses

Status on 2026-11-10: Clean Streets' claim is started and its domain is verified; OpenAI's decision and the Persona
identity check are still to come. The other three are not claimed yet. A claim is the owner's to start if he
wants one; no run waits on it (2026-11-12).

| Business | Website | Kind | How it can verify | Feed or agent | Facts come from |
|---|---|---|---|---|---|
| Ouro LLC (Ouro apps) | https://ouro-apps.vercel.app | Online business: iPhone and iPad apps | Business email or phone. A DNS record is not possible on a `vercel.app` address; it needs a domain of its own | No product feed (apps are sold in the App Store). An agent may be possible as an online service; check eligibility at claim time | `sites/ouro` in `astrojams1/app-sites`, kept by `ouro-website` |
| astrojams (James Thompson's personal apps) | https://astrojams-apps.vercel.app | Online business under the owner's own name | Business email or phone; same `vercel.app` limit. Persona may ask for business registration, which a personal developer account may not have | Same as Ouro | `sites/astrojams` in `astrojams1/app-sites`, kept by `astrojams-website` |
| Vegas Microworks | https://vegas-microworks.vercel.app | Online service business in Las Vegas, no storefront; "Vegas Microworks" is a working name | Business email or phone; same `vercel.app` limit. Settle the name before a profile is published, since a published profile cannot be removed | No feed. Since 2026-11-20, James offers to fix the website issue he reports to a local Las Vegas small business for free. The owner can keep the repair and arrange ongoing maintenance separately if they want it. For replacement software, the offer since 2026-11-11 is free while they try it, then a price below what they pay now for the software it replaces, or they owe nothing (`AGENTS.md` in the site repo). An agent only once there are policies to describe; never invent them | `public/` in `astrojams1/vegas-microworks` and its `AGENTS.md` |
| Clean Streets | https://www.cleanstreets.io | Nonprofit (the site marks itself as an NGO), with a merch shop at merch.cleanstreets.io | DNS TXT record on `cleanstreets.io`, business email or phone | A product feed for the merch shop if OpenAI accepts it as a retailer; whether nonprofits are eligible is not stated, so find out at claim time | `astrojams1/cleanstreets` and its `AGENTS.md` |

An app with a website and business of its own gets its own row when its owner decides to claim it. Füd, which has
a co-owner, is one.

Website check on 2026-11-10: all four sites allow every crawler and list a sitemap. Both app sites serve `/llms.txt`
and `Organization` data. Vegas Microworks carries `ProfessionalService` data and has no `/llms.txt`. Clean Streets
carries `NGO` data and has no `/llms.txt`.

## Log of changes to profiles

Add a row for each claim, verification result, published change, feed or agent. Newest last.

| Date | Business | What happened |
|---|---|---|
| 2026-11-10 | all | Feature announced. Nothing claimed. Owner given the steps to claim each business |
| 2026-11-10 | Clean Streets | Owner started the claim for `www.cleanstreets.io` and verified the domain with a TXT record at `openai-business-claim.www.cleanstreets.io`. Next: OpenAI's decision by email, then the Persona identity check |
| 2026-11-11 | Vegas Microworks | Offer changed to a savings guarantee and the site updated. Nothing claimed yet; the profile description should lead with the guarantee when the owner claims it |
| 2026-11-12 | Ouro, astrojams | The claims leave every run's `left_open`: owner-only work is dropped under the owner's autonomy rule of 2026-11-12. Runs keep the sites ChatGPT cites true |
