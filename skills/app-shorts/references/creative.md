# Making each Short from scratch

Every Short starts from a fresh creative plate (the owner, 2026-11-11). Take big creative risks, never run the same
experiment twice, and do not reuse music, layouts or assets from Short to Short. Watch every cut and iterate until it
is good enough for the owner's body of work.

## Start from what already worked

Before any plan, watch the channel's best Shorts and rank every Short by views and average percentage viewed
(`node ../../youtube-growth/scripts/yt-api.mjs pull`, then the registry). The best so far, what they share and what
the owner rejected are in `../ledger/verdicts.md`. "Creative risk" means a fresh input and a fresh look inside the
pattern that works, not a gimmick on top of the product.

Every plan names which best Short it learns from and how. Every reviewer pack includes frames from the three best
Shorts as the reference: "is this at least as good as these?"

## The creative plan

Write it in the episode folder (`plan.md`) before recording, in plain marketing language a non-engineer could
read. Measurements, frame times and QA notes go in `qa/`, never in the plan. Short and specific:

- **The pitch, first.** Four lines before anything else: who this Short is for (the buyer, not "a viewer"), the
  problem they feel, what the app gives them (an outcome, not a button), and why they would download it today. Then
  the one sentence the Short leaves in their head. Read the app's listing, site and positioning for these; never
  invent a benefit the app lacks. Example: "Parents of a child working on speech sounds. Practice between therapy
  visits is a fight. In Pipsqueak, Pip leads short sessions the child follows without reading, with a star for every
  try. Leave them with: speech practice my kid will actually do."
- **The idea in one line,** built to land the pitch, something a person would describe to a friend: "a robot eats a
  crumpled lab report and prints Apple Health charts", not "before → after of import".
- **What the app is, by second 3.** The exact words or picture that tell a stranger what the app does and what it
  works with (Function Health, Apple Health, the App Store game genre). If the idea cannot carry that, change the
  idea.
- **The experiment.** One sentence: what this Short tests that no earlier one has, and the number that will say
  whether it worked (hook retention at 3 s, average percentage viewed, shares, comments, clicks to the App Store).
- **The dimensions.** Fill each one, then check `../ledger/experiments.md`: at least three must differ from every
  earlier Short on the channel, and the look and sound must differ from all of them.

| Dimension | Some of the range (go beyond it) |
|---|---|
| Premise | demo, skit, parody (nature documentary, infomercial, true crime, sports commentary), confession, challenge, ASMR, time-lapse, tutorial, myth-buster, POV, unboxing, mock trailer, text-message drama |
| Point of view | the app's mascot speaks, a parent's diary, a narrator, the data's own view, a rival, no one |
| Footage | a 3D scene built in Blender from the product's own picture (`../../youtube-shorts/references/blender.md`), the real app full screen, the app inside a staged scene, split screen with the problem, the screen's elements pulled out and animated, macro of a device, photographed props |
| Type | a typeface chosen for this Short, its size, case, weight, where it sits, how it moves (kinetic, typed, stamped, handwritten) |
| Colour | a palette chosen for this Short; app colours, the opposite, monochrome, one accent |
| Sound | music arranged from scratch in a genre chosen for this Short, the app's own sounds as the score, foley, a voice, silence and one hit |
| Structure | hook → payoff, countdown, loop, escalation, reveal at the end, two halves, cold open |
| Length | 7 to 15 s by default (`guidelines.md` 3); a 6 s loop; longer only when the story needs it |

## The script gate (before any footage)

A well-made Short of a weak story still fails, and we cannot judge our own story (James, 2026-12-02).

1. **Read the scripts that passed, then write the script** in `script.md`. [passed-scripts.md](passed-scripts.md)
   holds them and the shape they share: one person's want asked in the first two seconds, one action in the app, a
   physical payoff in the same scene that the viewer could try themselves. Write the pitch (above), then every beat
   in order, with the time, what is on screen, every word shown or spoken, and the sound; then the title, the
   description and the pinned comment.
2. **Two fresh judges read it,** one after another (the Mac's helper count), with no plan, scores or earlier answers.
   Each gets its prompt from [judge-prompts.md](judge-prompts.md) word for word; a maker adds nothing to it:
   - **The story judge** is a direct-response creative director who has never heard of the app. Give it the
     script and the app's App Store listing text, nothing else. It scores 1 to 10, each with one line of why:
     **hook** (the first 2 seconds give the buyer a reason to keep watching), **problem** (a want or pain the
     buyer already feels, in their words), **benefit** (what the app does for them, shown, not a mechanic or a
     feature tour), **desire** (a buyer would want it after watching), **clarity** (one idea a stranger could
     retell), **believability** (true to the listing, no overpromise), **ending** (a recognizable app name and a
     reason to search now). The name can be read or heard. Score how naturally the ending uses the app's name,
     how easily viewers can read the search instruction and why they would act. The verified App Store phrase may
     include the subtitle. Name any beat that sells a mechanic the buyer does not care about ("the beat goes
     silent and comes back") and give a verdict: `excellent`, `good` or `weak`.
   - **The disclaimer counter** lists and counts every audience-facing disclaimer, disclosure, caution, hedge,
     production note or legal line about the product or ad. Give the exact words from the script, title,
     description or comment ("computer-generated", "not medical advice", "results may vary", "staged", "demo data").
     Treat real product status and character dialogue as story content unless they disclaim a product claim.
     Casting, shot and editing directions count when the audience reads or hears them as a production note.
3. **Pass:** the verdict is `excellent`, every story score is 8 or more with a mean of 9 or more, and the disclaimer
   count is 0. Save both answers, round by round, in `qa/script-review.json`, with the last round as `final`:
   `{ "story": { "verdict", "scores": { hook, problem, benefit, desire, clarity, believability, ending } },
   "disclaimers": { "count", "found": [] } }`, and point the episode's `scriptReview` at it.
4. **Not yet: loop until it passes (James, 2026-12-03).** A failed round is never the end of the app's Short. Save
   the round in `qa/script-review.json`, then hand the writer both judges' full answers (every score, its one line
   of why, the beats they named, the disclaimers found) and the tally of every round so far
   (`node ../scripts/shorts.mjs notes qa/script-review.json`). The writer rewrites and says in `script.md` what
   changed for each note. Fresh judges score the rewrite. Repeat until the script passes.
   - **Fix what has held every round down,** the scores in `neverReached` first, not only the last round's notes.
     Answering one note at a time sent Data Center's writer back and forth for 39 rounds.
   - **Answer a mechanic note with the buyer's choice,** never by cutting the product out. Make the beat the
     viewer's own decision with its payoff in the same shot ("You're gold. Cut across now?"). A result montage or
     an onlooker's envy in its place held benefit and desire at 8 or below in every Data Center round.
   - **After three rounds on one idea without a pass,** start a new angle from passed-scripts.md: a different scene
     and want, built on what every judge so far asked for, not the same scene re-cut.

   If the session ends mid-loop, the next pass resumes from the last round's notes and the tally; it never starts
   over or logs the app as done. Never film a script that has not passed, and never lower the bar to pass it.

## The bar

Judge every round against each line below. The weakest line is what to fix next; the bar is not a pass mark (see
"The reviewer panel").

1. **Sells.** A buyer who watched it could say what the app does for them and wants it. Nothing on screen or in
   the description works against that: no disclaimer, disclosure, production note, internal jargon or awkward
   phrasing ("Pipsqueak Ouro"). Score this first; a Short that does not sell is not done, however well made.
2. **Stops the scroll.** The first frame is already interesting, before any words are read.
3. **Says what it is.** By 3 seconds a stranger knows what the app does and what it works with.
4. **Original.** It does not look or sound like any earlier Short on the channel, or like a template.
5. **Legible.** Every word is readable on a phone at a glance: `legibility.swift` passes at 4.5:1, nothing sits
   under YouTube's controls, no line is on screen too briefly to read.
6. **Sounds good.** Real instruments or real sound, mixed well, about -14 LUFS, the voice clear if there is one.
7. **Crafted.** Timing, motion and cuts feel deliberate; no frame looks like a mistake.
8. **Honest about the product.** It shows what the product can do; staging and editing are fine.
9. **Earns an action.** A viewer would comment, share, rewatch or look the app up.
10. **Obviously an iPhone app, and obviously easy.** The app's own screens run full bleed, large and real
   (guideline 4: no phone body, bezel or window), never a cartoon of them; a caption can say "on iPhone". The app's
   part is the shortest real path to the result, with the cleanest screens; never linger on dense lists, forms or settings. If it looks complicated, it is wrong, however
   true it is.
11. **Findable.** A viewer who wants the app knows what to type: the search phrase is on screen in the last beat,
   readable for 1.5 s or more, and on the description's first line (`posting.md`, "Find the app").

Every reviewer gets the owner's verdicts (`../ledger/verdicts.md`). Passing every automated check is necessary but
not enough.

**No gambling imagery for Vegas Microworks** (slot machines, chips, cards, casino lights or language): the owner's
standing rule. Read each business's own marketing skill rules before the plan.

## Sound

Score each Short from scratch. Never reuse another Short's bed.

- **Music from Apple Loops.** About 1,700 real-instrument loops live in `/Library/Audio/Apple Loops/Apple/` in many
  genres. Choose a genre for the idea, then arrange: pick a drum loop, a bass and one or two melodic parts in the
  same key and tempo, lay them out in ffmpeg (`amix`, `adelay`, `atrim`, `afade`), and build the arrangement so it
  drops out, enters or hits where the picture does. Apple's licence lets us use the loops royalty-free in our own
  compositions; never publish a loop on its own. Log the loops used in `experiments.md` and do not use the same loop
  twice on the channel.
- **The app's own audio,** recorded with the take, when the app has sound (games, Rhythm, Giraffe Stretch).
- **Foley and effects** with `soundtrack.mjs` cues or recorded sound, cut to the picture.
- **A voice** only as a deliberate character. The Mac's built-in voices are robotic: a robot mascot (Importron)
  can own that; a parent narrator cannot. Otherwise the owner's voice, recorded by the owner.
- **No sine-wave beds.** `soundtrack.mjs` music is retired.

Measure every mix: `ffmpeg -i cut.mp4 -af ebur128=peak=true -f null -` (about -14 LUFS integrated, true peak under
-1 dBTP, no clipping, the music under any voice), and look at a spectrogram (`-lavfi showspectrumpic=s=1024x512`)
for real instruments, not sine tones.

## Type and colour

- **Sans-serif only, everywhere in a Short (James, 2026-12-02):** captions, titles, end card and cover. Subtitles
  are a simple, very clear sans-serif (SF Pro, Helvetica Neue, Avenir Next, Inter and the like). No serif or slab
  face, not even as an accent. `record` and `upload` refuse a cut whose design review lists a serif font.
- **Vary the look, not the clarity.** Weight, size, case, colour, placement and motion can change from Short to
  Short; no house style. Do not reuse the previous Short's face, size and box.
- **Contrast is not taste.** A caption's every word reaches 4.5:1 against what is behind it. An accent word in the
  app's brand colour over a background of the same hue fails. Put text on a solid or shadowed ground when the
  picture behind it moves.
- How many words and how long each line holds: `guidelines.md` 10 to 12.

## Watching it

A contact sheet is not watching. Each round, also pull every frame of the first three seconds and of each
transition at full size, and judge the cut as a viewer on a phone would: what is this, does it look easy, would I
want it. You cannot hear it, so measure the sound and say what you measured. Write down the weakest moment and what
changes. A cut that reads as "fine" is not done.

## The reviewer panel (the posting gate)

The owner does not review Shorts (2026-11-12). Three independent reviewer subagents do, each round, and a Short posts
when all three are happy. None of them sees the creative plan, the scores you gave, or another reviewer's answer.

Give each the same pack: the 0.5 s contact sheet; every frame of the first three seconds and of each transition at
full size; the cover; the title and description; the audio report (loudness, true peak, a spectrogram image, and a
plain list of what plays when); the bar above; and the output of `node ../scripts/shorts.mjs rules <app>`, loaded
fresh every time. If `rules` reports a missing source, fix it before the panel runs. Each has one lens:

1. **The buyer.** Someone the app is for (a Function Health member, a parent, a casual mobile gamer), scrolling
   Shorts on a phone. Would they stop? By 3 seconds, do they know what this is and that it is an iPhone app? Does it
   look easy? In their own words: what would this app do for them, and would they download it now? Anything that
   made them want it less (a disclaimer, a weird name, a mechanic they do not care about) is named.
2. **The designer,** sent `../assets/designer-prompt.md` word for word. A senior visual designer who judges the picture alone: it gets the contact sheet, the full-size
   frames and the cover, and nothing about the story. It scores 1 to 10, each with one line of why:
   **typography** (simple, clear sans-serif; sized and placed so every word reads at a glance), **composition** (one
   focal point a frame, intentional space, nothing under YouTube's controls), **colour** (a deliberate palette,
   strong contrast, nothing muddy or clashing), **motion** (cuts, moves and pacing feel deliberate, nothing janky),
   **polish** (no glitch, artifact, blurry or stretched frame; it looks professionally made, not like a template),
   **iphone** (the app's own screens, full bleed, look great and easy; the missing phone body is never a fault).
   It lists every typeface it sees, says whether any is a serif, and gives a verdict, `pass` or `not yet`, with the ugliest frame named. It never asks for a house style:
   a fresh look is welcome as long as it is beautiful.
3. **The skeptic.** Truth, clarity, brand and selling: is every claim real, is the app on sale today (a "coming soon"
   Short fails), does it say what the app is, can a viewer find it from the search phrase, any pricing line, anything
   ugly or busy, any disclaimer, disclosure or caution line (a fault in itself: guideline 16), any word that does not
   help sell, anything that repeats an owner verdict? The skeptic checks every rule in the pack, one by one, and names
   each breach with the rule's words. Only a written rule is a breach: a real headline the app shows, even one naming
   a public figure, is never one.

The buyer and the skeptic answer with scores on every line of the bar, the single weakest moment, and what to
change. Their feedback drives the next round; it is not a pass mark. A Short that breaks a written rule or repeats a
recorded verdict fails as a **rule breach**: a concrete fault, never a taste note, fixed before posting in any round.

**The designer's answer is a gate:** it passes when the verdict is `pass`, every design score is 8 or more, and no
typeface is a serif. Save its last answer as `final` in `qa/design-review.json` (`{ "verdict", "serif", "fonts": [],
"scores": { typography, composition, colour, motion, polish, iphone } }`) and point the episode's `designReview` at
it. If it has not passed after the third round, change the look itself (type, palette, composition), not the
details, and judge again with a fresh designer; never post a cut it failed.

Run at most three rounds (the owner's rule, 2026-11-12). After the third, fix every concrete fault the last panel
named (a rule breach, a disclaimer or disclosure, an ending that is not the app's name, a pricing line, a glitch or
blank frame, unreadable words, an untrue claim, not saying what the app is, no search phrase, not obviously an iPhone
app) without another round, then post. Taste notes ("feels like a template") guide the next Short, not this one.
