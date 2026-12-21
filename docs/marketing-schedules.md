# Marketing schedules shared by any number of agents

Claude, Codex and any agent added later share the same scheduled marketing work. Each job keeps its original schedule and brief. Any engine can resume it when the usual one is out of credits or offline. Two engines never run the same job at once, and no engine can lock another out of unrelated work. The live schedule definitions, original Claude instructions, machine paths and rollback copies are private to the installation.

This page describes coordination version 5. Section [Older groups](#older-groups-versions-1-4) covers the format it replaces.

## The three rules

1. **One lane per job.** A business group (for example `cleanstreets`) holds a lease for each job, not one lease for the whole business. A long Patreon pass never delays the inbox. Within a job, only one engine works at a time. Each GitHub issue event is its own lane.
2. **The newest occurrence wins.** A job's occurrences are its schedule times, such as `2026-11-30.1300`. When a newer one starts, any older idle occurrence of that job closes as `superseded`. Its checkpoint reaches the new owner as `carryover`. Missed runs never pile up as backlog. A claim for an older occurrence after a newer one exists returns `superseded`.
3. **Outward actions are fenced per object.** Every send, post, submission or payment-affecting change is registered with `begin` before it happens and settled with `resolve` or `retry` afterward. An action whose outcome is unknown holds only its own object. It does that across jobs, occurrences and engines, and never holds a whole business.

## Who may claim

Engines are plain lowercase names: `claude`, `codex`, `gemini` and so on. A job may have a **primary** engine with a head start. By default this is Claude with 15 minutes. During that window `claim` returns `not-yet` to every other engine. Afterward any engine can claim the occurrence. A primary that started and stopped early, for example out of credits, can be relieved at once. A job with no primary is open to every engine immediately. The primary and its head start are stored in the group, so every engine reads the same rule:

    python3 bin/marketing_gate.py --repo CHECKOUT --group GROUP configure --job JOB --primary claude --grace-minutes 15
    python3 bin/marketing_gate.py --repo CHECKOUT --group GROUP configure --job JOB --primary none

The owner can also give one exact occurrence to one engine with `assign --job JOB --slot SLOT --engine NAME --note "OWNER WORDS, DATE"`. Other engines then get `assigned` for that occurrence, even as fallback. It covers that occurrence only and is cleared when it finishes. `unassign` returns it to shared coverage. Use either only at the owner's word, and name the occurrence. An instruction about one run is not a standing rule for a job or business.

## Running a pass

The slot is the scheduled local date and time in the job's timezone, such as `2026-11-30.1300`. An opened issue uses `issue.<number>.<created_at Unix seconds>`. Use the slot's pass even when work starts late.

1. `claim --job JOB --slot SLOT --engine NAME --token-file PRIVATE_PATH`. Only `acquired` permits work. The gate writes the token to that owner-only file and leaves it out of the reply. Pass `--token-file PRIVATE_PATH` instead of `--token` to every later command. Repeating the same claim with the same file is safe: it returns the lease you already hold. Without `--token-file` the reply carries the token, which must then be kept private and never filtered out unsaved.
   - `busy`: another engine is running this job. If `retry_at` is within your session, wait and claim once more then. Otherwise exit. A newer occurrence's claim asks an older live run of the same job to hand over within 15 minutes, and its lease ends then.
   - `not-yet`: the primary engine's head start runs until `until`.
   - `done`, `superseded` or `assigned`: exit without work.
   - `deferred`: the previous owner asked for a pause until `retry_at`.
2. Read `checkpoint`, `carryover`, `reconcile` and `held` in the reply. Resume from the last verified result. Read each action in `reconcile` against its last provider evidence and the business ledger. Match the effect, job, object and original slot. Check a new receipt, changed listing or feed, a newly available account, a provider retry time or an untried source. Reuse an unchanged result. A public listing that is missing cannot prove a rejection. Only the owner settles the action.
3. `checkpoint --token-file PRIVATE_PATH --note REFERENCE` after real progress, at least every 20 minutes. A lease lasts 45 minutes from the last new checkpoint. Repeating the same note does not extend it. A crashed or silent owner loses the job after at most 45 minutes. Honor `handoff_by` when a reply includes it: save, then yield before it.
4. Before each outward action: `begin --token TOKEN --effect KEY --scope OBJECT --note REFERENCE`. Repeat `--scope` for each object the action touches. KEY identifies the intended action across engines, retries and occurrences. Only `started` permits the action.
   - `already-resolved`: reuse the receipt.
   - `effect-held`: another job or engine has an open action on that object. Skip the object and continue with other work.
   - `reconcile`: this job has an action that needs settling first.
   - `scope-required`: name the objects.
   After the provider confirms, `resolve --token TOKEN --effect KEY --note RECEIPT`. Use `retry` only when the provider proves the action never happened, or enforces the same idempotency key.
5. Finish with `done --token TOKEN --note RECEIPT`. Open actions must be settled first. To stop early, `yield --token TOKEN --note NEXT_STEP`. Add `--retry-minutes N` when the work must wait for a provider. A yield releases the lane at once, and any engine can continue from the checkpoint.

An action that stays uncertain after its owner stops becomes a **hold** on its named objects. Later passes of the same job see it in `reconcile` and `held`. They can work on everything else and finish their occurrence. The hold clears when a pass of that job verifies the provider outcome and runs `resolve` or `retry`. An action with no named object (`begin` without `--scope`) is a batch with unknown targets. It is allowed only while no other action in the group is open. Until its own job settles it, that job's next owner must reconcile it before doing anything else.

### Retired app submissions

The [receipt steps](../skills/app-marketing/references/receipts.md) distinguish the end of active work
from proof of delivery. The gate still lists these objects in `held` and `reconcile` so both engines
block duplicates. Match the retired record before any lookup. Leave the guard alone. A new daily edition
requires the live dated publication and an updated reading. A new name or slot never creates a new edition.

## Storage and cloud access

Each group uses an orphan branch named `marketing-coordination-v1-<group>` in its private business repository. The name is historical, and `state.json` carries the real version. Writers compare and swap the expected branch head, so concurrent claims settle to one winner. The branch also disables Git deployments. Leave it out of application PRs. Older finished slots and receipts remain available through ancestor commits, which keeps the active file small enough for a GitHub connector.

Cloud sessions with restricted branch permissions run `marketing_mcp.py prepare` followed by the same gate arguments. They submit the returned file content and expected blob SHA through GitHub's create-or-update-file operation, then run `marketing_mcp.py confirm RECEIPT`. Only a confirmed result authorizes action. A conflict requires a fresh read and proposal.

## Adding an engine

Any agent that can run Python and Git with access to the business repositories can take part:

- **Its own scheduler.** Give each routine the job ID, its schedule, the gate commands above and `--engine NAME`. Claude's cloud routines and Mac task work this way.
- **The shared worker.** On the Mac, run `bin/marketing_worker.py --engine NAME --agent-command '["agent-cli", "--non-interactive"]'` with the private catalog, runtime directory and worker protocol. The command must read its prompt on standard input and exit when done. The worker polls every two minutes. It takes only due work its engine may claim: the newest occurrence of each job, after any primary's head start, and open issues. Each assignment has its own private file and token. Codex is the default engine and adds subscription pacing.

No code change is needed to add an engine. Change a job's primary only at the owner's word.

## Previews and checks

`marketing_due.py --catalog FILE --plan` previews nominal work offline without claims. `status` shows every lane, its engine, expiry, checkpoint and carryover. It also shows open actions (`held`, with `in_progress` for those a live owner is handling), finished occurrences, primaries and assignments. Use a disposable group for coordination tests; a real campaign action is never needed to verify the gate.

## Upgrading a group to version 5

Version 5 requires every reader of the group to run a release that understands it: each gated routine's pinned helper, the Mac task and every worker. Older helpers refuse version 5 as unsupported and stop without acting. Once they are re-pinned, run this while the group has no live lease:

    python3 bin/marketing_gate.py --repo CHECKOUT --group GROUP upgrade --to 5 --primary claude --grace-minutes 15 --job JOB [--job JOB ...]

The upgrade keeps finished occurrences, receipts, assignments and every open action, with its scope where one was recorded. The newest interrupted occurrence of each job becomes that job's resumable lease. Older ones close as superseded, and their checkpoints carry forward. Waiting queues, turn windows, reservations and the protected calendar are dropped because separate lanes make them unnecessary. A new group runs `init`, then the same upgrade.

To roll back a group, keep it on a release that reads version 5 until every lane is idle and every open action is settled. Older formats cannot represent several live leases.

## Older groups (versions 1-4)

Versions 1-4 gave each group one owner at a time. They added waiting turns (`wait`, `turn_until`), a reservation for the next native start (`reserve`, `--next-slot`), a protected job calendar (`protect-calendar`), displaced-slot retries (`deferred`, `retry_at`), parked supplemental work (`park`) and object isolation (`isolate`). This release still serves those groups unchanged. On a version 5 group these operations return `not-needed`, and `wait` returns `idle`.

## Weekly subscription pacing (Codex worker)

An installation opts in with `"weekly_pacing": true` in the private catalog. At most one job in each group can specify a `surplus_prompt`. This is a standalone brief for one distinct business improvement. Supplemental job IDs start with `supplement.` and have their own lane. They run only when the group has no regular work due for that engine. A newer supplemental occurrence supersedes an idle older one and receives its checkpoint. A `no-opportunity` completion pauses that group's supplemental work for six hours.

The supervisor reads the signed-in Codex account's included limits through the bundled app server. It caches a redacted snapshot for up to ten minutes and refreshes after reset and within two minutes of exhaustion. The required pace is the percentage of weekly allowance remaining divided by the percentage of the weekly window remaining.

| Mode | Target workers | New supplemental opportunities per available group |
| --- | ---: | --- |
| On pace, or fresh data unavailable | 2 | Scheduled and recovery work only |
| Moderately behind pace | 3 | Hourly |
| Well behind pace | 4 | Every 15 minutes, or every 5 minutes at a required pace of 3 or more |

At 3% or less weekly allowance, one worker can finish drawing down the window. Once an included limit is reported exhausted, new Codex claims stop until usage data confirms recovery. Other engines run without pacing.
