# Agent jobs on the Mac mini

The Mac mini has 16 GB of memory and 10 cores. James uses it all day, and it also hosts 17 GitHub runners. When
several agents start together, it swaps to disk until it barely works (James, 2026-12-11). These rules cover agents
that start on the Mac itself: Claude Desktop scheduled tasks, Codex automations, and LaunchAgents that start an
agent. Cloud routines don't run here, so they are not covered.

## Rules

- **Start overnight.** A local agent job starts between 01:00 and 05:59 Pacific. Daytime is James's.
- **One at a time.** Start times are at least 30 minutes apart. A job that builds with Xcode, renders video or
  drives a browser gets enough room for its usual run first (`list_task_runs` for Claude, `automation_runs` in
  `/Volumes/ssd/.codex/sqlite/codex.db` for Codex).
- **Check before you add or move a job.** Run `python3 bin/mac_schedule_audit.py` from this repository. It lists
  every local job by start time, the past week's hours under memory pressure, and anything that breaks these rules.
- **The Codex marketing worker waits under pressure.** `bin/marketing_worker.py` starts at most one lane while macOS
  reports memory pressure as warning, and none while it is critical. Running lanes finish. The work waits, and
  nothing is dropped.

Exit 1 lists recurring starts outside the window or too close together. Exit 2 means an enabled Claude task
has a missing working directory or task file. Repair that path first, then rerun the audit. A dispatch
timestamp can be recorded even when the task was skipped. Use the permanent project directory for cleanup
jobs. Check the report and activity ledger to confirm that work actually ran.
The audit lists Claude deadlines, Codex rules with `COUNT=1` and jobs that repeat all day separately from weekly jobs.
For Codex the rule shows possible start times. Read the scheduled date in the app.
Check its date before moving it. The hours under memory pressure are observations from the last seven days.
Match them to actual run times before moving a job.

## Timetable (Pacific)

| Start | Job | Engine | Heavy |
| --- | --- | --- | --- |
| Mon 01:00 | [Ouro weekly lead search](https://github.com/jinj-mu/ouro-ngem-proposals/blob/main/.agents/skills/ouro-rfp-leads/references/weekly.md) | Codex Astra 6.3 | |
| Tue–Sat 01:00 | IRA monitor recovery, only for an uncovered cloud date | Codex | |
| Sun 01:00 | Weekly private family research | Codex Astra 6.3 | |
| Daily 01:30 | App Store review submissions | Claude | [One build or simulator check at a time](../skills/app-release/references/daily-review-run.md#mac-builds-and-tests) |
| Daily 02:00 | Ouro daily bid summary refresh (tracker only) | Codex Astra 6.3 | |
| Wed, Fri 02:35 | Personal board search (private project) | Codex Astra 6.3 | |
| Mon 02:45 | Shrinking Theory weekly research | Codex | |
| Mon 03:45 | Nametag weekly little hellos | Codex | Xcode |
| Tue 02:45 | Abandoned PRs | Claude | |
| Thu 02:45 | Scheduled skill audit | Codex Astra 6.3 | |
| Mon, Tue, Thu, Sat, Sun 03:15 | [Orbit email counts](https://github.com/astrojams1/orbit/blob/main/skills/orbit-mail/SKILL.md) | Codex Astra 6.3 | |
| Wed 04:00 | Orbit email counts | Codex Astra 6.3 | |
| Wed 03:30 | School Scout data | Claude | browser |
| Fri 03:05 | Claude run review in the owner’s chat, from Dec 25 through the first verified review after Jan 7 | Codex Astra 6.3 | |
| Fri 03:35 | [Orbit dashboard review and email counts](https://github.com/astrojams1/orbit/blob/main/skills/orbit-review/SKILL.md) | Codex Astra 6.3 | browser |
| Sat 02:30 | [Weekly repairs for both engines](../skills/scheduled-skill-audit/references/repairs.md), including Predictions and this audit | Claude | |
| Sat 03:45 | Uncommitted work | Claude | |
| Sun 02:45 | Voice-check detector audit | Claude | browser |
| Tue, Thu 03:50 | App marketing browser, directory and source follow-up | Codex Astra 6.3 | browser |
| Sun 03:50 | [PH Clone Scout](../skills/ph-clone-scout/SKILL.md) | Codex | |
| Daily 04:30 | Recover @astronautio on X | Codex | |
| Daily 05:00 through 2027-01-10 | Las Vegas Upwork trial report in the owner’s chat | Codex Astra 6.3 | |
| Mon 05:00 on 2027-01-25 | One-time hosting cost review in the owner’s chat | Codex Astra 6.3 | |
| Daily 05:30 | App marketing Mac pass, including catalog checks and agent searches | Claude, Codex Astra 6.3 for Shorts creation | video, browser |
| Daily 16:30 until the next Vercel invoice is checked | Extra-seat check in the owner’s chat. Codex picked this time. It is outside the window, so the audit flags it | Codex Astra 6.3 | |

These run all day: the Codex marketing worker (polls every 2 minutes and starts a Codex agent per claimed job), its
hourly recovery check at minute 23 (a short Codex agent run that also supplies the private
Newsworthy totals before the Monday and Thursday growth reviews), the Pipsqueak outreach caller at minutes 4 and 34 (it starts a GitHub workflow), the 15-minute Codex
watch for Jinjin’s Ouro merges, the 15-minute resource sampler and the 5-minute Codex config health check. The App marketing Mac pass keeps 05:30 because the marketing
gate's catalog holds that slot. Move it only together with the catalog
(`/Volumes/ssd/projects/skills/marketing-orchestration/README.md`).

When a job changes, update this table in the same change.
