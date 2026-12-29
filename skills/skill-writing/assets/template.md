---
name: my-skill
description: What it does, in one sentence. Use when someone asks to …, or for the scheduled … run.
metadata:
  version: "1.0.0"
---

# My skill

**The goal, in one line.** Why it matters, in one line.

Done means: what a reader can see when the work is finished. The run checks its work against this once, at the end.

## Where things are

| What | Where |
|---|---|
| Code | `/path/to/repo` |
| Records | `/path/to/records` |

## Authority

The owner approved this on YYYY-MM-DD: what it may do without asking. It does not cover …

Repository rules and approval holds outrank this skill.

## A run

What the run is for and what it weighs, with the reasons. Which read shows what needs work? For web research, where
is the canonical source and what must the read prove? What makes one choice better than another? If a result
repeats or is missing, what then? Link detail from `references/` here.

Number only the steps whose order or completeness matters, and say why:

1. **Claim** the item before acting, so two runs don't both send it.
2. **Send** only through the gated sender, which keeps the mailbox limit.
3. **Report** (see [Report](#report)).

Which result proves success that the tool result doesn't already show, such as a deploy that lands later? What
real limits apply (time, quota, a cap in `cap-allowlist.txt`), and where does the run see how much is left?

## Rules

- **Don't …** when it applies, and why, in one line with its source.

(Scheduled skills: paste the run rules block from `skill-writing` here.)

## Report

Write it for someone who wasn't watching. If a phone alert is due, lead with the verified outcome.
Put the answer and reply status in one short sentence. If unsent, say why and who acts next.

- **Needs you:** each decision or action, with what it waits for.
- **Changed:** what you did, with links.
- **Left open:** each item with what unblocks it, or "nothing left open".
- **Problems:** anything about the task or its environment that got in the way (a missing tool, a wrong path, a
  stale instruction), so the next version can fix it.

Own any mistake you made and fixed.

## Gotchas

- **Short name (YYYY-MM-DD).** A trap later runs would also meet, and what to do about it.

## Ledger

Versions and lessons go in [ledger/LEDGER.md](ledger/LEDGER.md). Append rows; never rewrite them.
