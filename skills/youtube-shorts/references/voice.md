# Does it sound like a person?

Use both checks for each YouTube film, long or short, on the first cut and on fixes
(James on One More Book, 2026-12-20). Keep both results in the episode folder.
Here, `V` is the current export's `skills/youtube-shorts/scripts` folder.

## Read the script before making the film

Who is talking to whom, and why now? Put the exact read under `## Spoken words` in
`script.md`. End it at the next heading. Keep shot cues, subtitles and copy out of the read.
Tell it to one person first. Then break it into captions. Let the actor breathe where a
thought changes. A caption break need not end a sentence.

Ask the fresh story reader to read those words alone. Would they say them that way?
Listen for a sales pitch in a friend's mouth, a string of punch lines, a missing link or
a sentence that needs a race to the end. A quick reaction may be just right. Quote a line
and say why. For example, “He picks. I do the dragon.” sounds like a shot list. A dad
might admit he was hoping his son would pick the dragon book.

Save the reader's `{verdict, quote, note}` under `final.story.voice` in `script-review.json`
(or `final.voice` for a film without a story rubric). Use `pass` or `revise`. Keep the exact
quote. Save the top-level `scriptSha256` from the version the reader got. Run these in order.

```sh
node "$V/voice-review.mjs" fingerprint .
# Give that script to the reader. Save the answer and hash.
node "$V/voice-review.mjs" script .
```

On a miss, rewrite and get a fresh read. Keep the other script checks. Fix the words
before a take. If the words change later, start here again.

## Listen to the actual sound

Record a whole thought in one take. Try a different read if a pause feels forced or a
line gets squeezed. Cut picture and captions to the best read. Give up a line before
speeding up speech. Words per minute can hide a rushed phrase between long gaps.

Play the whole exported mix at 1× with eyes closed. Then watch with sound on.
Can you follow the thought on one listen? Check breaths, emphasis, warmth, joins,
pronunciation, lost words and sounds that mask the voice. Compare with the approved
read. Note the weakest spot and its time. Recast, retake or remix as needed and play
the result again. Keep the last fault and what changed in the film notes.

Use audio playback in the video tool. If the maker only gets text, run
`node "$V/listen.mjs" cut.mp4 0 45`: Astra 6.3 hears the file itself and reports. This sends sound
to the owner's Personal speech account. Use only cleared audio. Cover the full film
in overlapping excerpts, moving the start time forward. Check quotes and times against
the file. Exit 2 means revise, 1 means no usable answer. Fix the problem and listen again. The listener only reviews. Astra makes all fixes. A transcript, waveform,
loudness reading or picture review alone cannot pass. If neither route can hear it,
save the cut for a session with sound and resume there.

Run `node "$V/voice-review.mjs" fingerprint . cut.mp4` on the file heard. Save its
`masterSha256` and the approved `scriptSha256` in `voice-review.json`. Add the listener's
`verdict`, `heard: true`, `speed: 1`, `at` in seconds, a verbatim `quote` from the script
and a `note` on that delivery. Keep each attempt. For a long film cover each scene
and the joins in the notes. Never fill in a pass from the hashes.

Run `node "$V/voice-review.mjs" check . cut.mp4` on the exact master before handoff,
on resume and before upload, including browser uploads. Substitute the real file
name. If it changes, listen again. Keep the episode open until both checks pass.

## When nobody speaks

For a film meant to have no speech, use `[none]` as the read and quote. Explain why
in the notes. Use `unvoiced` on both reviews. Listen to any sound track as above.
Only a planned film with no audio stream may use `silent: true` instead of a listen.
Missing dialogue needs repair.
