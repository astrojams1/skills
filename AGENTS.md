# Skills Repository

Reusable agent skills. Other repositories pull them in with `bin/manage.sh`.

## Working here

- **Edit the source in `skills/<name>/`,** then run `./bin/manage.sh link` and commit the refreshed `.claude/skills/`
  and `.agents/skills/` copies.
- **Run `bin/test` before you commit.** Every test must pass, including ones that failed before your change. It runs
  every `tests/**/test_*.py`, `tests/**/test-*.sh` and `tests/**/*.test.mjs` (Node 22), so a new test needs no entry here.
- **Write and rework skills with [skill-writing](skills/skill-writing/SKILL.md).** A skill holds every step its run
  needs. When it depends on another skill, it names that skill's sections instead of copying them.
- **Web research:** the [web access guide](docs/web-access.md) covers search on a known site, blocked or partial
  pages, and submissions with no clear receipt.
- **Marketing:** read [docs/marketing-system.md](docs/marketing-system.md) before any marketing change, and update its
  rows and Changes in the same PR. That includes changes made from another repository, by either engine (Claude or
  Codex), or by a scheduled run.
- **Lessons:** `tasks/lessons.md` holds past corrections (app releases, widgets, design migrations). Read the sections
  that match your task. Put a new lesson in the Gotchas of the skill it concerns.

## Signatures and facts (shared rules, James 2026-11-30)

- **Anything that needs James's signature goes through Autograph**, never a "blocked on James" or "for James" line, an emailed PDF or another e-sign service. Fill the whole document as an unsigned PDF, then create a request: read <https://autograph-astrojams.vercel.app/skill.md>; the Bearer key is `AUTOGRAPH_AGENT_KEY` or `op://API Tokens/Autograph agent key/credential`; on the Mac, `/Volumes/ssd/code/autograph/scripts/autograph.mjs` (workflow: `/Volumes/ssd/code/autograph/docs/agent-workflow.md`). Put `Sign: [title](link)` in the chat or run report; the link goes nowhere else, and ledgers carry only the request ID. Later runs check the request by ID, download the signed PDF and finish the job themselves.
- **Facts are on file, not dug up.** Read `docs/facts.md` before searching mail, Drive or old documents. Any fact a run has to search for (legal name, EIN, address, tax classification, account IDs, prices, form answers, who someone is) goes into `docs/facts.md` in the same run, with its source and date. Secrets go in 1Password, never there.

In this repository, `docs/facts.md` holds the facts shared across the businesses (owner, teams, websites, sending addresses). Each business repository keeps its own `docs/facts.md` and its own copy of this block, because a cloud run reads only its own repository. Every skill here that may meet a signature follows this block, and the run rules below never count a signature as an owner-only step.

## Skills Run by Routines

Every scheduled skill carries the run rules block from `skills/skill-writing/SKILL.md` word for word. These add to it:

- **A routine's prompt never restates its skill.** It says only what the skill can't know: which skill to run, where
  the repository is checked out, that the run is unattended, how to load tools there, and the final message format.
  Every step, rule and limit lives in the skill.
- **Fixed means shipped and verified,** for every issue a run sees, inside or outside its item. Logging it is not a
  fix. A skill's ledger should refuse an open item without its blocker, as `app-marketing`'s does.
- **Owner-only means four things (James, 2026-12-03):** typing his password, approving a two-factor prompt, paying,
  or signing through Autograph. Everything else is the run's: checking a page in his signed-in browser on the Mac,
  sending email he asked for from his Gmail on the Mac, and every judgement call a skill owns. An expired sign-in
  waits for a later run that finds it signed in; it is never handed to him as a task.
- **No pull request waits on James to merge (James, 2026-12-03).** A run merges its own PRs once checks pass. If it
  can't, it leaves the PR open with checks green and says so; the next run that can merge does it (the Mac pass, or
  `abandoned-prs`). It never reports a merge as James's step.
- **A throttle is a cap, wherever it lives** (a skill, a reference, a script default, a data file). Pacing never holds
  finished work back. A cap stays only with James's reason or a third party's rule in `cap-allowlist.txt`;
  `bin/check_caps.py` fails on any other.
- **Done means seen in a run.** A change to how a scheduled skill paces or caps its work is done when the next run's
  ledger shows it, not when the PR merges.

## Scheduled tasks

Mac tasks (Cowork or Codex) don't show in the routine list, so every scheduled task is listed here. Each stored prompt
only points at a section of its skill in the main checkout `/Volumes/ssd/code/skills`, and each start section exports
`origin/main`. A skill that finds a stale prompt follows itself and quotes the stale words in its report. Change a
prompt in its stored task file (`~/.claude/scheduled-tasks/<task>/SKILL.md`); if only James can edit it, give him
the exact pointer to paste. `tests/test_agents_md.py` checks that every pointer below resolves.

A Mac task with no permission mode stalls on its first prompt, and only James can set a task's mode in the Claude
app, so new Mac work rides inside `app-marketing-mac` (Auto mode). Only a cron run or the app's own Run now button
shows whether a task's mode works; a run started from another session borrows that session's mode.

| Task | When | Stored prompt points to |
|---|---|---|
| `app-marketing-mac` | Daily, about 05:35 Pacific, Auto permission mode | `skills/app-marketing/references/mac-pass.md`, "Start the Mac task". After its core stage it carries the Show HN post and the Vegas Microworks weekly pass (`skills/app-marketing/references/mac-pass.md`, "Other Mac jobs this task carries"), then makes Shorts last |
| `app-marketing-show-hn` | Paused; `app-marketing-mac` carries it | `skills/app-marketing/references/hacker-news.md`, "Start the Show HN task", which stops at once |
| `abandoned-prs-weekly` | Weekly | `skills/abandoned-prs/SKILL.md`, "Start the weekly task" |
| `uncommitted-work-weekly` | Weekly | `skills/uncommitted-work/SKILL.md`, "Start the weekly task" |
| `app-store-review-submissions-daily` | Daily 09:05 Pacific | `skills/app-release/references/daily-review-run.md`, "Start the daily task" |
| `vegas-microworks-marketing` | Paused; `app-marketing-mac` carries it on Wednesdays, or when the last weekly pass is over 7 days old | `skills/vegas-microworks-marketing/SKILL.md`, "The old weekly task is paused" |
| Cloud routine "Marketing research (weekly)" | Mondays 03:17 Pacific | `skills/marketing-research/SKILL.md`, "A run" (Claude only; it takes no outward action, so it has no Codex gate) |
| Cloud routine "Vegas Microworks outreach (daily)" | Weekdays 04:55, 12:55 and 16:55 Pacific | `astrojams1/vegas-microworks` `docs/outreach.md`, "Each daily run" |
| `mac-memory-maintenance` | Daily 03:00 Pacific | Codex invokes `$mac-memory-maintenance` through its symlink into `/Volumes/ssd/code/skills-mac-maintenance`; keep that checkout while the symlink points there |
| `money-coaching-lead-gen` | Paused; the cloud routine "Money coaching lead gen (daily)" replaced it | `astrojams1/money-coaching` `skills/lead-gen/SKILL.md`, "The Mac task's prompt" |
