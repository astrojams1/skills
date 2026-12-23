# Skills Repository

Reusable agent skills. Other repositories pull them in with `bin/manage.sh`.

## Working here

- **Run `bin/test` before you commit.** Every test must pass, including ones that failed before your change. It runs
  every `tests/**/test_*.py`, `tests/**/test-*.sh` and `tests/**/*.test.mjs` (Node 22), so a new test needs no entry here.
- **Marketing:** read [docs/marketing-system.md](docs/marketing-system.md) before any marketing change, and update its
  rows and Changes in the same PR. That includes changes made from another repository, by either engine (Claude or
  Codex), or by a scheduled run.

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
- **Public copy (James, 2026-12-23).** Never add a disclaimer, disclosure or caution line without James's explicit
  approval for that text or label in that place. This overrides all routine authority and the owner-only list below.
  If required, report the source and proposal privately and hold that publication until approved and compliant.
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

See [the Mac schedule](docs/mac-schedule.md) for all local starts. The table below gives the entry points this
repository maintains or checks. Check the live registry for enabled tasks. A prompt file can outlive its registration.
Marketing tasks claim their slot before entering the skill. Keep that gate when updating a pointer.

James chose Opus 5.6 for the scheduled Claude tasks and Bypass Permissions where available (2026-12-21).
New Mac marketing work still runs inside `app-marketing-mac`. Check the task's own scheduled run to confirm its
permission mode. A run started from another session borrows that session's mode.

| Task | When | Stored prompt points to |
|---|---|---|
| `app-marketing-mac` | Daily 05:30 Pacific, Bypass Permissions | `skills/app-marketing/references/mac-pass.md`, "Start the Mac task". After its core stage it carries the Astro Jams One book check, the Show HN post and the Vegas Microworks weekly pass (`skills/app-marketing/references/mac-pass.md`, "Other Mac jobs this task carries"), then hands Shorts creation to Codex Astra 6.3 and handles review and posting |
| `app-marketing-show-hn` | Paused; `app-marketing-mac` carries it | `skills/app-marketing/references/hacker-news.md`, "Start the Show HN task", which stops at once |
| `scheduled-skill-audit` | Thu 02:45 Pacific on Codex Astra 6.3 | `skills/scheduled-skill-audit/SKILL.md`, "A run" |
| `abandoned-prs-weekly` | Tue 02:45 Pacific | `skills/abandoned-prs/SKILL.md`, "Start the weekly task" |
| `uncommitted-work-weekly` | Sat 03:45 Pacific | `skills/uncommitted-work/SKILL.md`, "Start the weekly task" |
| `app-store-review-submissions-daily` | Daily 01:30 Pacific | `skills/app-release/references/daily-review-run.md`, "Start the daily task" |
| `vegas-microworks-marketing` | Paused; `app-marketing-mac` carries it on Wednesdays, or when the last weekly pass is over 7 days old | `skills/vegas-microworks-marketing/SKILL.md`, "The old weekly task is paused" |
| Cloud routine "Marketing research (weekly)" | Mondays 03:17 Pacific | `skills/marketing-research/SKILL.md`, "A run" (Claude only; it takes no outward action, so it has no Codex gate) |
| Cloud routine "Vegas Microworks outreach (daily)" | Weekdays 04:55, 12:55 and 16:55 Pacific | `astrojams1/vegas-microworks` `docs/outreach.md`, "Each daily run" |
| `mac-memory-maintenance` | No current local registration | Codex can invoke `$mac-memory-maintenance` through its symlink into `/Volumes/ssd/code/skills-mac-maintenance`; keep that checkout while the symlink points there |
| `money-coaching-lead-gen` | Unregistered prompt only. The cloud routine "Money coaching lead gen (daily)" replaced it | `astrojams1/money-coaching` `skills/lead-gen/SKILL.md`, "The Mac task's prompt" |
| `weekly-skill-improvement` | Sat 02:30 Pacific | `skills/scheduled-skill-audit/references/repairs.md`, "Saturday on Claude", including Predictions |
| `school-scout-weekly-data` | Wed 03:30 Pacific | The weekly task limits the work in `astrojams1/home` `.agents/skills/refresh-school-scout/SKILL.md`, "Prepare" |
