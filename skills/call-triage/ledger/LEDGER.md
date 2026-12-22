# call-triage: ledger

The skill's own record: versions and lessons. Append rows; never rewrite them. Per-call facts live in the SSD call
folders and the owner's activity ledger, never here.

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-11-06 | Initial skill: on-device transcription, item register, privacy guard, routing, the page and the email draft | The owner will hold calls about many apps and services, and wants each one followed through without audio or transcripts in GitHub |
| 1.1.0 | 2026-11-10 | Rewritten in the house style from `skill-writing`; no behavior change. Authority moved from `references/routing.md` into `SKILL.md` | The owner asked that every skill read as one author wrote it, plainly |
| 1.2.0 | 2026-12-06 | Agent text audit: cut restated text (what `call_triage.py` already enforces or prints) and merged duplicate gotchas; no behavior change | Prose the tool already enforces, or that repeated another line, cost reading time on every run |
| 1.3.0 | 2026-12-09 | Follow-ups: the run schedules a later check itself and names it in the report, instead of offering one for the owner to decide | James, 2026-12-09, in chat: "no human approval", on the gates the harness anti-pattern audit flagged |
| 1.4.0 | 2026-12-09 | The page no longer follows a set order (thanks, how to try, what we heard, what we are doing, what we ask), and the email is no longer "short and plain ... the one thing to do next"; it is in the owner's voice and carries the link | James, 2026-12-09, after a cold note read as a feature list and a value pitch: "find and fix the copy rules that are breaking your ability to sound genuine and approachable ... better to delete than to add." The shared standard is the neighbor test in /Volumes/ssd/AGENTS.md, Marketing |
| 1.5.0 | 2026-12-09 | Share: the email draft passes the voice-check skill before the run says it is ready | James, 2026-12-09: "i want you to reliably write authentic sounding email across all marketing efforts"; every email signed by James passes it (/Volumes/ssd/AGENTS.md, Marketing) |

## Lessons

- 2026-11-06: Voice Memos blocks the shell, including the temporary copy it puts on the clipboard. Share > Copy, then a Finder paste, is the working route, and both steps need full-screen control.
- 2026-11-06: Apple's `SpeechAnalyzer` transcribed a 23-minute call in about 20 seconds on the Mac, with no install or model download.
- 2026-11-06: The first call found a promised tester link that had never been created, and an "it should work on iPad" for an iPhone-only build. Checking what was said against the real systems was the most valuable step of the run.
- 2026-11-06: A guard held in a shell variable did not run under zsh (no word splitting), and the commit went ahead anyway. Write the `guard` command out in full, and read its `guard: ok` line before pushing.
