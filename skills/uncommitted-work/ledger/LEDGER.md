# uncommitted-work: ledger

The skill's own record: versions and lessons. Append rows; never rewrite them. Per-run facts live in
`/Volumes/ssd/projects/uncommitted-work/reports/` and the owner's activity ledger, never here.

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-11-07 | Initial skill: repo-wide scan, backups, guarded close, triage rules | The owner asked for a weekly cleanup of uncommitted work to pair with `abandoned-prs` |
| 1.0.1 | 2026-11-07 | `close` removes untracked files before resetting and sees junk inside untracked folders; Füd's repository is in scope | The first real run deleted a tracked file on one checkout (restored), and refused one scratch folder |
| 1.1.0 | 2026-11-10 | The weekly task's stored prompt is a pointer, written here; a stale prompt is reported | Prompt copies on the Mac drifted from the skills before (app-marketing kept a three-item budget after the skill dropped it) |
| 1.2.0 | 2026-11-10 | A run fixes what it finds; the report lists anything left open with its blocker. "Never end by asking" and reading `/Users/astro/AGENTS.md` moved here from the old prompt | James: a run that notes an issue and leaves it is being lazy |
| 1.3.0 | 2026-11-10 | Rewritten in the house style from `skill-writing`; no behavior change. The run rules block replaces the skill's own copies of those rules, and the report names what is left open. Same structure as its pair skill | The owner asked that every skill read as one author wrote it, plainly |
| 1.3.1 | 2026-11-10 | Move Node and export setup into the weekly entry point. | Keep the task prompt to a pointer. |
| 1.3.2 | 2026-11-12 | The stored prompt reads the main checkout `/Volumes/ssd/code/skills`, not the side checkout. | The task file was updated to match word for word. |
| 1.3.3 | 2026-11-29 | Compare the fetched skill with the local copy and use the export for all scripts and references. | A weekly run can reuse the instructions it already read when the copies match. |
| 1.4.0 | 2026-12-06 | Agent text audit: the stash gotcha points to triage.md; drop lines that restate what `scan.py close` enforces. | Keep only what checks cannot catch. |
| 1.4.1 | 2026-12-12 | Read worktrees and stashes once per repo. Keep a status check per checkout and name failed reads. | Large repos shared hundreds of identical lists. A failed status could look clean. |
| 1.4.2 | 2026-12-12 | Date deletions by the surviving parent, skip empty export markers, compare bytes only for saved decisions and verify backups before closing. Save staged edits and check for index locks before removing files. | Fresh deletions looked ancient. A scan read gigabytes of builds. A changing checkout could get a false backup match. |
| 1.4.3 | 2026-12-12 | Recover setup and use a fresh export. | One setup fault could skip the full scan. |
| 1.4.4 | 2026-12-15 | One checkout reached by two paths (macOS /var and /private/var) is listed once. | Three of its tests failed on every Mac run. |
| 1.4.5 | 2026-12-21 | Ignore a retired worktree marker in a dated backup only when its Git record is gone. | Seventeen backups made the live scan fail. |
| 1.4.6 | 2026-12-27 | Recheck saved holds against the current branch. | A draft can stay unchanged after its fix ships or its test changes. |

## Lessons

- 2026-11-07: Of 59 dirty checkouts in the first audit, 33 held only `node_modules` or `.DS_Store`. Separate those first, or the real work is lost in the noise.
- 2026-11-07: Scanning the code folder alone missed most of the work. Worktrees live in app and Codex folders outside it, so the scan follows `git worktree list`.
- 2026-11-07: A dirty patch can be the HEAD commit in reverse, when HEAD moved past a tree left behind. Never apply a backup to main as it stands: compare the checkout's files with main, by content.
- 2026-11-07: Passing tests in a fresh worktree need its submodules initialized. Eight false failures came from `vendor/skills` being empty.
- 2026-11-07: A worktree's branch can hold local-only commits. `close` leaves them, and the report should name them.
- 2026-12-19: A checkout whose only changes are deletions, with HEAD pushed, has nothing to lose: `close` restores it. Ten appeared this way in one week, likely from interrupted worktree removals; the job was not found.
- 2026-12-19: To settle copied skills, hash each changed file and look for that blob in the skills repository's pushed history (`git rev-list --objects --remotes=origin`). Every copy in four long-blocked checkouts matched, so they were safe to close.
