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
| A marketing tactic for one business | That business's ideas and experiments register, as a trial | The shared skills |
| A marketing practice that is new and unproven | A row in `skills/marketing-research/ledger/practices.md` | A business register, until graded |
| A product, site or app | That repository, through a PR | A skill |
| Data, research or notes with no repository | `/Volumes/ssd/projects/<project>/` | The internal drive |

## Work in a worktree

Every repository here may have a scheduled run working in its main checkout (app-sites' was on a marketing run's
branch on 2026-11-30). Make your change in a new worktree off `origin/main`, never in that checkout:
`git -C /Volumes/ssd/code/<repo> worktree add /Volumes/ssd/projects/<repo>/worktrees/<topic> -b <topic> origin/main`.
Never make a `code/<repo>-<topic>` checkout. After the merge, remove it with
`git -C /Volumes/ssd/code/<repo> worktree remove /Volumes/ssd/projects/<repo>/worktrees/<topic>`.

## Skills

- **Skills repository** (`/Volumes/ssd/code/skills`, public, `astrojams1/skills`). The Mac's scheduled tasks read
  the main checkout, so never switch its branch. Follow `skill-writing`, run `./bin/manage.sh link`, and run the
  tests the repository's `AGENTS.md` lists. After the merge, fast-forward the main checkout:
  `git -C /Volumes/ssd/code/skills pull --ff-only`.
- **Skills in other repositories.** Cleanstreets and Predictions keep theirs in `.claude/skills/`. Nametag, Plenty,
  Rhythm and Newsworthy keep theirs in `.agents/skills/`. Money coaching, Axis Studio, Shrinking Theory and Newsworthy
  also use `skills/`, and Space Worms uses `local-skills/`. A business playbook can be a doc instead: Vegas
  Microworks `docs/outreach.md` and `docs/marketing.md`, Pipsqueak `docs/go-to-market.md`. The marketing map's
  businesses table names each one. Follow that repository's `AGENTS.md`, and run its skill-improver's size rule if
  it has one.
- **Skills installed on the Mac** link to a source folder (`~/.claude/skills/<name>`, `~/.codex/skills/<name>`).
  Edit the source, never the link.

## Agent instructions

- `/Volumes/ssd/AGENTS.md` is shared by every project and is not in git. Edit it in place, keep it short, and put
  detail in the reference doc it links.
- Each repository's `AGENTS.md` ships through that repository's PR. Never create a `CLAUDE.md`.

## Scheduled runs

- **Claude cloud routines.** List with `RemoteTrigger` `list`. Its answer is large and saved to a file; print one
  line per routine with `scripts/routines.py <that file>`. It shows only the first 20 routines, and a cursor does not
  page it (2026-11-30). For the rest, use the "What runs, and when" table in the marketing map and the scheduled-task
  table in the skills repository's `AGENTS.md`. The marketing routines' ids are on the Mac in
  `/Volumes/ssd/projects/skills/marketing-orchestration/live-routines.json` (a saved copy; confirm with `get`). Read
  one with `get`; change its schedule, prompt or
  enabled state with `update` and a `trigger_id` and `body`. A routine's prompt only points at its skill (skills
  repository `AGENTS.md`, "Skills Run by Routines"), so change the skill instead when you can. Check a run with
  `list_runs` and `get_run_log`. Gated marketing routines pin the gate helpers to one commit; follow the re-pin
  procedure in `/Volumes/ssd/projects/skills/marketing-orchestration/README.md` before touching those prompts.
- **Claude Desktop tasks on the Mac** live in `~/.claude/scheduled-tasks/<name>/SKILL.md`. Each is a pointer to a
  skill's start section, listed in the skills repository's `AGENTS.md` table. Change the skill it points to.
  Use the `mcp__scheduled-tasks__*` tools to change a schedule or pause a task.
- **Codex automations on the Mac** live in `~/.codex/automations/<id>/automation.toml`, with run notes in
  `memory.md`. Change the skill or file the prompt points to. Marketing automations belong to the shared
  marketing schedule; read `/Volumes/ssd/projects/skills/marketing-orchestration/README.md` first.

## Marketing

Read `docs/marketing-system.md` in the skills repository first. Any change to what runs, when, on which engine, from
which file, or with which register, sender or rule updates the map and adds a Changes line in the same PR. Mailbox
rules for the personal Gmail are in `/Volumes/ssd/AGENTS.md`, "Which account sends email". Every idea follows each
business's own rules and "Never" list.

## Projects

Work with no repository goes in `/Volumes/ssd/projects/<project>/`. Follow
`/Volumes/ssd/projects/codex/docs/project-organization.md` before creating a new project home. A new repository
gets a private GitHub `origin` right after its first commit (`/Volumes/ssd/AGENTS.md`, "Organization preferences").
