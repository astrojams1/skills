---
name: voice-check
description: Check that an email written for James reads like James typed it, by hiding it among his real emails and asking a fresh judge to spot the fake; rewrite until it can't. Use before queueing or sending any marketing email, pitch, follow-up or reply signed by James, and for the weekly detector audit on the Mac.
metadata:
  version: "1.4.3"
---

# Voice check

**Every email signed by James should read like he typed it.** James runs our drafts through AI detectors. A note that
reads as AI-written costs him the reader's trust before they get to what it says.

Done means: the draft passed a blind lineup (no judge picked it out at or above `FAIL_AT`), and the pass is
recorded where the sender looks for it. A failed lineup is a step, never a result: the check ends only with a pass.

## Where things are

| What | Where |
|---|---|
| James's real emails (private) | `docs/voice-samples.json` in the business repository; master copy on the Mac at `/Volumes/ssd/projects/marketing-voice/voice-samples.json` |
| Lineup builder and scorer | [scripts/lineup.mjs](scripts/lineup.mjs) |
| Judge prompt | [assets/judge-prompt.md](assets/judge-prompt.md) |
| How the cutoff was set, and how the judge compares with a detector | [references/calibration.md](references/calibration.md) |
| Weekly detector audit log (Mac) | `/Volumes/ssd/projects/marketing-voice/audit.md` |

## Authority

James, 2026-12-09: "i want you to reliably write authentic sounding email across all marketing efforts." This skill
gates James-signed marketing email on its own. It sends nothing.

Repository rules and approval holds outrank this skill.

## A run

Write the draft first, from what you actually share with the reader (see `/Volumes/ssd/AGENTS.md`, Marketing, "Write
like a neighbor"). Read a few of James's samples before you write: his notes are short, a little rough, and ask for
one plain thing.

1. **Build two lineups.** Save just the body. Run
   `node scripts/lineup.mjs make --samples <samples> --draft <file> --out <new directory>`.
   The script matches question form, greeting and length. It uses separate controls when there are enough.
   Keep the manifest, key and all five messages private. Never use generated mail as a real sample.
2. **Judge blind.** Give only the [judge prompt](assets/judge-prompt.md) and one `lineup-N.txt` to a fresh
   subagent on the scheduled runner or a fresh `codex exec` on Codex. Save the JSON in `judge-N.json`.
   A confident pick needs an exact quote and a reason about the writing. A topic difference proves nothing.
3. **Score and continue.** Run `node scripts/lineup.mjs score --out <dir>`. On exit 2, replace the missing or
   invalid answer with a fresh judge on the same lineup. On exit 1, rewrite immediately, even if only the first
   judge has answered. Change how the fact supports the ask. After repeated catches rethink the ask itself.
   Test each changed body with two new lineups. Never redraw an unchanged miss. No round limit applies.
4. **Record the pass.** Only exit 0 with two valid answers clears the body. Save the picks, confidences, date,
   cutoff and body digest where the sender looks. An edit needs a new check. Use the business's batch reviewer
   when available. For Clean Streets, `scripts/voice_check.py review` handles steps 1, 3 and 4.
   Resume unfinished work after a real interruption. A caught draft stays in the build until it passes.

## Weekly detector audit (Mac only)

Read this week's rows in the audit log first. Reuse them on a rerun. Sample up to five marketing emails sent
this week from different senders. Check the sent text against its saved lineup. Strip names, addresses, signatures
and links before you score each body on <https://solvely.ai/ai-detector> in the browser. Read “AI possibility”.
Record each score or gap. A blank result is no score.
[Close the job’s tabs](../../docs/web-access.md#clean-up-after-a-scheduled-run) even on errors. Log the counts under `voice-check-audit`.

Check disagreements against known examples. Hold out real messages as the hidden item in all-real lineups.
Also test known generated drafts in the same format. Count confident picks per real sample, since one
that judges keep picking lets a weak draft pass. Report false alarms, misses and the number tested separately.
Compare the old and proposed rules on the same controls before changing a cutoff. Keep the scorer and sender
cutoffs in sync. A single external score cannot establish whether the wording was wrong.

For short email, also run `detector/check.py --kind email` with the Python environment below. Keep its evidence
separate from the voice decision. It measures similarity to training-domain mail and can flag James's own writing.

Then score the rest of the week's published copy (X posts, Shorts, App Store listings) with our own detector:
`cd /Volumes/ssd/code/ai-detector && git pull --ff-only && nice /Volumes/ssd/builds/venvs/ai-detect/bin/python scripts/weekly.py`.
It prints the counts and the path of the full table. Report the counts beside last week's. They block nothing, and
"human" on short copy means the model may have missed it (that repository's `results/REPORT.md`).

## Rules

- **Don't fake a pass.** A missing judge answer needs a new judge. A pass recorded without lineups misleads every later
  check.
- **Keep samples private.** This repository is public. Samples live only in private business repositories and on
  the Mac.
- **Don't add style rules to pass.** Rewrite the draft; don't write phrase lists into skills (`/Volumes/ssd/AGENTS.md`,
  "Fix by deleting").

## Report

One line in the run's own report: rounds each draft took to pass, and the phrases judges flagged.

## Ledger

Versions and lessons go in [ledger/LEDGER.md](ledger/LEDGER.md).
