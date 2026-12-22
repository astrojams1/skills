---
name: app-voice
description: Add or improve spoken audio in an app and test what people hear. Use when a user asks for narration, a new voice model, clearer speech, better volume, or a check for echo, thin sound or wrong words.
metadata:
  version: "1.1.0"
---

# App voice

**Make each word easy to hear on the device where people use the app.** A small click or a lost first sound can change the answer to a game.

Done means the right words play at a steady level in the app. There is a short before and after sample, a record of the takes and a way to run the checks again.

## Where things are

| What | Where |
|---|---|
| Scope, keys and release rules | The owner's AGENTS.md and the app's repo |
| Models, setup and commands | [Voice guide](references/voice.md) |
| Source takes and edit notes | The app's project home, outside its checkout |
| Scripts and tests | [Recording](scripts/record.py), [mastering](scripts/master.py), [file scan](scripts/audit.py), [script check](scripts/review.py) and the app's own checks |

## A run

Start with the part a person finds hard to hear. Play it in the app and on its own. Trace each step from text to speaker. Check the words, source take, file type, edits, player and other sounds. If a clear line breaks only in the app, fix playback first.

Keep a short sample of the old sound. Use the [voice guide](references/voice.md) to check current models and try the same hard lines with each voice. Pick by ear at the same loudness. Weigh clear words, tone and pace. For live speech, also time the wait for the first word. Save the choice and why it won.

1. **Stage** new takes away from the app so a bad take can't replace a good one. Save the script, voice, model and source sound. Reuse the takes that still fit.
2. **Check** the files the app will play. Measure levels and gaps. Have a separate model write down what it hears without seeing the script. Listen to flagged lines, short sounds and a mix of common and hard lines. Fix what you hear and check the new cuts.
3. **Play** the built app. Try a quiet line next to a loud one, quick taps, replay, a pause and a change of audio route. Check when words, pictures and controls appear. Match the files in the build to the cuts you chose.

## Rules

- **Keep user data out of tests.** Use sample text and approved app speech. Keep the key out of code, logs, recordings and app builds.
- **Keep the source clean.** Save the first full quality take. Each new edit starts there. Repeated lossy exports can make a voice sound thin.
- **Listen before you approve.** A good score can miss a wrong letter or an echo. A held hum can look like a bad take.
- **Keep the scope clear.** Follow the app's rules for consent, voice notices and release. A voice task in one app gives no access to change others.

## Report

Tell the owner what changed and share a short sample. Name the voice and the reason you chose it. Give the counts for file checks and listening checks. Say what you tested in the app, what remains untested and what got in the way. Link the work and the next run's notes.

## Gotchas

- **Listen to held sounds alone (2026-12-13).** A clear question can hide a buzz in the sound that follows. Check the raw take and the final cut. Avoid looping a short breath.

- **Check the first sound (2026-12-13).** A model can say a letter name in place of its sound. Listen to both the whole word and the sound alone.
- **Check the end (2026-12-13).** A soft final f can look like room noise. Cutting it off can change a word.

## Ledger

Append versions and lessons to [ledger/LEDGER.md](ledger/LEDGER.md).
