# Where ideas land

Each place an idea can change, how to list it, and how to change it. Run `scripts/inventory.sh` for the current list
on the Mac. A cloud session sees only the repositories it cloned, so it lists the rest as open in its report.

## Pick the right place

| The idea changes… | Change it in | Not in |
|---|---|---|
| How agents do one kind of work (test, write, measure, pick a channel) | That work's skill | A routine prompt |
| A rule every agent should follow on every project | `/Volumes/ssd/AGENTS.md`, one short rule with a link to a reference doc | Each skill separately |
| A rule for one repository | That repository's `AGENTS.md` | `/Volumes/ssd/AGENTS.md` |
| When or how often something runs | The routine or automation's schedule | The skill's text |
| A promising marketing tactic | Each business where it fits, through the trial that business runs | A list of ideas alone |
| A marketing question we can't test yet | The "Results back" column in `skills/marketing-research/ledger/practices.md`, with `Open question:` and the fact needed | A claim that a trial is running |
| A product, site or app | That repository, through a PR | A skill |
| Data, research or notes with no repository | `/Volumes/ssd/projects/<project>/` | The internal drive |

## Work in a worktree

A scheduled run may be working in any repository's main checkout. Start a new worktree from the remote
default branch, usually `origin/main`. Remove it after the merge (`/Volumes/ssd/AGENTS.md`, "Storage").

## Skills

- **Skills repository** (`/Volumes/ssd/code/skills`, public, `astrojams1/skills`). The Mac's scheduled tasks read
  the main checkout, so never switch its branch. Follow `skill-writing`, run `./bin/manage.sh link`, and run the
  tests the repository's `AGENTS.md` lists. After the merge, fast-forward the main checkout:
  `git -C /Volumes/ssd/code/skills pull --ff-only`.
- **Skills in other repositories.** `scripts/inventory.sh` lists them. A business playbook can be a doc instead;
  the marketing map's businesses table names each one. Follow that repository's `AGENTS.md`, and run its
  skill-improver's size rule if it has one.
- **Skills installed on the Mac** link to a source folder (`~/.claude/skills/<name>`, `~/.codex/skills/<name>`).
  Edit the source, never the link.

## Agent instructions

- `/Volumes/ssd/AGENTS.md` is shared by every project and is not in git. Edit it in place, keep it short, and put
  detail in the reference doc it links.
- Each repository's `AGENTS.md` ships through that repository's PR. Never create a `CLAUDE.md`.

## Scheduled runs

- **Claude cloud routines.** List with `RemoteTrigger` `list`. Its answer is large and saved to a file; print it
  with `scripts/routines.py <that file>`. The marketing routines' ids are on the Mac in
  `/Volumes/ssd/projects/skills/marketing-orchestration/live-routines.json` (a saved copy; confirm with `get`). Read
  one with `get`; change its schedule, prompt or enabled state with `update` and a `trigger_id` and `body`. A
  routine's prompt only points at its skill (skills repository `AGENTS.md`, "Skills Run by Routines"), so change the
  skill instead when you can. Check a run with `list_runs` and `get_run_log`. Gated marketing routines pin the gate
  helpers to one commit; follow the re-pin procedure in
  `/Volumes/ssd/projects/skills/marketing-orchestration/README.md` before touching those prompts.
- **Claude Desktop tasks on the Mac** live in `~/.claude/scheduled-tasks/<name>/SKILL.md`. Each is a pointer to a
  skill's start section, listed in the skills repository's `AGENTS.md` table. Change the skill it points to.
  Use the `mcp__scheduled-tasks__*` tools to change a schedule or pause a task.
- **Codex automations on the Mac** live in `~/.codex/automations/<id>/automation.toml`, with run notes in
  `memory.md`. Change the skill or file the prompt points to. Marketing automations belong to the shared
  marketing schedule; read `/Volumes/ssd/projects/skills/marketing-orchestration/README.md` first.

## Marketing

Read `docs/marketing-system.md` in the skills repository first. Update the map and its Changes log in the same PR
for changes to jobs, times, engines, files, registers, senders or rules. For work in another repo, link the map PR
from that repo's PR. Follow the personal Gmail rules in `/Volumes/ssd/AGENTS.md`, "Email", and each business's
own rules and "Never" list.

For a question only research can answer, name the business and what would let it act. The Monday research run
reads `Open question:` in the register. Keep the question open until it has an answer. Run any feasible tests now.

## Run a test

Give each promising use a fair test (James, 2026-12-28). Use the project's own experiment record and decision
process. A list in the intake review can't run a test.

1. **Choose the comparison.** State what changes, for whom and why it should help. Use a baseline or control,
   an outcome that matters to the project, a bar for success and a verdict date. Check past tests for the same
   idea under other names. Recover missing counts when a prior test couldn't tell.
2. **Make it work.** Build the change and any missing measurement. Check the real counter and the path from
   exposure to outcome. Keep test traffic out of the results. Start independent tests now. If tests could
   mask each other's effects, use separate groups or put the later starts on the owning run's calendar.
3. **Prove the handoff.** Show that the change is live or that the run can start it on a set date or trigger.
   Verify the run sees the work and can read the result when due. If no run owns it, wire up the missing
   follow-up within the owner's rules. Show the saved task, due list or a dry run. If that fails, fix it
   or record what blocks it. A suggestion to revisit later leaves the work open.
4. **Set up the decision.** Put the next actions where the run will read them. On a win, roll out to the other
   places the evidence covers and check each one. Where conditions differ, set up the next test. On a loss,
   stop or undo the change. If the data can't settle it, name the missing evidence and the next check.

For marketing, tag the effort with `okr:` and the expected lift on the business's key metric. The first verdict
falls within seven days of launch (James, "Marketing" in `/Volumes/ssd/AGENTS.md`). For app marketing use the
profile's `experiments` in app-sites. [Invent and judge](../../app-marketing/references/invent.md) explains
how `next` picks up each `judge-<id>` on its date. Follow the business's existing test and release rules.

## Projects

Work with no repository goes in `/Volumes/ssd/projects/<project>/`. Follow `/Volumes/ssd/AGENTS.md`, "Storage", for
a new project home or repository.
