---
name: youtube-shorts
description: Make, check and post YouTube Shorts (vertical 9:16 video, 1080x1920) that frame well on a phone, where YouTube's own controls cover the top, the right edge and the bottom of the video and the player crops the sides. Plan every title, number, face, product screen and call to action inside the measured safe zone, check each frame with a safe-zone contact sheet before uploading, prepare the upload package (title, description, hashtags, captions, cover, settings), and re-measure from a phone screenshot when something is hidden. Use whenever making, rendering, editing, reviewing or posting a YouTube Short, a vertical trailer, promo or app video for Shorts, TikTok or Reels, or when a Short "doesn't frame well", text sits behind YouTube's buttons, or someone sends a screenshot of a Short playing.
metadata:
  version: "1.4.0"
  ledger: ledger/LEDGER.md
---

# YouTube Shorts

**Frame every Short for the phone, from the first storyboard.** Fixing it after posting means a new upload, and a new
upload starts from zero views.

Done means: no readable text, number, face or call to action sits in a keep-out zone, on the contact sheet or on the
phone. The upload package is complete.

**For an app the owner ships, use `app-shorts`** (the whole pipeline) and `youtube-growth` (the follow-up). This skill
is the craft both lean on: framing, checks, sound.

## A run

1. **Read the ledger:** the newest measurement and the open issues.
2. **Storyboard for the safe box,** composed for its proportions ([Compose for it](#compose-for-it-do-not-shrink-into-it)).
   Lay out each beat's text and key image in frame pixels against [assets/zones.json](assets/zones.json). Every word,
   number, face, call to action and product screen goes inside `safe` (or `safeAboveRail`). Backgrounds, colour,
   motion and a device's body still fill the frame. [references/safe-zone.md](references/safe-zone.md) explains the
   zones.
   - For video rendered from code, read the zones from that file. Assert each text element's box in tests, rather
     than copying numbers.
   - Assert the composition too: a device runs off the frame, clears the rail, and is not a thumbnail.
3. **Render, then check every frame.**
   - Run `node scripts/safe-zone.mjs <video> --every 0.5` and look at each tile. Run `--at <s>` full size for any
     beat that comes close. Move and re-render anything readable in red or crossing the green line.
   - Run `swift scripts/legibility.swift <video> --every 0.5`. Fix every word it lists.
   - Check the cover the same way.
   - Look at the busiest beats under the real overlay (`fit-screenshot.py --preview`) and judge them as a viewer would.
4. **Package the upload** with [references/posting.md](references/posting.md).
5. **After posting, watch it on a phone** as the owner and as a viewer. Screenshot the busiest frames. If anything is
   covered, measure again (`references/safe-zone.md`, "Measuring again").
6. **Update the ledger:** the run, any new measurement, and lessons.

## Compose for it; do not shrink into it

The safe box is nearly 2:3. Do not scale a layout made for the whole frame down until it fits. That makes a whole
phone a thumbnail, and a headline set for 1920 px outweighs it (James, 2026-10-21). Recompose instead:

- **The product is the subject.** Show a device large, its body running off the frame's bottom edge under YouTube's
  title, so its lower edge is never seen there. A phone that ends just under the title reads as a mistake. Only what
  its screen shows has to be in the box. Centre it a little left of the frame's centre (x ≈ 520) so it clears the
  action rail.
- **Headlines are captions.** One line, about 60 px, above the picture. Big type is for scenes that are only type.
- **Move what does not fit, don't shrink everything.** A notification can rest nearer the clock and lift up and out.
  A card can rise a short way instead of across the title.
- **Look through the real overlay.** Lay a screenshot's controls over new frames (`fit-screenshot.py --preview`)
  before rendering the whole film. The zone boxes show what is hidden, not whether the picture works.

## Make it worth watching

A tour of features is an ad, and people swipe past ads. A Short has to be a moment, and each one is its own piece of
work: `app-shorts/references/creative.md` has the plan, the bar it is scored against, and how to score the sound.

- **Say what it is.** By three seconds the viewer knows what the product does and what it works with, named
  (Function Health, Apple Health). A clever hook that never explains the product gets a swipe and no install.
- **Stop the scroll on the first frame,** before any words are read.
- **One clear payoff.** Stage it if that's quicker.
- **Sound on, scored for this Short.** Real instruments (Apple Loops arranged for the idea), the app's own sound,
  foley or a character's voice. Never reuse a music bed across Shorts; the synth bed is retired (James, 2026-11-11).
  `scripts/soundtrack.mjs` adds cued sound effects.
- **Rehearse the inputs first.** Try candidate inputs before recording and keep the ones whose output is funny or
  striking.

## App videos from screen recordings

For an app with native footage (an App Store preview take, say), don't build a new tool. Render the Short with
app-release's `app-preview.swift render` at `size: [1080, 1920]`:

- **Move the phone to each scene's subject** with a per-clip `shift`, eased like a camera. A home screen sits low with
  its first rows and goals in the box. A form scrolls up so its chips and button clear y 1440. One fixed position
  cannot show both at a readable size.
- **Fade the background over the top and bottom** (`fade`). Make it solid above the caption line and from just under
  the safe box. Then the phone slides under the caption and never shows its lower edge under the title. Check the
  move frames too: a phone raised far enough shows its bottom edge unless the bottom fade is solid by then.
- **One caption line, about 60 px, centred on x 480** (`caption.centerX`), at most ~22 characters. A hook may run two
  lines at 80 px in the empty middle of the screen. Boxed captions (`box`) stay legible over the device.
- **Punch in with `zoom` and `focus`** on the row that carries the number, with a short `move`. Keep zoomed content
  inside x 96–864. A zoom wider than ~1.2 pushes edge chips into the crop.
- **Split a call to action into its own caption** instead of a note that lands on the phone's status bar.
- **Open on the product already moving and end where it began**, so the loop is seamless.

Füd's spec (`store/source/shorts/fud-short.json` in its repository) is a worked example.

## Shorts in 3D

When the idea needs depth, a moving camera or physics, build it in Blender ([references/blender.md](references/blender.md)):
the product's own picture breaks apart and lands, a game's world becomes a diorama, a card drops onto a stack. Place
every caption by frame pixels and mark it `safe`; the kit stops a render that breaks the safe box. Then check and
score the cut like any other. A phone spinning on a studio floor is not a 3D idea.

## Gotchas

- **The overlay is invisible everywhere but the phone.** Rendered frames, editor previews and a browser all show the
  whole frame. The contact sheet is the desk check; the phone is the proof.
- **The safe box is off centre.** Centre wide elements on its middle, not the frame's (`references/safe-zone.md`).
- **The owner sees more chrome than viewers.** Analytics, the view count and "Share your video" sit in the owner's
  bottom stack. Design for the larger one; the owner will judge the video from that view.
- **`safe-zone.mjs` needs ffmpeg and `fit-screenshot.py` needs numpy and Pillow.** A Mac may have neither
  (`brew install ffmpeg`; a venv for the Python). App previews don't need them, so their absence goes unnoticed until
  the check.
- **Screenshots carry the owner's face, handle and stats.** Record numbers, not images, in a public repository.

## Ledger

`ledger/LEDGER.md` is append-only. Read it before a run. After one, add the run row, any measurement, and an open issue
for anything the skill got wrong. Change a zone only with a new measurement behind it. Add a version row when the skill
changes.
