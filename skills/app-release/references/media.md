# Store media: listing assets, captures and recordings

## Produce a reviewable store package

Keep everything the stores show in the app repository, beside the release ledger: the **store data** file
(`storeData`, [config](config.md)); `source/` for real native captures and editable composition sources; and
`assets/` for upload-ready images with, when render scripts make them, a manifest of platform, display type,
dimensions, source capture and build/OS provenance. Private review contact details and demo credentials stay out of
store data.

- **Copy.** Read the product's positioning and code before writing copy, and verify each feature and release claim.
  Keep this app's monetization model; one app's price or no-ads stance is no default for another. Prices belong in
  store configuration, never in screenshot text.
- **Truthful art.** Build one visual system from the app's real brand. Screenshots frame genuine native captures in
  editable artboards; previews use real app footage. Never synthesize screens, widget state or evidence, or advertise
  what the app lacks. Keep sensitive UI out of captures. Use the active image tools for raster work; simple vector
  compositions may be repo code.
- **Each platform's own build.** Capture the iOS/iPadOS and Android release-equivalent builds separately: a browser
  page is not a native preview and an iPhone screenshot is not Android evidence. Exercise a screen before advertising
  it. Keep originals, the editable source, generated assets and a manifest (platform, device, OS, build, dimensions,
  checksums, alt text).
- **Inspect before upload.** Look at a contact sheet and full-size images on each target canvas, tablets and dark mode
  included, for clipping, contrast, legibility, color and transparency. Validate pixel size, aspect ratio, alpha,
  file type and metadata length against each store's current rules, and confirm the store finished processing, not
  just that the upload returned.
- **Apple** sizes depend on display family; 1320×2868 iPhone (`APP_IPHONE_67`) and 2064×2752 iPad
  (`APP_IPAD_PRO_3GEN_129`) have been accepted. Display-type names are not literal marketing sizes; recheck which
  families the app must supply
  ([specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications)).
- **Google** takes a 512×512 icon and a 1024×500 feature graphic; phone screenshots are JPEG or 24-bit PNG without
  alpha, 320–3840 px, long side at most twice the short. A 1080×1920 artboard can frame a taller native capture without
  stretching it. Check required counts and device categories. Keep the real UI prominent, with no price, ranking or
  install-promotion overlays
  ([preview assets](https://support.google.com/googleplay/android-developer/answer/9866151)).

## Plan native and widget captures

- Before capturing, write the intended screens, widget size variants, device, build provenance and the owner's
  visual preferences into the app's release brief, and check them against the current build: a removed screen or
  unsupported size leaves the plan.
- For Home Screen and widget shots, stage the real native environment with an uncluttered, high-contrast background.
  The owner's wallpaper and gallery choices apply to that app only. Keep originals beside final art, with provenance
  that separates real rendering from decorative framing or a mockup.
- Verify each size on its native platform: one medium iOS widget capture does not verify a small family, another
  platform or Android resizing. If a locked host or missing device blocks a shot, leave it pending in the brief; never
  synthesize it, imply it was tested or reuse stale UI.
- Without native wallpaper controls, a neutral artboard may frame a crop of a genuine widget capture, as long as it
  keeps the real rendered surface, doesn't imply a full Home Screen capture, and records the crop. Framing proves no
  layout, resizing or size support.

## Review recordings and cloud-file availability

Keep the original physical recording. A shorter review copy may only trim initial idle time and drop audio; record
the change, and report only actions visible in it. A cloud file's listed size doesn't prove its bytes are local: an
iCloud file can be a dataless placeholder (zero allocated blocks, loads time out with POSIX 60). Check its download
metadata before blaming the owner's upload, download it through a supported path, then verify readable bytes, media
structure, duration and hashes before upload. Keep personal filenames, cloud URLs and tokens out of public evidence.

## Product page header, search results and iPhone Duo

These creative assets are on the "Every release" list in [promotion](promotion.md), so each needs a result or a
recorded reason before `submit --confirm`. Recheck existing placements against every updated build.

| Asset | Image | Video | Limit |
|---|---|---|---|
| Product page header | 3840x1646 PNG (21:9) | 3840x1646 MP4, 10-30 s, 30 or 60 fps | 1 |
| Search-results creative | 3:2 JPEG or PNG, 1920x1280 to 3840x2560 | 3:2 MP4, 5-30 s | 1 |
| Universal (either of the above, shown cropped: see below) | 5244x2950 PNG (16:9) | - | - |
| iPhone Duo screenshots | 1398x2034 (outer) or 2007x2853 (inner), JPEG or PNG | - | 10 for the Duo profile, both displays together |

Read the live limits from `GET /v1/appAssetLibraryRefData` before making assets (the table is a 2026-10-20 reading).
Apple's guidance: one clear idea for a first-time visitor, key art inside the template safe area, a short phrase at
most, no text restating the UI.

**A universal image is never shown whole.** Apple crops it to one band, y 415-1865 of 2950, centred across, at every
aspect ratio. That leaves about 3380x1450 at 21:9 and only **2175x1450 on a 3:2 search card**, so header art loses its
edges in search. Make search its own 3:2 file, which Apple serves whole, unless all key art fits that band. "Use header
asset in search results" on the version page shares the header, crop included.

Duo screenshots become required from April 2027 for apps built with the iOS 27.1 SDK or later; before that they are
optional unless requested. Check the date, SDK and Apple's rules rather than turning optional creative into an owner
dependency.

- **Choose artwork for its category.** Duo and other `APP_SCREENSHOTS_AND_PREVIEWS` assets show the real app; previews
  keep the native-capture rules below. Header and search art (`CREATIVE_ASSETS`) may use photography, illustration or
  brand art tied to the app's real purpose ([asset best practices](https://developer.apple.com/app-store/asset-best-practices/)).
  AI lifestyle art is fine when the owner's direction calls for it; it is not proof of a customer, test or
  endorsement. Keep UI references and generation sources, keep any shown UI real, and never invent screens, customer
  quotes, reviews or results. Add no lifestyle requirement or approval gate.
- **Respect Apple hardware and branding** ([marketing guidelines](https://developer.apple.com/app-store/marketing/guidelines/)):
  authorized Apple product imagery unchanged, or real photography; never generate, redraw or simulate an Apple device.
  Generic device art omits Apple details. No standalone Apple logo, invented Apple recognition or implied endorsement.
- **Look at Apple's crops before review.** After `assets upload`, `asc.mjs assets crops DIR` saves Apple's render of
  each creative for each slot it can fill. Look at every image, then set `cropChecked` on its store data entry to the
  file's 12-character hash (after the `@` in its reference name); `assets submit` and `assets place` refuse a creative
  without a check of its current bytes. App Store Connect's Preview (version page, "Header and Search Results", Preview;
  switch to Search Results Page, iPad and iPhone Duo) shows only placed, approved images, so on an approved version run
  it after `place`, on all three devices and both pages, and record what it showed. Try every browser before calling
  it blocked: the owner's Chrome holds an App Store Connect sign-in the built-in browser lacks (for its signed-in team
  only). An unchecked crop is unfinished work, never a caveat.
- **List, upload, place.** Add each to the store data's `assetLibrary`, `asc.mjs assets upload` under the established
  upload authorization, then `asc.mjs assets place` on the version's localization (`asc.mjs assets` lists every image,
  its state and placements). On a version Apple already approved, a placement takes only approved images: send them
  with `asc.mjs assets submit --confirm`, then `place` once they read `APPROVED`. Screenshots and previews ride only on
  an editable version; `place` skips the locked slots and says so. Images go to App Review with the version they are
  placed on; the owner may pick an approved header while the version waits for release.
- **Image-only submission** needs an approved version (`PENDING_DEVELOPER_RELEASE` counts) and refuses a draft holding
  anything but the intended images; with no approved version, assets go with the first app version. A broader scope uses a
  supported combined review. Withdrawing an active first-version submission to add art is the owner's decision. Read each asset's state before retrying
  ([Apple asset review](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-assets-from-asset-library)).

## App preview video

Every app with something to show in motion gets an app preview: it plays first on the product page, autoplays muted
and shows in search. Make one per device family the screenshots cover (iPhone, and iPad when the app runs there), up
to three per profile, on the same profile as the screenshots and in their aspect ratio (a different ratio moves it to
"A Closer Look"). Sizes as read on 2026-11-01 (read
[Apple's specification](https://developer.apple.com/help/app-store-connect/reference/app-information/app-preview-specifications)
and `GET /v1/appAssetLibraryRefData` again before relying on them):

| Profile (`placementGroup`) | Portrait / landscape |
|---|---|
| iPhone Dynamic Island and Face ID, large and medium; iPhone Duo | 886x1920 / 1920x886 |
| iPhone with Home button, 5.5" and 4" | 1080x1920 / 1920x1080 |
| iPhone with Home button, 4.7" | 750x1334 / 1334x750 |
| iPad 13", 11", 10.5" (and 12.9" also 900x1200) | 1200x1600 / 1600x1200 |
| iPad 9.7" | 900x1200 / 1200x900 |
| Mac, Apple TV / Vision Pro | 1920x1080 / 3840x2160, landscape only |

15 to 30 seconds at 23 to 30 fps, H.264 (10 to 12 Mbps) or ProRes 422 HQ, `.mov`, `.mp4` or `.m4v`, at most 500 MB,
with a stereo audio track (a silent AAC track satisfies `audioRequired`; without one the upload fails processing).
`swift $S/app-preview.swift check` reads a finished file's size, length, frame rate, codec, container, file size and
audio against them.

**Content** ([Apple's guidance](https://developer.apple.com/app-store/app-previews/), Guideline 2.3.4): footage from
the app itself at native resolution, no people or hands, plain dissolves and fades that imply no missing feature, short
legible captions (it plays muted), no prices, nothing seasonal, fictional data, and a disclosure of any sign-in,
purchase or subscription the app needs, in the footage or end frame. **Full screen only:** no device frame, bezel or
background band (App Review rejected one under 2.3.4; `check` refuses it). Captions sit on the footage with a `box`
behind each line, over the least important part of each scene (`baseline` per caption; a caption's `note` takes the
same box).

**Make it** from a Release-configuration simulator build of the exact version going to review, on seeded synthetic
data. If the Simulator GUI or its UI controller is unavailable, record the same Release app driven by the original
Xcode XCTest launcher and public XCUIAutomation APIs (`XCUIApplication.open(URL)` exercises a document app's real
open handler). Stage only invented documents, resolve the container **after** XCTest installs and launches the app,
and keep source, OS, configuration and the document's hash. Keep fixture staging in the test runner: no server,
parsed-result injection or shortcut in the shipped app. A Debug-only setup may reset isolated synthetic state before
the Release capture build is installed; record it, keep existing Health records, and still exercise real purchases,
saves and readback (local StoreKit transaction IDs can otherwise collide). Wait for system consent and pick enabled,
hittable controls when a sheet repeats a label. A stalled capture is rehearsal, not a preview.

1. Rehearse the whole tour so one-time prompts and slow first loads are out of the way, and pick inputs that read well.
   Reset the data, then record one continuous take with `xcrun simctl io <device> recordVideo --codec=h264` (status bar
   at 9:41, full battery, not charging), driven by the simulator tool's taps, typing and `touch_path` drags, with a
   second of stillness after each step.
2. Simulator recordings write frames only when the screen changes: find each moment's time from those bursts or
   `swift $S/app-preview.swift sheet <take.mov> <out.png> <frames> <from> <to>`.
3. Write a render spec beside the store data (its shape is in the script's header) and run
   `swift $S/app-preview.swift render <spec.json>`. Keep real waiting time real; cut idle stretches, never speed up the
   app's own processing.
4. `swift $S/app-preview.swift check <preview.mov> <legacy preview type such as IPHONE_61>` must report no problems;
   keep the `.render.json` receipt beside the video (it lets a full-screen app with flat edges pass the border check;
   without a current receipt the check stays in force, and it never proves what the input footage shows). Then look at
   a `sheet` of the whole cut. On the finished preview use `swift $S/app-preview.swift frame <video> <seconds> <out.png>`
   to see the full-size frames on both sides of each cut. Check taps and fades for a missing step or a flash.
   Choose the poster frame (Apple's default, 5 s, may land on a keyboard or transition).
5. Add it to store data's `assetLibrary` (`APP_PREVIEW`, its profile, `previewFrame`). Keep the video and raw take in
   the app's project home, not Git, with their SHA-256. `asc.mjs assets upload`, wait for `assets` to show it
   processed, then `assets place` on the version before `submit --confirm`.

**Previews need no owner approval** (the owner's rule for every app and run). Once `check` passes and the sheet and
frames look right, upload and place it; an older ledger gate waiting on his review is closed.

## Every update

Before any update of any app goes to review, on both stores:

1. Read what each store holds now (`asc.mjs status`, `play.mjs status`) and compare it with the store data.
2. Open each screenshot, the preview and Play's graphics beside the build being submitted. Recapture any that show a
   screen, control, text or feature the build no longer has, or miss one a player would expect.
3. Recheck previews, product page headers, search creative and Duo images; re-record a preview that shows a changed
   screen rather than trim around it. Supply what is missing (`submit --confirm` refuses an "Every release" item with
   no result or reason).
4. Reread name, subtitle, promotional text, description, keywords and Play's short and full descriptions against the
   build; correct what it no longer does and add what it newly does.
5. Write release notes (`listing.whatsNew`) for the app's audience: new features and what feels faster or smoother,
   never how. Follow the app's wording-approval rules; otherwise existing authorization covers routine listing edits.
   Never invent an exact-text approval.
6. Record the recheck, what changed and the real authorization basis before `submit --confirm` or a Play release.

Record each preview and creative's state for the marketing plan: missing, prepared, uploaded, processed, placed, in
review, approved or live, and report each by name. A focused bug-fix or information-response run still owes the
list. An owner-declined item or a demonstrated capture dependency goes in `promotion.waived.<id>` with its reason;
never call the package "optional" or "outside scope".

If a version is already waiting for review without its preview, make and upload it, then try `assets place`. A preview
cannot be placed once the version is approved, so tell the owner the choice now: withdraw, place and resubmit, or ship
without it and place it on the next version. Withdrawing gives up the queue place, so it is his decision, never a
default.

## Uploading

`asc.mjs screenshots` makes App Store screenshots match the store data, for the primary listing and each
`localizedScreenshots` language ([iOS](ios.md), "Screenshots per language"). It deletes unlisted ones only with
`ios.pruneScreenshots`, and refuses to overwrite a finished file whose bytes changed (delete it in App Store Connect
first). Run `asc.mjs status` until every screenshot reads `COMPLETE`. `play.mjs images` commits only when Play's
SHA-256 of every image matches the repository's. App previews upload only through the Asset Library (`assets upload`,
then `assets place`); Apple deprecated `appPreviewSets`.
