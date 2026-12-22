# abandoned-prs: ledger

The skill's own record: versions and lessons. Append rows; never rewrite them. Per-run facts live in
`/Volumes/ssd/projects/abandoned-prs/reports/` and the owner's activity ledger, never here.

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-11-07 | Initial skill: discovery buckets, saved decisions, triage rules, repository notes | The owner asked for the first manual cleanup (8 merged, 6 closed) to run every week |
| 1.1.0 | 2026-11-10 | Discovery finds every open PR: `windowDays` is null, so PRs quiet for more than 30 days are no longer dropped | The owner asked that scheduled runs do all known work; the 30-day window hid the most abandoned PRs. The weekly task's stored prompt is now a pointer, written in the skill |
| 1.2.0 | 2026-11-10 | A run fixes what it finds; thin evidence is work for the run; the report lists anything left open with its blocker. "Never end by asking" and reading `/Users/astro/AGENTS.md` moved here from the old prompt | James: a run that notes an issue and leaves it is being lazy |
| 1.3.0 | 2026-11-10 | Rewritten in the house style from `skill-writing`; no behavior change. The run rules block replaces the skill's own copies of those rules, and the report names what is left open. Same structure as its pair skill | The owner asked that every skill read as one author wrote it, plainly |
| 1.3.1 | 2026-11-10 | Move Node and export setup into the weekly entry point. | Keep the task prompt to a pointer. |
| 1.3.2 | 2026-11-12 | The stored prompt reads the main checkout `/Volumes/ssd/code/skills`, not the side checkout. | The task file was updated to match word for word. |
| 1.4.0 | 2026-11-29 | Show candidate links, report details and skip counts. Keep full rows in a private snapshot. Read the fetched skill again only when it changes. | A weekly run can act on the queue without loading every PR field or the same instructions twice. |
| 1.5.0 | 2026-12-06 | Agent text audit: drop the `windowDays` gotcha (`bin/check_caps.py` fails on a set window) and the duplicate Node line; the skills repo note now says `bin/test`. | Keep only what checks cannot catch. |
| 1.5.1 | 2026-12-12 | Show which quiet PRs target another open PR in the same repository. Recheck a saved wait when the parent moves or closes. | Comparing a child only to the default branch can hide conflicts with its real base. |
| 1.5.2 | 2026-12-12 | Check GitHub’s count, open state and unique URLs. Retry an inconsistent search before saving. | A merge during discovery displaced a different PR at a page boundary. |
| 1.5.3 | 2026-12-12 | Retry a failed setup step. | A transient fetch could cancel the weekly pass. |

## Lessons

- 2026-11-07: Most abandoned PRs were worth finishing. All but one of the 8 merged needed conflicts fixed against `main`, and several had unanswered bot findings.
- 2026-11-07: A resolution script crashed and pushed conflict markers to a PR. Use `set -e` and a marker check before every push.
- 2026-11-07: Local Node 20 produced false test failures, and a PR comment wrongly blamed `main`. Use the repository's runtime before drawing conclusions.
- 2026-11-07: Close notes overstated what had reached `main`, and needed corrections. Check each claim at the moment of writing it.
- 2026-11-07: A scripted conflict fix relabelled a historic row. Read the resolved diff, not only the test result.
