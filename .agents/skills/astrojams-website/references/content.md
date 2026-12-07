# Writing an app's entry

Each app is one object in `sites/astrojams/src/data/apps.json` (in `/Volumes/ssd/code/app-sites`). The site builds the
landing page, the home-page stage, the link-preview image and the structured data from it. So a good entry is the
whole job.

## Fields

`npm run check` enforces the required fields, formats, counts, lengths, alt text, `https` links and theme contrast.
These are the rules it cannot check.

| Field | Rule |
|---|---|
| `slug` | The app's short name. Never change it once shared: Marketing URLs and links point at it |
| `name` | Short name used across the site: "Space Worms", not "Space Worms: Swarm" |
| `fullName`, `subtitle` | The App Store name and subtitle, exactly (the audit flags drift). Until App Store Connect has a subtitle, use the store data's |
| `headline` | Hero `h1` and preview-card title: the app's own tagline, the headline on its store screenshots or title screen, so the page and the store say the same thing |
| `pitch` | Hero subhead and meta description, one or two sentences: what it does, for whom, why it is different |
| `audience` | Who it is for: "For arcade fans, online or offline". Specific beats broad |
| `priceNote` | Price line beside the badge, from the listing and its purchases: "Free", "$1.00 · No subscription or in-app purchases". `null` while price is undecided |
| `devices` | Only devices the build supports (`TARGETED_DEVICE_FAMILY`, or the store's iPad screenshots) |
| `icon`, `screenshots`, `lifestyle` | See [assets](assets.md). Alt text says what each screenshot shows |
| `features` | Benefits a user would care about, in the listing's or README's own terms |
| `trust` | 2 to 4 short chips. Only claims the listing, README or privacy label states: "No ads", "No account", "Processed on your iPhone" |
| `faq` | 2 to 4 questions someone asks before downloading: cost, account, privacy, offline, "is it medical advice", release timing for an app in development |
| `note` | Optional small print: disclaimers the listing makes, or that the app is in development |
| `links` | `support` and `privacy` from App Store Connect; `website` only for the app's own public site, never a private or preview URL. Omit what the app does not have |
| `spotlight` | Optional full-width band in the app's accent colour, for an idea that needs more room than a feature |

## Site-wide fields

- **`excluded`** lists the App Store records the site leaves out on purpose, each with its reason.
- **`site`**, **`developer`** and **`campaign`** are site-wide. Change them only when the owner asks or a fact
  changes. `site.copy` holds the lines that give this site its own voice on the pages it shares with the other site.
- **`campaign.providerToken`** is the `pt=` value from any App Store Connect campaign link for the personal team.

## Copy rules

- **Message match.** The headline repeats the promise the App Store page or the app's title screen makes.
- **Benefits first, specific always.** "Log only what's new" beats "Powerful importing".
- **Nothing the sources do not support.** Every number, privacy claim, price and "free" needs a source. Use the app's
  current listing, store data, privacy label, in-app purchase setup, README or its own website. An app still in
  development is labelled so in its `note` and FAQ, and its features describe the build being tested.
- **Calm and plain.** Short sentences, no hype, no exclamation marks, no superlatives about Apple.
- **Apple's wording.** `npm run check` enforces most of it. Also write "for iPhone", not "iPhone app".
- Health, money and safety claims keep the listing's own caveats (Importron is not medical advice; Newsworthy is not
  an emergency alert).

## Theme

Sample the colours from the app's icon and its screenshots: the main background, its brand accent, a soft highlight.
Then the page feels like the app. Dark apps get dark pages. `sharp` is installed in the site repository for sampling.

| Key | Use |
|---|---|
| `bg` | Page background |
| `surface` | Cards, sticky bar |
| `ink` | Headings and body text |
| `muted` | Secondary text |
| `accent` | Buttons, links, check marks, the spotlight band |
| `onAccent` | Text on `accent` |
| `highlight` | Reserved for soft accents |

`npm run check` enforces contrast between them. If a brand colour fails, darken or lighten the text colour or soften
the highlight; never drop the check.
