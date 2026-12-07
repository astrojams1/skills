---
name: health-check-review
internal: true
description: >-
  Process health check reports from consumer repos. Use when the user pastes
  a health check report, asks to diagnose a consumer repo integration, or
  wants to review skills integration issues. Analyzes report data, finds
  bugs in manage.sh or skills code, suggests improvements to the
  health-check-prompt, and gives step-by-step next steps.
metadata:
  version: "1.3.0"
---

# Health check review

**Turn pasted health reports into fixes in this repo and clear next steps for the consumer repo.** The goal is a clean
report from the consumer repo: every section PASS, zero warnings, zero failures. Next steps exist only to close the gap
between the current report and that goal.

Done means: every finding is classified, and bugs here are fixed and tested. The prompt is better where the reports
showed a gap, and your reply ends with the summary in [Report](#report).

Start on your own when the owner pastes a "Skills Health Report". Reports arrive in one fenced code block. Parse the
markdown inside the fence.

## Where things are

| What | Where |
|---|---|
| The prompt, commands, report template and diagnostic table | `skills/health-check-prompt/SKILL.md` |
| The integration CLI, where most bugs live | `bin/manage.sh` |

## A run

1. **Parse** each report, and note which agent (Claude or Codex) wrote it.
2. **Check the manage.sh version first** (section 7). An old manage.sh prints misleading `check` output, and version
   skew causes most differences between Claude and Codex reports. If it is old, or differs between reports, the consumer
   syncs first and you diagnose again.
3. **Compare agents** when you have reports from more than one:

   | Dimension | What to check |
   |-----------|---------------|
   | Submodule SHA | Same commit? Did Claude's SessionStart hook reset to the recorded pointer? Look for a `+` prefix in Codex's status line. |
   | Discovery dirs | Same files? Stale flat files in one but not the other? Internal skills present? |
   | check output | Did one auto-fix while the other only warned? Did `check` run before or after a sync? It auto-fixes, so a second run prints different output. |
   | Spec validation | Same pass count? Older versions run fewer tests. That is expected, not a bug. |

4. **Classify** each finding as one of these:

   | Classification | Meaning | Where to act |
   |---------------|---------|--------------|
   | **Bug** | Code defect in manage.sh or a skill file | Fix in this repo |
   | **Version skew** | Old manage.sh lacks a feature or fix | Self-heals after the consumer runs `manage.sh sync` |
   | **Consumer action** | Needs manual steps in the consumer repo | Put in next steps |
   | **Prompt improvement** | Health-check-prompt should gather better data or give clearer orders | Edit `skills/health-check-prompt/SKILL.md` |

5. **Fix bugs** at the root cause, usually in `bin/manage.sh`. Add each new symptom to the diagnostic table in
   `skills/health-check-prompt/SKILL.md`.
6. **Improve the prompt** where the reports show missing data, output agents read differently, format drift, table
   gaps or ANSI leaks.
7. **Commit and push.** Run `bin/manage.sh link` to refresh the discovery copies, then `bin/test`. Commit with a message
   that says what changed, and push to the working branch.
8. **Report** (see [Report](#report)). Always end your reply with it.

## Report

End every reply with this summary:

```
## Health Check Review

### Issues Found

| # | Issue | Classification | Status |
|---|-------|---------------|--------|
| 1 | <short description> | Bug / Version skew / Consumer action / Prompt improvement | Fixed / Needs consumer action |

### Actions Taken (this repo)

1. <what was fixed, which file, which commit>
2. ...

(or "None — no bugs found.")

### Next Steps — Skills Repo

1. <remaining action with exact command>
2. ...

(or "None — all fixes committed and pushed.")

### Next Steps — Consumer Repo (<project name>)
```

Under the last heading, put the consumer actions as **one agent prompt** in a fenced code block of four backticks. The
owner pastes it to an agent in the consumer repo. It must stand alone: that agent can't see this skill or
health-check-prompt. Give all context, exact commands and expected results. Keep the step order: each step depends on
the one before. Codex sessions are ephemeral, so commit after the auto-fixes and again after any manual fixes. Always
end with the full health check, the part most often left out. Use this template:

````
<Context: what the health report found and what needs fixing>

Run the following steps IN ORDER. Do not skip or reorder steps.

## Step 1: Sync submodule to latest
./skills/bin/manage.sh sync

## Step 2: Run integrity check (auto-fixes hooks and discovery dirs)
./skills/bin/manage.sh check 2>&1 | sed 's/\x1b\[[0-9;]*m//g'

## Step 3: Commit auto-fixes
git add .claude .agents skills
git status
git diff --cached --stat
git commit -m "chore: sync skills and apply auto-fixes"

## Step 4: Manual fixes (if any)
<specific instructions for issues check cannot auto-fix, or "No manual fixes needed.">

## Step 5: Verify — re-run the full health check
<paste the full verification prompt from health-check-prompt SKILL.md: the "Commands to run" section, the "Report format" section (including format rules and the complete report template). The consumer agent does NOT have access to health-check-prompt — everything it needs to produce a correctly formatted report must be inlined here.>

Every section should now show PASS.
````

If the report was already clean (all PASS, no warnings), write this under the heading instead:

```
None — report is clean. No consumer repo actions needed.
```

For known symptoms and their fixes, use the diagnostic table in `skills/health-check-prompt/SKILL.md`.
