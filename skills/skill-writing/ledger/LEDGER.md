# skill-writing: ledger

The skill's own record: versions and lessons. Append rows; never rewrite them.

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-11-10 | Initial skill: the shape, the run rules block, plain-words rules, the rework steps and `scripts/readability.py` | The owner asked for one skill that writes skills in his style, built from the rules that many skills repeat |
| 1.1.0 | 2026-11-12 | Rule "Name whose rule it is": a restriction goes into a skill, playbook or brief only with its source (the owner's words with a date, a law, a platform's rule) or the measurable thing it protects. | The owner (James, 2026-11-12): "you need to stop injecting these safety guardrails ... Have a check to use your brain before you inject this bullshit." A reviewer had invented a rule against showing real Newsworthy headlines that name public figures, and briefs repeated it. |
| 1.2.0 | 2026-11-29 | Added a guide for repeated tool calls and scheduled prompts. The template asks what evidence changes the next step and proves the result. | The owner asked to apply research on repeated observations to Codex and Claude Code. |
| 1.3.0 | 2026-11-29 | Check earlier verdicts before choosing an experiment or fix. Explain what a changed condition or independent repeat would test. | Future runs can use failed attempts as evidence and keep working on a viable alternative. |
| 1.4.0 | 2026-11-29 | Teach web research steps to use known URLs and advertised search, verify claims at their source, and compare model-visible output. | The owner asked to apply the Search for Agents lessons to skills and tasks. |
| 1.5.0 | 2026-11-30 | After the run rules block: a signature is never an owner-only step; every repository's `AGENTS.md` carries the shared "Signatures and facts" block. | A Clean Streets run told the owner "the one thing waiting on you is the signed W-9" instead of sending an Autograph link (cleanstreets#855). |
| 1.6.0 | 2026-12-06 | Agent text audit: tests now enforce the grade, em dashes, the 500-line limit and discovery copies, so their prose became pointers to `bin/test`. Gotchas grow one per trip; SKILL.md never repeats a reference. | Keep only what checks cannot catch. |
| 1.7.0 | 2026-12-09 | Harness anti-pattern audit: the goal line, "The shape" and the template teach the goal, reasons and "Done means" as the one completion check; numbered steps only where order or completeness matters; rules say when they apply; reports carry task and environment problems; Gotchas only for traps later runs would meet. New "What to leave out" (generic checks, thinking scaffolds, volume, forced helpers, made-up limits, early stops). "A rework" cuts those and no longer aims for a shorter skill. `repeated-work.md` drops the read-back after a confirmed write | Anthropic's "Unhobbling agent harnesses" (2026-12-08): structure written for older models over-constrains Opus 5.5, and every skill copies this one |
| 1.8.0 | 2026-12-11 | After the run rules heading: a task or automation that runs on the Mac takes its start time from `docs/mac-schedule.md` (overnight, one at a time) and runs its audit first. | James: "my computer is barely functioning right now because too many agents are running simultaneously." Daily jobs clustered at 09:00 (two Codex runs plus an Xcode build); swap rose from 4 GB to 17 GB. |
| 1.8.1 | 2026-12-12 | Check the source of stops and the model pin in each schedule. | Defaults drift and old stops get copied. |
| 1.8.2 | 2026-12-21 | Teach browser reuse, count loads and retest repeat work even on success. | Per-step helpers hid needless page loads. |
| 1.8.3 | 2026-12-24 | Include the Code red pointer in hosted jobs. | Follow-ups need the shared skill in the cloud. |
| 1.8.4 | 2026-12-29 | Teach the phone preview test. | A customer question reached the phone without the answer. |
| 1.8.5 | 2026-12-29 | Teach helpers to return proof and close their tabs. | Sharing a result avoids orphan tabs. |

## Lessons
