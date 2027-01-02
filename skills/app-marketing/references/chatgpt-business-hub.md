# Businesses in ChatGPT (Business Hub)

In ChatGPT (beta since 2026-11-10) a business claims its profile and keeps its details current. It can connect a
product feed, see how often ChatGPT mentions it and, if eligible, publish a Business Agent that answers customers.
Every one of our businesses uses it, and this file is kept up to date (James, 2026-11-10). It covers Ouro, astrojams,
Vegas Microworks and Clean Streets; their own instructions link here.

**Last checked against OpenAI’s pages on 2027-01-01.** The feature is in beta and its rules will move. Re-read the
sources below on the first run of each month, and whenever a claim, verification or agent step behaves differently
from this file. Then correct this file in the same run and change the date.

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

1. **Claim.** The owner opens Business Hub, finds the matching listing and verifies by business phone, email, website
   DNS record or Shopify. Eligible online businesses can add a profile; local stores generally need an existing
   listing.
2. **Identity.** A feature may need a Persona check (government ID, business records, proof of authority). A blue
   check shows a verified representative manages the profile; a new profile goes live once Persona approves it.
3. **Profile.** OpenAI reviews changes to details such as the website, description, logo and return policy. Published
   profiles stay visible; only an unpublished draft can be deleted.
4. **Product feed.** Sellers upload a CSV, give its hosted URL or link a Shopify catalog.
5. **Insights.** Mentions, website clicks and discovery topics, over the date range shown (7 or 28 days). Online
   mentions count references to the website; local mentions count appearances of the location. Blank means
   unavailable.
6. **Business Agent.** Eligible online services and ecommerce businesses with websites can set one up. The owner
   previews its answers, completes the checks shown and publishes it. **Publish automatically** puts an eligible agent
   live three days after it is ready; turn it off during setup, or choose Cancel launch, to hold it. It sends customers to the website to act.

**Adding the DNS record.** Copy the host and value shown in the current claim (on Squarespace Domains, Clean Streets'
Name field took `openai-business-claim.www`). Check the public record with
`dig +short TXT openai-business-claim.www.cleanstreets.io` before choosing Verify domain, and use the deadline shown
for the current attempt.

Each brand has its own profile. A profile admin can add teammates with their own ChatGPT accounts.

## Who does what

**Only the owner** signs in to ChatGPT, starts a claim, receives and enters a verification code, does the Persona
check, accepts OpenAI's terms and publishes a Business Agent. A run never does these, never enters a code or an ID,
and never creates an account. Under the owner's autonomy rule (2026-11-12) a run never logs a claim, code, check or
Insights read as open work, and never lists one in `left_open`.

**Agents, every time it applies:**

- Keep the facts a profile shows true at their source (the table below), so the profile and the website never
  disagree: business name, description, category, website, logo, contact, prices and policies.
- When one of those facts changes (an app released, renamed or removed, a new price or policy, a site's new address),
  update the website the same day and record in the table that the profile needs the same change. A claimed profile is
  changed in Business Hub only by the owner, signed in.
- Keep each website easy for ChatGPT to cite: `robots.txt` allows all crawlers and lists a sitemap, pages carry
  schema.org data that matches the profile, and the app sites keep `/llms.txt` current.
- Runs do not read Insights (they need the owner's sign-in). When the owner shares them, record the date range,
  mentions, website clicks and discovery topics in that business's metrics, and turn a discovery topic nobody has
  written for into a guide or tool, under the usual content rules.
- Keep this file's table and date current.

## Our businesses

Website changes on 2026-12-28. Use the three new addresses below in Business Hub. The owner updates any claimed profiles. Astro Jams One also accepts astrojams1.com.

Status on 2026-11-10: Clean Streets' claim is started and its domain is verified; OpenAI's decision and the Persona
check are still to come. The other three are not claimed yet. A claim is the owner's to start; no run waits on it.

| Business | Website | Kind | How it can verify | Feed or agent | Facts come from |
|---|---|---|---|---|---|
| Ouro LLC (Ouro apps) | https://ouro.llc | Online business: iPhone and iPad apps | DNS TXT on `ouro.llc`, business email or phone | No product feed (apps are sold in the App Store). An agent may be possible as an online service; check at claim time | `sites/ouro` in `astrojams1/app-sites`, kept by `ouro-website` |
| astrojams (James Thompson’s apps, [IRL Map](https://irlmap.com/) and [Why Yoga](https://astrojamsone.com/why-yoga/) under Astro Jams One) | https://astrojamsone.com | Online business under the owner's own name | DNS TXT on `astrojamsone.com`, business email or phone. Persona may ask for business registration, which a personal developer account may not have | Same as Ouro | `sites/astrojams` in `astrojams1/app-sites`, kept by `astrojams-website` |
| Vegas Microworks | https://vegasmicroworks.com | Online service business in Las Vegas, no storefront; "Vegas Microworks" is a working name | DNS TXT on `vegasmicroworks.com`, business email or phone. Settle the name before a profile is published, since a published profile cannot be removed | No feed. An agent only once there are policies to describe; never invent them. The offer is in the site repo's `AGENTS.md` | `public/` in `astrojams1/vegas-microworks` and its `AGENTS.md` |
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
| 2026-12-23 | astrojams | Include the Astro Jams One book page in the next profile description update. The existing apps brand and company stay the same. |
| 2026-12-27 | astrojams | Include the IRL Map wedding card studio and guest guide in the next Astro Jams One profile description update. |
| 2027-01-01 | Astro Jams One | Include the Pickdrift AI visibility audit and its free page check in the next site profile update. |
