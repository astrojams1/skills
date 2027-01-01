---
name: youtube-shorts
description: Make, check and post YouTube Shorts (vertical 9:16 video, 1080x1920) that frame well on a phone, where YouTube's own controls cover the top, the right edge and the bottom of the video and the player crops the sides. Plan every title, number, face, product screen and call to action inside the measured safe zone, check each frame with a safe-zone contact sheet before uploading, prepare the upload package (title, description, hashtags, captions, cover, settings), and re-measure from a phone screenshot when something is hidden. Use whenever making, rendering, editing, reviewing or posting a YouTube Short, a vertical trailer, promo or app video for Shorts, TikTok or Reels, or when a Short "doesn't frame well", text sits behind YouTube's buttons, or someone sends a screenshot of a Short playing.
metadata:
  version: "1.10.0"
  ledger: ledger/LEDGER.md
---

# YouTube Shorts

**Tell a story that reads on a phone.** Use [Direct the film](references/direction.md) for all
YouTube production on Codex Astra 6.3. Start with the change the viewer will see.
[Check the voice](references/voice.md) in the script and listen to the final mix at normal speed.

Done means the action reads on mute and the viewer sees what caused it. Check the text, faces,
key action and next step against the player. Hand a private cut to the reviewer.

**For an app the owner ships, use `app-shorts`** (the whole pipeline) and `youtube-growth` (the follow-up). This skill
is the craft both lean on: framing, checks, sound.

## A run

1. **Read the ledger:** the newest measurement and the open issues.
2. **Test the board and timed draft** ([Direct the film](references/direction.md)), composed for its proportions ([Compose for it](#compose-for-it-do-not-shrink-into-it)).
   Lay out each beat's text and key image in frame pixels against [assets/zones.json](assets/zones.json). Every word,
   number, face, call to action and product screen goes inside `safe` (or `safeAboveRail`). Backgrounds, colour,
   motion and a device's body still fill the frame. [references/safe-zone.md](references/safe-zone.md) explains the
   zones.
   - For video rendered from code, read the zones from that file. Assert each text element's box in tests, rather
     than copying numbers.
   - Assert the composition too: a device runs off the frame, clears the rail, and is not a thumbnail.
3. **Render, then check every frame.**
   - [Check both sides of each cut](references/direction.md#check-the-export). A flash can fit between the tiles below.
   - Run `node scripts/safe-zone.mjs <video> --every 0.5` and look at each tile. Run `--at <s>` full size for any
     beat that comes close. Move and re-render anything readable in red or crossing the green line.
   - Run `swift scripts/legibility.swift <video> --every 0.5`. Fix every word it lists.
   - Check the cover the same way.
   - Look at the busiest beats under the real overlay (`fit-screenshot.py --preview`) and judge them as a viewer would.
4. **Hand the film to the channel team.** For a creation request, stop at the private master.
   The channel team handles independent review and the remaining steps. Package the upload with [references/posting.md](references/posting.md).
5. **After posting, watch it on a phone** as the owner and as a viewer. Screenshot the busiest frames. If anything is
   covered, measure again (`references/safe-zone.md`, "Measuring again").
6. **Update the ledger:** the run, any new measurement, and lessons.

## Compose for it; do not shrink into it

The safe box is nearly 2:3. Do not scale a layout made for the whole frame down until it fits. That makes a whole
phone a thumbnail, and a headline set for 1920 px outweighs it (James, 2026-10-21). Recompose instead:

- **Keep the action clear.** Stage a scene around a person, a choice or a game. Cut to the actual
  product full bleed when it matters. A character can hold a prop. Keep the interface out of a mock phone.
- **Leave room for plain captions.** Check the longest line over the busiest picture.
- **Move what does not fit.** Change the staging or the camera before shrinking the subject.
- **Look through the real overlay.** Lay a screenshot's controls over new frames (`fit-screenshot.py --preview`)
  before rendering the whole film. The zone boxes show what is hidden, not whether the picture works.

## Make it worth watching

A tour of features is an ad, and people swipe past ads. Give each Short a moment of its own.
See `app-shorts/references/creative.md` for the plan and how to score the story and sound.

- **Say what it is.** By three seconds the viewer knows what the product does and what it works with, named
  (Function Health, Apple Health). A clever hook that never explains the product gets a swipe and no install.
- **Stop the scroll on the first frame,** before any words are read.
- **One clear payoff.** Stage it if that's quicker.
- **Direct the sound.** Time speech, room tone, real product sounds and effects to the action.
  Use `scripts/soundtrack.mjs` for effects. Keep pauses where they add meaning.
- **Rehearse the inputs first.** Try candidate inputs before recording and keep the ones whose output is funny or
  striking.

## App videos from screen recordings

Keep the product's own pixels. Use a verified take or a published example when it shows the exact
event. Frame the action full bleed. Never rebuild the interface. A real game can carry a whole story.
For a film about a person, cut back to the effect on them.

For a native take, `app-release` has `app-preview.swift render`. Use `size: [1080, 1920]` and follow
the subject with `shift`, `zoom` and `focus`. Keep key details inside x 96–864. Recheck the player overlay on the moves.

## Shorts in 3D

Use [Blender](references/blender.md) for a moving camera, lighting and real physics.
Mark captions `safe` in frame pixels. Check the film with the same overlay and reviews.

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
