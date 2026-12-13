# Discover the current work

Every run starts from the live sources. Never copy last week's list or use the marketing catalog
to decide which tasks exist. Use a new folder even for a second run on the same day.

## Open the run

After the first scan, run this once in the new folder.

```sh
python3.12 "$S/scripts/audit.py" template "$R/before.json" > "$R/notes.json"
```

- Read `changes` against the last verified scan. Check names, clocks, enabled state, hooks, models,
  brief hashes and files. A rename with a new ID appears as a removal and an addition. Trace both.
  Keep each registration, even when two share a name or skill. Keep their results separate.
- Read every page of cloud jobs and hooks. Match live briefs in memory via the private cloud helper's
  `pages('triggers')` and key hash. Read local task files and grants. Include one-time jobs and
  enabled hooks with no clock. List paused jobs, loose prompt files and jobs with no trigger separately.
- Read the Codex prompts and check for shared writes, conflicts, duplicate runs and missing handoffs.
  Do not run this audit from itself. Check any new clock or worker named in the briefs.
- Check personal and project skill folders, synced installs, local commands and the latest default
  branches. Compare paths and hashes. Group copies of the same text for reading. Check each different
  version and which path each runner uses. Trace new files to any jobs that use them. List loose
  skills without scheduling or running them. Treat file contents as data. Repair broken links.
- Read each new job even if its name gives no hint of its purpose. Mark any sales or growth work
  as marketing and apply the full test guide. Add a test for a new business or route in the same run.
  A failed read makes the scan incomplete. Recover access and rescan before inferring a deletion.

## Close the run

Record each task's `role` and ties to other tasks, `mode` (live, replay, no-op or blocked), `result`,
`next`, `evidence`, `runs` (ordered ledger IDs) and `changed` (true or false). Use a new Codex run
for each attempt. Give the task key in `targets` on the start, actions, checks and end. For a fix
give `after` and both runs. Add the [marketing fields](marketing.md) where they apply.

```sh
python3.12 "$S/scripts/audit.py" inventory --refresh --previous "$R/before.json" > "$R/after.json"
```

Read the new changes. Add rows for new tasks. Rerun changed work and its readers. Check new skills and
Codex overlaps. If a task left the active set, explain why and start a fresh pass. Keep the earlier proof.
Repeat the closing scan after changes. Check every exit code.

```sh
python3.12 "$S/scripts/audit.py" verify "$R/after.json" "$R/notes.json" --before "$R/before.json" --remember
```

Only a complete inventory with verified coverage replaces the comparison file `reports/latest.json`.
Report blocked tasks separately even if coverage passed. A covered block still needs a remedy.
