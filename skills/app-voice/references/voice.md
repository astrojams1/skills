# Voice guide

## Decide what to fix

Keep a short scene that reproduces the problem. Compare the same line at four points, the source, the edited file, the app bundle and the running app. Match levels before judging tone. Listen on the device speaker and headphones when available. Note any missing route or device. A simulator can exercise playback and timing. It cannot prove what a phone speaker sounds like.

| What you hear | Where to look first |
|---|---|
| Thin sound, fizz or a metallic tail in the source | Try a clean take with fewer voice directions. Compare a different voice and a different model. |
| Source is clear but the file rings | Trace sample rates, compression, noise removal and time stretching. Start from the original PCM samples. |
| Voice sounds doubled only in the app | Check for two active players, a live fallback, a reverb effect, or a second queue on replay. |
| Missing start or end | Listen before and after trimming. Check player startup and when the next sound interrupts. |
| Right words at the wrong time | Compare the first audible sound to the event that opens a control, highlights a word or moves a picture. |
| Voice gets lost under effects | Lower the other sounds quickly as speech starts. Bring them back gently when the whole phrase ends. Check that pauses stay quiet. |

For fixed lines, keep the best takes in the app. For live replies, use the same set of sample texts across trials. Look at time to audible speech, gaps between chunks, barge-in, late callbacks and what happens after a lost connection. Keep credentials on a trusted server. Follow the app's data rules. Changing its network or privacy model is a separate product decision.

## Pick a voice

Check the provider's current [speech guide](https://developers.openai.com/api/docs/guides/text-to-speech), [Realtime guide](https://developers.openai.com/api/docs/guides/realtime-conversations), [model page](https://developers.openai.com/api/docs/models/gpt-realtime-2.1) and [transcription guide](https://developers.openai.com/api/docs/guides/speech-to-text). Verify access with a small trial on the approved account. Check output format, current names, disclosure rules and retirement dates. Use the app's authorized provider and check its current docs if different.

On 2026-12-13 Giraffe Stretch trials favored GPT-Realtime-2.1 with Marin over Cedar, Coral and a smaller model on the lines tried. This is a starting point. Try the target language, names, numbers, questions and short or similar words in the new app. Include the longest phrase and an everyday exchange. Compare the old voice too. Listen without labels when possible. Record the clarity, pace, tone and reason for choosing a voice. Pick a different voice if it wins.

The speaker should know who is listening and how to say the text. Ask for one clean read in a quiet, dry room. Use the right language and accent. Keep a pronunciation note separate from the text shown on screen. For example, a letter name and a first sound have different jobs. Avoid an added vowel in short sounds. If a model keeps missing a sound, try taking it from the start of a clear whole word or use an approved human take.

## Run the tools

These tools handle approved speech. Use Python 3.10 or later and FFmpeg with loudnorm, alimiter and ALAC. Use a virtual environment on the project drive. On this Mac the owner's AGENTS.md directs speech and transcription to the Personal org's free monthly credit. Use the key file below. Never use the Mac's OPENAI_API_KEY, buy credit or switch accounts. Stop on a quota error and report it. Never put keys in the app, the repo or a log.

Set PROJECT to the app's project home and RUN to a unique name. Run these in a shell with the virtual environment active. Use a fresh directory for each voice or retake. Each take has a raw WAV file and a record of its request, returned transcript, usage and hash. Repeating the same request reuses a matching take.

```sh
V=/Volumes/ssd/code/skills/skills/app-voice/scripts
KEY=/Volumes/ssd/projects/pipsqueak/private/openai-personal-key.txt
WORK="$PROJECT/builds/$RUN"
TAKE="$WORK/raw"
CUTS="$WORK/cuts"
mkdir -p "$CUTS"
python -m pip install -r "$V/requirements.txt"
printf '%s\n' '{"ask":"Which picture shows a bear?","bear":"Bear."}' > "$WORK/lines.json"
python "$V/record.py" "$WORK/lines.json" "$TAKE" --key-file "$KEY" --only ask
python "$V/record.py" "$WORK/lines.json" "$TAKE" --key-file "$KEY" --cue 'Listen.' --only bear
python "$V/master.py" "$TAKE/ask.wav" "$CUTS/ask.m4a"
python "$V/master.py" "$TAKE/bear.wav" "$CUTS/bear.m4a" --cut-cue
```

Pass `--model`, `--voice` and `--instructions-file` to compare takes. Omit `--only` for a whole script. Clip IDs are filenames without the extension. Review any mismatch with the returned transcript. A short lead-in can give a single word a clean start. Listen for the gap, the word and any stray speech. The cutter requires one clear gap. If a gap is missing or a syllable went missing, record another take.

For a timed cue, set `--max-seconds` to the longest usable take, including any lead-in and room to trim. A model can keep saying a single sound for minutes. The recorder closes the stream if the take runs over and saves no partial file. It also checks the length of any matching saved take. Without this option, the tool accepts speech of any length.

## Master the sound

The preset expects the model's 24 kHz mono PCM WAV. For sources at other rates or in stereo, keep their native quality and adapt the preset. Choose Apple Lossless M4A or PCM WAV by file extension. For a platform with other needs, export from the clean master once and test that exact export. Check app size.

The preset applies plain gain first. It limits peaks only if needed, then decodes the result to check timing, loudness and peak level. Giraffe Stretch uses −19 LUFS for mono speech with a tolerance of 0.4 LU and true peak at or below −1.2 dBTP. LUFS measures perceived loudness over time. True peak catches peaks between samples. These are working targets for one game. Set `--target` for the app's mix. Very short sounds still need a listening comparison.

Use `--keep-timing` for aligned words and sounds. The ordinary trim adds space for quiet starts and ends. Check exact cue times again after editing. For a sound such as p or k, space out crisp releases. Keep each release in time with the screen.

Aim for a single clean take of a held sound. A crossfade can soften a join and still leave a pulse. Listen to the sound on its own, then next to sounds a child could mix up, such as f and s. If the pulse is in the source, try another take. A hum has a pitch, so a repeat flag can be normal. The `copied-audio` flag points to the same 20 ms of audible samples within two seconds. Check for a loop or an intentional repeated cue.

## Check the delivered speech

```sh
python "$V/audit.py" "$CUTS" --target -19 --lines "$WORK/lines.json" --report "$WORK/audio.json"
python "$V/review.py" "$WORK/lines.json" "$CUTS" --key-file "$KEY" \
  --cache "$WORK/heard" --report "$WORK/words.json"
python "$V/recognize.py" --key-file "$KEY" "$CUTS/bear.m4a"
```

- Supply `--ext wav` for WAV folders. Audit checks every listed file. With a target it also checks loudness and peak in the mono 24 kHz mix. For stereo and other rates, check the original format as well. It fails on missing, unreadable or silent clips. It flags rough edges, near clipping, leading silence, gaps, long decays, repeats and unusual tone for listening. These clues cannot prove echo or certify a good voice.
- Review sends the audio alone to a separate recognizer. Give it a script of spoken words only. Check isolated sounds separately by ear. Use `--language` for the spoken language. Review groups short lines to give the recognizer context. Try `--group 1` for long lines or ambiguous results. It caches results by model, language, order and audio hashes. The report points to possible differences. Recheck names, letters, numbers and unexpected words. Languages without word breaks need a local comparison.
- Compare the old and new takes at equal level, then at the app's normal volume. Try fast repeated presses and a real interruption. Check single playback, clean recovery, no clipped words and no action before the last cue. Include a build check for the script, file hashes and cue timing.
- Keep raw takes, settings, cue marks and rejected choices in the project home. Commit approved files, IDs, the app's checks and a short handoff with the voice choice, commands and any issues. Keep the prior version available for rollback. Follow the repo's release process.
