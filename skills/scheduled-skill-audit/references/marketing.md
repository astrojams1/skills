# Test the work behind each marketing run

Read the growth goals and last two weeks of evidence first. Use the current default branch for each project.
Read the private marketing orchestration README, catalog, active claims, open actions and worker reports.
Check the actual engine, scheduled time, credential access, slow steps, skips, recovery and final business change.
Follow each handoff through the next read. Compare the last seven days with the seven before, with the source
date for each number. Keep full runs, quick replies, extra work and retries separate.

From the skills repository, save the outputs of these reads in the private run folder.

```sh
python3.12 "$S/scripts/marketing.py" > "$R/marketing.json"
python3.12 bin/marketing_sender_health.py > "$R/senders.json"
python3.12 "$S/scripts/quality.py" > "$R/quality.json"
/opt/homebrew/opt/node@22/bin/node "$S/scripts/mail-test.mjs" > "$R/budget.json"
(cd /Volumes/ssd/code/growth-okrs && python3.12 scripts/okr.py score --from-origin --json) > "$R/score.json"
```

Check every exit code. Fix an unmapped job. Compare gate slots with the business logs and provider receipts.
Read the last batch and workflow gaps in `quality.json`. Compare each full day's starts and successes
with the current workflow clock. The day ends ten minutes before the read. Check other callers too. Its window is the latest page of runs, with
pushes and manual runs excluded from the gaps. A close can mean a newer run took over. A time match is a clue. Look for the exact receipt, including late
and off-clock work. For a job with no start this week, replay its last real inputs and its next due case.

## Check browser use

Give the Mac pass a `browser_review` in its audit note. Compare both weeks of `browser` in
`marketing.json`. Count first opens, reuses, save checks, recoveries, repeats prevented and wasted
loads. An unmeasured stage is unknown. Check the run's own tool calls or private helpers for missing
counts, separate bridges, and repeated checks or recoveries. Use the same test for other browser jobs.
Match `carried_browser` to the job ledgers between stages. Check `native_review` against
the exact owner’s calls and results, including each navigation inside a batch.
Two reads from one tab cost no new load. Check what changed between loads.

For waste, repair the caller and replay that case. Check the next real run for the same work.
If it recurs, reopen `browser-reopens` in app marketing and fix the failed change. Keep an untested
fix in the next report until a real run exercises it.

## Trace each campaign

From the skills checkout, run the following for each business at the current default branch.
Fix issues in the shared source and sync the private copies.

```sh
python3 skills/marketing-research/scripts/brief.py --repo "$business" --check-copies --summary
```

Check every live app and each business. Match feedback to the source, a gap to the actual page and
each due treatment to its owner, receipt and verdict. Check for old evidence, conflicting feedback,
missed checks, repeated contacts and double credit. Follow any stale source or late decision to its cause.
Keep the evidence private. Test retries and a closed channel in a fixture.

## Go past the stop

Use James's standing test override on every run. First run with normal limits. Then lift each owner-set
cap, time, prior completion, pacing or queue limit that hides later work. Change one thing at a time
in memory or in an isolated copy. Freeze time and use synthetic data. Replace every delivery, write and
payment client with a local recorder before entry. Remove credentials and cut network access for the replay.
Check the actual message, link, target rules, retry, unsubscribe, duplicate and downstream state. Test a stale
claim, an unknown send and a late reply. One real action must stay one after a retry. Check the normal case
again. Keep the before and after proof. Never turn a test into a live claim, contact or sale. Keep provider
blocks, opt-outs, legal limits and consent intact. Never route around a sender. Stop and report a real failed
send under the owner's mail rules. Disclose any step a test could not reach.

## Read the result

- **App marketing.** Run both work lists with the current profiles. Test cloud replies, directory receipts
  and search experiments against live pages. On the Mac check listing changes, video briefs, review handoff,
  releases and download evidence. Follow carried jobs too. Match cuts to the creation receipt and the file
  hash. Only Astra 6.3 makes or revises cuts. Check eligibility again at handoff. Count downloads with full
  coverage and the right comparison days. Separate reach from the goal.
- **Clean Streets.** Check both field schedules against the same timeline. Verify a post reached its outlet,
  the photos are safe and test visits are gone. Replay inbox routing, reply and follow-up with test threads.
  Trace fundraising from ask through reply to paid monthly support. The sender fold and the pass can
  describe the same mail. Count unique receipts. Quiet reply scans can leave no business log. Check the site, search and donation path.
  Compare work on quiet scans with the number of new events. Account for replies handled elsewhere.
- **Money Coaching, Vegas and Pipsqueak.** Compare queue imports, sender runs, sends, bounces, replies,
  visits and the final application, buyer yes or active clinician. Read samples across stages for repeated
  copy, bad fit, stale claims and hard next steps. Check suppressed contacts and follow-ups across businesses.
  A zero queue can mean import or removal. Verify delivery separately. Compare the age of the oldest eligible
  draft with the actual next send. Include alternate callers and the shared mailbox.
- **Research and other jobs.** Find the decision, experiment or real outcome each report changed. Test a
  new source, empty input and a repeat. Add new sales paths as they appear.

For each marketing note set `marketing` true. Give `metric` with the source date and goal, `replay` with actual
inputs and outputs, `test_override` with each change and result or why none applied, and `finding` with the
weakest step. Record evidence, uncertainty and the next test. Report a blocked step even when earlier tests pass.
