---
name: voice-check
description: Check that an email written for James reads like James typed it, by hiding it among his real emails and asking a fresh judge to spot the fake; rewrite until it can't. Use before queueing or sending any marketing email, pitch, follow-up or reply signed by James, and for the weekly detector audit on the Mac.
metadata:
  version: "1.3.1"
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

1. **Build the lineups.** Save the draft body (no signature block the sender adds) to a file, then
   `node scripts/lineup.mjs make --samples <samples> --draft <file> --out <dir>`. The key stays in `<dir>/key.json`.
2. **Judge each lineup blind.** Give each `lineup-N.txt` to a fresh judge that has seen nothing else: a new subagent
   (Claude) or a new `codex exec` process (Codex), with the prompt in [assets/judge-prompt.md](assets/judge-prompt.md).
   Never show a judge the key, the draft on its own, or this skill. Save each answer as `<dir>/judge-N.json`.
3. **Score, and rewrite until it passes.** `node scripts/lineup.mjs score --out <dir>` exits 0 on a pass. On a fail,
   rewrite using the phrases the judges named and go back to step 1 with new lineups and fresh judges. Keep going until
   it passes; there is no round limit (James, 2026-12-10: "they should iterate until they pass, not just try once").
   After three fails in a row, change the note itself, not its wording: much shorter, a different opening or a
   different ask. Never queue, drop or report a draft as failed while you can still rewrite it.
4. **Record the pass** where the sender reads it (each sender's own field, named in its repository), with the date
   and the judges' picks and confidences.

## Weekly detector audit (Mac only)

Read this week's rows in the audit log first. Reuse them on a rerun. Sample up to five marketing emails sent
this week from different senders. Check the sent text against its saved lineup. Strip names, addresses, signatures
and links before you score each body on <https://solvely.ai/ai-detector> in the browser. Read “AI possibility”.
Record one row per sample, including missing scores. A blank result is no score.

If any email above 50% passed its lineup, lower `FAIL_AT` in `scripts/lineup.mjs` by 5 once for that week.
Record the week and the change in the ledger and the report. On a retry, check the ledger before changing it.

Then score the rest of the week's published copy (X posts, Shorts, App Store listings) with our own detector:
`cd /Volumes/ssd/code/ai-detector && git pull --ff-only && nice /Volumes/ssd/builds/venvs/ai-detect/bin/python scripts/weekly.py`.
It prints the counts and the path of the full table. Report the counts beside last week's. They block nothing, and
"human" on short copy means the model may have missed it (that repository's `results/REPORT.md`).

## Rules

- **Don't fake a pass.** A missing judge answer is a fail. A pass recorded without lineups misleads every later
  check.
- **Keep samples private.** This repository is public. Samples live only in private business repositories and on
  the Mac.
- **Don't add style rules to pass.** Rewrite the draft; don't write phrase lists into skills (`/Volumes/ssd/AGENTS.md`,
  "Fix by deleting").

## Report

One line in the run's own report: rounds each draft took to pass, and the phrases judges flagged.

## Ledger

Versions and lessons go in [ledger/LEDGER.md](ledger/LEDGER.md).
