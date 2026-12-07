# Writing an app's entry

Each app is one object in `sites/ouro/src/data/apps.json` (in `/Volumes/ssd/code/app-sites`). The site builds the
landing page, the home-page card, the link-preview image and the structured data from it. So a good entry is the whole
job.

## Fields

`npm run check` enforces the required fields, formats, counts, lengths, alt text, `https` links and theme contrast.
These are the rules it cannot check.

| Field | Rule |
|---|---|
| `slug` | The app's short name. Never change it once shared: App Store Marketing URLs point at it |
| `name` | Short name used across the site: "Giraffe Stretch", not "Giraffe Stretch: ABC" |
| `fullName`, `subtitle` | The App Store name and subtitle, exactly (the audit flags drift) |
| `headline` | Hero `h1` and preview-card title: the app's own tagline, the headline on its store screenshots or title screen, so the page and the store say the same thing |
| `pitch` | Hero subhead and meta description, one or two sentences: what it does, for whom, why it is different |
| `audience` | Who it is for: "For the grown-ups who tag along". Specific beats broad |
| `priceNote` | Price line beside the badge, from the listing and its purchases: "Free · Optional one-time purchases". `null` while price is undecided |
| `devices` | Only devices the build supports |
| `icon`, `screenshots` | See [assets](assets.md). Alt text says what each screenshot shows |
| `features` | Benefits a parent would care about, in the listing's own terms |
| `trust` | 2 to 4 short chips. Only claims the listing or privacy label states: "No ads", "No account", "Nothing uploaded" |
| `faq` | 2 to 4 objections a parent would raise before downloading: account, cost, privacy, age, "is it therapy" |
| `note` | Optional small print: disclaimers the listing makes (data sources, "not medical advice") |
| `links` | `privacy` and `support` from App Store Connect; omit what the app lacks. `website` only for the app's own public site, never a private or preview URL |
| `iconNote` | Why the icon is provisional, so the next run replaces it |
| `spotlight` | Optional full-width band in the app's accent colour, for an idea that needs more room than a feature. Moment to Meaning uses it for how AI and people work together; `note` carries the makers' caveat |
| `humanSupport` | Optional: how the app leads families toward real people. Every app that has it appears in the home page's "AI and people, together" section |

## Site-wide fields

- **`excluded`** lists the App Store records the site leaves out on purpose, each with its reason.
- **`site`**, **`developer`** and **`campaign`** are site-wide. Change them only when the owner asks or a fact
  changes. `site.copy` holds the lines that give this site its own voice on the pages it shares with the other site.
- **`campaign.providerToken`** is the `pt=` value from any App Store Connect campaign link (App Analytics →
  Acquisition → Campaigns; one value for the whole account). With it set, App Analytics shows which part of the site
  drove downloads.

## Copy rules

- **Message match.** The headline repeats the promise the App Store page makes. A visitor who taps through should
  see the same words, colours and screenshots.
- **Benefits first, specific always.** "Log a shared meal once" beats "Powerful meal logging".
- **Nothing the sources do not support.** Every number, privacy claim, price and "free" needs a source. Use the app's
  current listing, store data, privacy label, in-app purchase setup, or its makers' own materials. A subscription
  anywhere in the app means no "no subscription" claim for that app or for Ouro as a whole. A feature the makers
  describe as in development is written as coming ("is being built to…", "you'll be able to…") with their caveat.
- **The makers' words win.** When the app's team names wording they love, use it verbatim (Moment to Meaning's pitch
  is Jinjin's paragraph).
- **Calm, warm, plain.** Short sentences, no hype, no exclamation marks, no superlatives about Apple.
- **Apple's wording.** `npm run check` enforces most of it. Also write "for iPhone", not "iPhone app".
- AI-generated voices or AI features are disclosed where the listing discloses them.

## Theme

Sample the colours from the app's icon and its screenshots: the main background, its brand accent, a soft highlight.
Then the page feels like the app. `sharp` is installed in the site repository for sampling pixels.

| Key | Use |
|---|---|
| `bg` | Page background |
| `surface` | Cards, FAQ, closing panel |
| `ink` | Headings and body text |
| `muted` | Secondary text |
| `accent` | Buttons, links, check marks, the spotlight band |
| `onAccent` | Text on `accent` |
| `highlight` | Reserved for soft accents |

`npm run check` enforces contrast between them. If a brand colour fails, darken the text colour or soften the
highlight; never drop the check.
