# Agent instructions template

Copy everything below the line into `AGENTS.md` in the target project.

---

## Skills

This project uses the `skills/` submodule from [astrojams1/skills](https://github.com/astrojams1/skills).

For targeted search on a known site, an incomplete or blocked page, or a submission without a clear receipt, read `docs/web-access.md` in the skills checkout. [Online copy](https://github.com/astrojams1/skills/blob/main/docs/web-access.md)

### Session Start

**Claude Code:** the `SessionStart` hook in `.claude/settings.json` syncs the submodule and refreshes the skill copies.

**Codex:** Run `git submodule update --init --recursive && ./skills/bin/manage.sh check` at the start of each session.

`check` fixes most issues itself. For the rest, run the command it prints. If spec validation fails, tell the user and
re-sync. Then commit its fixes:

```bash
git add skills .claude .agents
git commit -m "chore: auto-fix skills integration issues"
```

### Rules

1. **AGENTS.md is the only agent instructions file.** Never create `CLAUDE.md` (in any case). `check` fails while one
   exists.
2. **Zero failing tests.** All tests must pass before you commit. No exceptions: fix even failures that were already
   there. Never ignore them.
3. **Commit `.claude/skills/` and `.agents/skills/`.** Without them, other clones and CI won't find the skills.

### Using Skills

Read the skill's `SKILL.md` (in `.claude/skills/<name>/`, `.agents/skills/<name>/` or `skills/skills/<name>/`) and the
references it links. `./skills/bin/manage.sh status` lists the available skills.

When you run a skill, end your output with a version line. Take `metadata.version` from the local `SKILL.md`, and the
upstream version from:

```bash
git -C skills show origin/main:skills/<skill-name>/SKILL.md 2>/dev/null | sed -n '/^---$/,/^---$/p' | grep 'version:'
```

```
Skill: <skill-name> | Local: <local-version> | Latest: <upstream-version>
```

Add `(up to date)`, `(update available, run ./skills/bin/manage.sh sync)` or `(upstream check skipped, offline)`.

### Keeping Skills Up to Date

When the user asks to update skills, or `check` says the submodule is behind:

```bash
./skills/bin/manage.sh sync
git commit -m "chore: sync skills submodule to latest main"
```

### Contributing Skill Improvements

If a skill has a gap, an error or a better approach, improve it upstream. Don't work around it locally. Write the
change in the house style of the `skill-writing` skill.

1. `cd skills`, then `git checkout -b improve/<skill-name>-<brief-description>`.
2. Edit `skills/<skill-name>/SKILL.md` or its reference files.
3. `git add <files> && git commit -m "improve(<skill-name>): <what and why>"`
4. Try `git push -u origin improve/<skill-name>-<brief-description>`.
   - **If it succeeds:** give the user the PR link
     `https://github.com/astrojams1/skills/compare/main...improve/<skill-name>-<brief-description>`.
   - **If it fails** (403 or permission denied, which is usual): tell the user the branch name and what it contains.
     Ask them to push from a local checkout of `astrojams1/skills` and open the PR.
5. `cd ..` back to this project. After the PR merges, run `./skills/bin/manage.sh sync` and commit.
