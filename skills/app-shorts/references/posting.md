# Posting

Posting publishes under the owner's channel. Every app on sale is already authorized (`SKILL.md`, Authority). Post
without asking, and record every post in the registry the same minute.

Before record or upload, including a retry in Studio, run [both voice checks](../../youtube-shorts/references/voice.md)
on the file being sent. Keep `scriptReview` and `voiceReview` on the episode. Use absolute paths to
`script-review.json` and `voice-review.json`. Keep the latter beside `script.md`.

## The channel

One channel for every app: the owner's (James Thompson, `UC53mA8GZ4A4103xsTvuPn5w`). Check the signed-in channel on
the Studio dashboard before the first upload of a run. Log a channel setting's old value before changing it.

## Find the app: the search phrase

Links in Shorts do not click, the creator's own included. A viewer finds the app only by typing its name into the
App Store, so every Short gives a phrase that is known to find it (`SKILL.md`, Rules).

1. **Get the phrase.** `node $S/shorts.mjs phrase <app>`. A `rank: null` means the store found none today; use the
   store name and say so in the run notes.
2. **Show it on screen in the last beat,** in the Short's own type and look, inside the safe box, for at least 1.5 s.
   "Search 'Importron health'", the phrase typed into a search bar, or the app icon beside it all work. The words are
   the Short's choice; the exact phrase is not.
3. **Lead the description with it:** the app and what it does, then "Search '<phrase>' on the App Store." `record`
   checks this line (guideline 16 has the second line).

## Public at once, never scheduled

A Short that passes the rule gate (`shorts.mjs check`, the rules checklist) and review goes public the moment it is
uploaded (`SKILL.md`, Rules). A Short `check` finds scheduled: make it public with `yt-api.mjs publish --episode ID
--confirm`, or hold it if it fails a rule.

## Only for apps on sale

There is no "coming soon" Short (`SKILL.md`, Rules).

- **A Short made for an app not on sale is held.** `shorts.mjs due` lists it under `hold`. Run `yt-api.mjs unschedule
  --episode ID --hold --confirm` (add `--live` if it already went public). It stays on the channel, private, with no
  publish time, as `held`.
- **When the app goes live,** `due` lists the held Short under `recheck`. Judge it as a new Short: the rules in force
  that day, the reviewer panel, the phrase on screen and in the first line. A held Short that says "coming soon"
  fails. Remake it, or mark it `scheduled` again with `record` and make it public with `yt-api.mjs publish`.

## Through the YouTube Data API (the default)

`youtube-growth/scripts/yt-api.mjs upload --episode <id>` prints the request (dry run); add `--confirm` to upload.
Captions cost 400 quota units through the API; burned-in text usually makes them unnecessary.
`yt-api.mjs update --episode <id> --description-file F --search-phrase P --confirm` replaces a posted Short's
description and keeps the old one in the registry as `wasDescription`.

## Comment, pin and Related video (the same hour; guidelines 22 to 24)

1. `yt-api.mjs comment --episode ID --text "Search 'Füd family' on the App Store. What meal should we try next?"
   --confirm` posts the channel's comment (no URL) and records it.
2. **Pin it** in Claude in Chrome: open `https://www.youtube.com/shorts/<videoId>`, open the comments, the comment's
   ⋮ menu → Pin → Pin. Then `shorts.mjs mark ID --pinned <commentId>`.
3. **Related video.** Use [one tab](../../app-marketing/references/browser.md) for
   `https://studio.youtube.com/video/<videoId>/edit`. Check the channel, Short and current link.
   If needed, choose the target in guideline 23 and save in that tab. A saved link to the right
   public video is proof. If Save gave no clear result, reload there once and check the target.
   Then `shorts.mjs mark ID --related <videoId>`.

All three need Chrome signed in to the channel. Never sign in.

## The walkthrough per app (the Related video's target)

Use the same [film direction](../../youtube-shorts/references/direction.md) for walkthroughs and longer work.
Astra 6.3 stages one real task through its outcome in landscape. Use its own wide master and review,
outside the vertical maker. The channel team handles the link and upload.

Each app gets one regular video (guideline 23): 16:9 so YouTube does not class it as a Short (a Short is up to 3
minutes and square or vertical), 60 to 120 s of the real app, plain captions over the action, and a description whose
first line is the store link `shorts.mjs link <app> yt-walkthrough-01` prints, then the search phrase, then
what the app is. Record it with `kind: "walkthrough"`. After upload, `https://www.youtube.com/shorts/<id>` must
redirect (303) to `/watch`: that is the proof it is a regular video. Then set it as the Related video on every
public Short of the app and `mark --related` each one.

## TikTok cross-post (the same run; guidelines 29 to 32)

Every Short made public on YouTube goes to TikTok in the same run; `shorts.mjs due` lists any public Short with no
TikTok post (`followUp` … `tiktok`). Chrome on the Mac is signed in to TikTok as `astrojams`.

1. Copy the rendered master (the episode's `file`, never a download from YouTube) into the session scratchpad;
   `file_upload` refuses other paths and takes at most 10 MB. Re-encode a larger copy with
   `ffmpeg -c:v libx264 -b:v 7500k -c:a copy`; the master stays as it is.
2. In your own Chrome tab, open `https://www.tiktok.com/tiktokstudio/upload`, `find` the hidden `input[type=file]`
   and `file_upload` the MP4.
3. Caption (at most 2,200 characters; links do not click): the hook line, then where to get it in words ("Search
   'Space Worms' on the App Store", or the address for a web product), then three hashtags led by the product's own.
   Typing `#` opens a suggestion list; finish the word with a space.
4. Open **Show more**. Turn on **Disclose post content** and select **Your brand** on promotional posts for our
   own apps or services. Use TikTok's post setting. [TikTok's promotional content rule](https://support.tiktok.com/en/business-and-creator/creator-and-business-accounts/promoting-a-brand-product-or-service)
5. Turn on **AI-generated content** when a Short contains a realistic scene made with AI. Leave it off for real
   app recordings with drawn captions or phone frames. [TikTok's AI-generated content rule](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content)
6. Post and copy the video's URL from Studio. Run `shorts.mjs mark <episode> --tiktok <url>`. A video ID with
   **Content under review** proves submission. Record the review status and check it on the next pass.
7. Post public Shorts as soon as they are ready, best YouTube performers first (guideline 31).

A Short made before the masters were kept is downloaded in Studio (the video's page, ⋮ by Save → Download; Chrome
saves it to `~/Downloads`, so move it to `/Volumes/ssd/projects/app-shorts/legacy-downloads/` the same minute). Look
at it first: an identical re-upload of a Short already on TikTok, or a pre-launch clip with a past date, stays off
TikTok with `shorts.mjs mark <episode> --tiktok-skip "why"`.

If TikTok shows a sign-in page, a puzzle, a phone or identity check, stop TikTok work and report what it showed.

## Through YouTube Studio in Chrome (only if the API is down)

The built-in browser cannot attach files; use Claude in Chrome (`file_upload`). Use it only in a browser that is
already signed in to the channel; never sign in.

1. **Files must be readable by the session.** `file_upload` refuses paths outside the session's folders: copy the
   MP4, `.srt` and a JPEG cover (under 2 MB; `sips -s format jpeg`) into the session scratchpad first.
2. Studio → Create → Upload videos, then `find` the hidden `input[type=file]` and `file_upload` the MP4. Do not
   click "Select files", which opens a native picker no tool can drive.
3. **Details:** select-all in the title and type it; type the description. The cover goes to the thumbnail
   uploader's own hidden input (`ytcp-thumbnail-uploader input[type=file]`, which accepts JPEG and PNG). The
   visible "Upload file" is a button, not the input. Audience: "No, it's not made for kids". Show more: paid
   promotion "No". **AI use "No"** for a real app recording with code-synthesised sound. Answer "Yes" only for
   realistic AI-generated people, places or events. Typing a `#hashtag` opens a suggestion list: click a heading to
   close it, not Escape.
4. **Video elements → Subtitles → Upload file → With timing:** `file_upload` the `.srt` straight onto the hidden
   captions input without clicking Continue, then Done.
5. **Visibility:** Public. Never Schedule.
6. Read the share dialog for the `youtube.com/shorts/<id>` link and record it.

Studio's checks (copyright, ad suitability) run during upload; wait for "Checks complete. No issues found." before
publishing.

## Cadence

There is no calendar, no slot and no cap (the owner, 2026-11-12). Post every Short the moment it is ready, several a
day when several are ready; never hold one for a better hour. `youtube-growth`'s `evaluate.mjs` lists the apps to
produce for, and the formats retired after three failed Shorts. No app is ever left out for failing.

## Gotchas

- **Square pixels or it is not a Short (2026-11-13).** End every filter graph with `setsar=1`; `yt-api.mjs upload`
  refuses a file whose pixels are not square.
- **A custom cover can fail right after upload** (403). Retry with `yt-api.mjs thumbnail --episode ID --confirm`.
- **Verify the cover after processing (2026-11-20).** YouTube can accept a cover during processing and still show a
  video frame. Coordinated runs use `upload --defer-cover` and set the cover after processing with `yt-api.mjs
  thumbnail --episode ID --confirm`. Compare the cover shown in Studio or served by YouTube to the episode artwork
  before recording it as verified.
- **Burned-in captions plus an uploaded `.srt` show twice** for viewers who turn captions on, and the second copy
  sits over the app. Upload a caption track only when it adds something (spoken words or sound descriptions).
  Otherwise make it match the burned-in text exactly and accept the duplication for accessibility.
- **Shorts description and comment links don't click.** The clickable paths are the Related video and the channel's
  links. Put the App Store link (with a campaign token, `shorts.mjs link`) in the channel's links and in any long
  video's description.
- **A corrected Short is a new video.** Its views start from zero; fix it before posting.
