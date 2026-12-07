# Coordinating with releases, the App Store and the websites

Shorts are one surface of each app's marketing. Keep them in step with the others.

## With app-release

- **A first release unlocks the app's Shorts** (`SKILL.md`, Rules): `app-marketing` sets the profile's stage to
  `live`, and `shorts.mjs due` lists any `held` Short to re-check.
- **A release is an episode.** When `app-release` ships a feature (What's New names something people can see),
  add an `idea` episode for it in the registry. Record it from the release build once it is live. The app
  preview's take is real footage of the same build. Reuse its moments for a Short's B-roll, but cut the Short for
  YouTube: a hook, one payoff, the length in `guidelines.md` 3, sound.
- **Promotion checklist.** `app-release/references/promotion.md` lists YouTube Shorts; its release brief should say
  which episode, if any, goes out with the release.

## With the App Store

- **Attribution:** links from YouTube use `shorts.mjs link <app> <campaign>`, in channel links and long-video
  descriptions, the places where links click. App Store Connect → Analytics then reports product page views,
  downloads and proceeds per campaign. Record each team's provider token in the registry's `teams` (App Store
  Connect → Analytics → Campaigns shows it). Without it the link works but is unattributed.
- **What app-marketing reads:** `shorts.mjs views` (public Shorts only). The registry's statuses are defined at the
  top of `scripts/shorts.mjs`. A profile's Shorts item carries `requires: live` until the app is live, so
  `marketing.mjs next` lists it only then.
- **Promotional text** can echo a running series ("As seen on our Shorts: …"); it changes without App Review
  (`asc.mjs listing`).

## With the marketing websites

- Each app's page on the Ouro site (`ouro-website`) or the astrojams site (`astrojams-website`) is its Marketing
  URL. Link the channel from the site's footer or an app page only through those skills' own update path. The
  shared showcase in `astrojams1/app-sites` changes both sites at once.
- The showcase has no video slot yet (`ouro-website`'s ledger). Do not hand-edit embeds into a site; when a slot
  exists, the registry's live episodes (`videoId`) are its source.

## With the owner's channel

- Channel links (App Store, websites) and the channel description are channel settings (`SKILL.md`, Authority).
  Every claim in them follows the same sourcing as the apps' listings.
- Do not post to a platform the owner has not set up; each needs its own account and overlay checks (`youtube-shorts`
  open issue 2). TikTok is set up (`posting.md`).
