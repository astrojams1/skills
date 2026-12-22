---
name: health-check-prompt
internal: true
description: >-
  A diagnostic prompt for the skills repo author to give to Claude or Codex
  agents in consumer repos. The agent runs commands and inspects files, then
  returns a structured health report covering every part of the skills
  integration. Use when you need to verify a consumer repo's integration or
  debug issues remotely.
metadata:
  version: "1.4.0"
---

# Health check prompt

**Hand the owner a prompt that makes an agent in a consumer repo report on its skills integration.** The report has a
fixed shape, so it is quick to diagnose.

Done means: the whole prompt is on screen in one block the owner can copy.

## A run

1. **Output the prompt at once.** When the owner mentions a health check or a consumer repo's skills integration,
   print the full prompt. Don't wait to be asked.
2. **Use one block.** Print everything between `---START---` and `---END---` inside one fenced code block made of
   **four backticks**. The owner then copies the whole prompt in one action, and the inner three-backtick fences still
   render.
3. **Read the report** with [Reading the report](#reading-the-report). For a full review and fixes, use
   `health-check-review`.

## Rules

- **Never say "copy from above".** The skill is only in your context. The owner can't see it.

## The prompt

---START---

Run a full diagnostic of the skills integration in this repo and return a structured health report. Run the commands
below and collect their EXACT output. Include it verbatim: do NOT paraphrase, summarize or reformat it. If a command
fails, include the error message.

**Constraints:**
1. **Report only.** Don't commit, push, create PRs or change any files yourself: the reviewer needs the repo as you
   found it.
2. `manage.sh check` (command 13) auto-fixes some issues as a side effect. That is expected, not something you should
   do. Report its output verbatim.
3. After you collect all command output, return the report below and end there.

**Format rules** (a reviewer parses the report by its headings, so follow them exactly):
1. **One block:** Wrap the **entire** report in one fenced code block, with triple backticks and the `markdown` tag.
   The user can then copy it in one action.
2. Inside the report, use GitHub-flavored markdown: `**bold**` (not `__bold__`), and `-` for list items.
3. Use `##` for the report title and `###` for each numbered section, exactly as the template shows.
4. Use `- **Key:** value` for one-line data items.
5. Indent multi-line command output by 4 spaces. Don't use fenced code blocks: they can't nest inside the outer fence.
6. Commands 13 and 14 below already strip ANSI color codes. If you run any other command, strip it too:
   `command 2>&1 | sed 's/\x1b\[[0-9;]*m//g'`
7. If `git submodule status` output starts with `+` before the SHA, say so plainly. It means the checked-out commit
   differs from the pointer recorded in the parent repo.
8. Copy the template structure exactly. Do not rename, reorder or merge sections, and add no new ones. Replace only
   the `<...>` placeholders. Use `PASS`, `WARN` or `FAIL` for each verdict.
9. In command 8's diff output, lines like `Only in skills/skills/: <name>` are **expected** for skills with
   `internal: true` in their SKILL.md frontmatter. Internal skills are never copied to discovery dirs. Don't count
   these as issues in the Discovery Directories verdict.

### Commands to run (run each one and capture the output)

```bash
# 1. Project identity
basename "$(git rev-parse --show-toplevel)"

# 2. Git submodule state (actual checkout vs recorded pointer)
git submodule status skills
git ls-tree HEAD skills

# 3. .gitmodules entry for skills
git config -f .gitmodules --get submodule.skills.url
git config -f .gitmodules --get submodule.skills.branch

# 4. Submodule remote comparison
git -C skills rev-parse HEAD
git -C skills fetch origin main --quiet 2>&1 && git -C skills rev-parse origin/main
git -C skills rev-list --count HEAD..origin/main 2>/dev/null || echo "N/A"

# 5. Local modifications in submodule
git -C skills diff --name-only
git -C skills ls-files --others --exclude-standard

# 6. Discovery directory listing
find .claude/skills -type f 2>/dev/null | sort
find .agents/skills -type f 2>/dev/null | sort

# 7. Discovery dirs committed to VCS (not just local)
git ls-files .claude/skills | head -30
git ls-files .agents/skills | head -30

# 8. Content match: discovery dirs vs submodule source
diff -rq skills/skills/ .claude/skills/ 2>&1 | head -20
diff -rq skills/skills/ .agents/skills/ 2>&1 | head -20

# 9. SessionStart hook
cat .claude/settings.json 2>/dev/null || echo "FILE NOT FOUND"

# 10. Agent instruction files
ls -la AGENTS.md 2>/dev/null || echo "AGENTS.md NOT FOUND"
ls -A | grep -ix 'claude\.md' && echo "CLAUDE.md PRESENT (must not exist)" || echo "CLAUDE.md ABSENT"

# 11. Skills section in AGENTS.md
grep -n -i "skills" AGENTS.md 2>/dev/null | head -20

# 12. manage.sh version (which code is actually running)
git -C skills log --oneline -1 -- bin/manage.sh

# 13. manage.sh check (the main integrity check — auto-fixes as side effect)
./skills/bin/manage.sh check 2>&1 | sed 's/\x1b\[[0-9;]*m//g'

# 14. manage.sh status
./skills/bin/manage.sh status 2>&1 | sed 's/\x1b\[[0-9;]*m//g'

# 15. Spec validation
python3 ./skills/tests/test_skills_spec.py 2>&1 | tail -20

# 16. Recent consumer repo commits (situational awareness for reviewer)
git log --oneline -10
```

### Report format

Return the report in exactly this structure. Put `<verbatim ...>` output indented by 4 spaces, and one-value items on
the same line after the colon.

```
## Skills Health Report

**Project:** <output of command 1>
**Date:** <YYYY-MM-DD>
**Agent:** <Claude or Codex>

### 1. Submodule Registration
- **Verdict:** <PASS if url and branch are set, FAIL otherwise>
- **URL:** <output of .gitmodules url>
- **Branch tracking:** <output of .gitmodules branch>
- **Status line:** <full output of git submodule status — note if line starts with + or ->
- **Recorded commit:** <output of git ls-tree HEAD skills>

### 2. Submodule Version
- **Verdict:** <PASS if up-to-date | WARN — behind N commits>
- **Local SHA:** <full 40-char HEAD sha>
- **Remote SHA:** <full 40-char origin/main sha>
- **Commits behind:** <integer>

### 3. Submodule Cleanliness
- **Verdict:** <PASS if both empty | WARN or FAIL otherwise>
- **Modified files:** <file list or "none">
- **Untracked files:** <file list or "none">

### 4. Discovery Directories
- **Verdict:** <PASS if all match | FAIL if missing, stale, or extra files>
- **.claude/skills/ files:**
<verbatim file listing from find, one path per line>
- **.agents/skills/ files:**
<verbatim file listing from find, one path per line>
- **Committed to VCS:** <yes/no>
<verbatim git ls-files output>
- **Content match vs source:**
<verbatim diff -rq output, or "all match" if no differences>

### 5. SessionStart Hook
- **Verdict:** <PASS if correct nested format | WARN — old format | FAIL — missing>
- **settings.json contents:**
<verbatim JSON from cat .claude/settings.json>

### 6. Agent Instruction Files
- **Verdict:** <PASS if AGENTS.md exists with a skills section and no CLAUDE.md exists>
- **AGENTS.md exists:** <yes with ls -la output | no>
- **CLAUDE.md:** <CLAUDE.md ABSENT | CLAUDE.md PRESENT (must not exist)>
- **Skills section present:** <yes/no>
<verbatim grep output>

### 7. manage.sh version
- **Last commit touching manage.sh:** <output of command 12>

### 8. manage.sh check
- **Verdict:** <PASS | WARN — N warnings | FAIL>
- **Full output:**
<verbatim output of manage.sh check — already ANSI-stripped>

### 9. manage.sh status
- **Full output:**
<verbatim output of manage.sh status — already ANSI-stripped>

### 10. Spec Validation
- **Verdict:** <PASS | FAIL>
- **Output:**
<verbatim tail of test output>

### 11. Recent Activity
- **Last 10 commits:**
<verbatim git log output>

### 12. Summary
- **Overall:** <ALL PASS | N issues found (M auto-fixed)>
- **Action items:**
  1. <specific action with exact command, or "none">
```

---END---

## Reading the report

Check the returned report against this table. `check` prints the fix for most other failures. `health-check-review`
adds a row here for each new symptom it finds.

| Symptom | Likely cause | Fix |
|---|---|---|
| Discovery dirs missing or not in VCS | `git add .claude .agents` was skipped | Run `manage.sh link`, then commit |
| Content mismatch in discovery dirs | Stale copies after a sync | Run `manage.sh link` |
| No "Skills" section in AGENTS.md | Step 5 of skill-orchestrator was skipped | Add the agent-instructions template |
| Spec validation fails | Corrupted submodule content | Run `manage.sh sync` or `reinstall` |
| `check` or `status` acts unlike the current manage.sh: no auto-sync, flat `.claude/skills/<name>.md` paths, internal skills (e.g. health-check-prompt) copied or listed, `>-` in place of descriptions, PASS despite content mismatches, discovery dirs downgraded, different results across agents | The submodule is behind, so an old manage.sh runs | Run `manage.sh sync` first, then re-run `check` |
| Submodule `+` prefix in the status line | A sync or `check` moved the submodule but the pointer wasn't committed, or an ephemeral environment (e.g. Codex) started at the wrong commit | Commit the pointer (`git add skills && git commit`), or run `git submodule update --init --recursive` |
| Claude and Codex report different submodule SHAs on the same checkout | Claude's SessionStart hook moved the submodule to the recorded commit before the diagnostic | Compare "Recorded commit" with "Status line". If they match, the hook already ran |
| SessionStart hook command ends with `manage.sh link`, with no fetch or update | Old hook format: it never checks upstream | Run `manage.sh check` (auto-fixes the hook) |
| Codex fixes succeed but the next session shows the same issues | Codex sessions are ephemeral, and `git submodule update` makes no diff when the index already has the right pointer | Change the consumer AGENTS.md Codex line to `git submodule update --init --recursive && ./skills/bin/manage.sh check` (see the agent-instructions template) |

## Gotchas

- **Agents paraphrase command output.** They summarize despite "verbatim". If data is missing, check whether the agent
  dropped output. Keep the stress on verbatim output when you edit the prompt.
- **Agents misread the `+` prefix and internal-skill diff lines as failures.** Format rules 7 and 9 cover both. Check
  the table before you escalate.
- **Agents merge or rename report sections.** Compare section headers character for character when you review.
- **Keep commands and sections numbered in step.** The prompt and `health-check-review` cite them by number.
  `tests/test_health_check_prompt_numbering.py` checks the numbers and the ANSI stripping on `manage.sh` commands.
