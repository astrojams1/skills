---
name: skill-orchestrator
description: >-
  Connect any AI agent project to the astrojams1/skills repository via git
  submodule. Use when the user asks to add skills to a project, wire up the
  skills submodule, check skills integrity, sync skills to latest, or
  troubleshoot a skills integration. Enables automatic skill syncing with main,
  ensures fresh clones get the submodule, and trains the target agent to read
  and apply skills from the mounted submodule path.
metadata:
  version: "1.4.0"
---

# Skill orchestrator

**Wire a project to the `astrojams1/skills` repository through a git submodule.** Skills then stay versioned with the
project, sync with one command, and come with every fresh clone.

Done means: every box in the [checklist](#checklist) is ticked.

**You run every command, not the user.** The user just asks ("add skills to this project", "are skills current?") and
you carry out the steps.

## Where things are

| What | Where |
|---|---|
| The CLI (`--help` lists its commands) | `./skills/bin/manage.sh` |
| Fast pass/fail check, no auto-fix | `./skills/skills/skill-orchestrator/scripts/quick-check.sh` |
| Section to copy into the project's `AGENTS.md` | [references/agent-instructions.md](references/agent-instructions.md) |

## A run

### Step 1: Install

From the **root of the target project**, run `./skills/bin/manage.sh install .` and follow the next steps it prints.

If `manage.sh` isn't there yet (first install), add the submodule first, then run `install`:

```bash
git submodule add https://github.com/astrojams1/skills.git skills
git submodule update --init --recursive
git config -f .gitmodules submodule.skills.branch main
git add .gitmodules skills
git commit -m "chore: add astrojams1/skills submodule"
```

### Step 2: Verify

Run `./skills/bin/manage.sh check`. It fixes what it can and prints a command for the rest. (`quick-check.sh` is a
read-only pass/fail for when you must not change files; `check` covers everything it checks.) Report what it found, then stage and
commit its fixes, or leftover changes confuse later checks.

### Step 3: Sync

When the user asks to update skills, run `./skills/bin/manage.sh sync` and commit. Don't use `git submodule update`
without `--remote`: it stays on the recorded commit.

### Step 4: Make fresh clones get the submodule

Add a `## Setup` section to the project's `README.md` that says to clone with `git clone --recurse-submodules
<repo-url>`, or to run `git submodule update --init --recursive` after a plain clone.

### Step 5: Update the project's agent instructions

Copy the section in [references/agent-instructions.md](references/agent-instructions.md) into the project's
`AGENTS.md`. `AGENTS.md` is the only agent instructions file. Never create `CLAUDE.md`: `check` fails while one exists
and prints the fix.

**Commit `.claude/skills/` and `.agents/skills/`.** `install` stages them but doesn't commit. Without them, other
developers and CI won't find the skills. Check `git status` after install.

### Step 6: Contribute skill improvements back

When a skill has a gap or error, fix it upstream, not in the consumer repo. Local edits fail `check`, and the next
sync overwrites them. Follow "Contributing Skill Improvements" in
[references/agent-instructions.md](references/agent-instructions.md), in the house style of the `skill-writing` skill.

## Checklist

- [ ] `./skills/bin/manage.sh check` shows no FAIL or WARN (re-run it after it auto-fixes)
- [ ] The submodule, `.claude/skills/` and `.agents/skills/` are **committed** (verify with `git status`)
- [ ] README has the clone instructions
- [ ] `AGENTS.md` has the Skills section from the template
- [ ] (Ongoing) The agent runs `check` at session start and `sync` when asked
- [ ] (Ongoing) Skill fixes go upstream
