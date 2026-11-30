# Marketing schedules shared by Claude and Codex

Both providers use the same business repository, group, job and nominal occurrence ID. The live schedule definitions, original Claude instructions, machine paths and rollback copies are private to the installation. Existing delivery workflows retain their queues and provider records.

## Running a pass

A scheduled occurrence uses the scheduled local date and time, such as `2026-11-21.0530`. An opened issue uses `issue.<number>.<created_at Unix seconds>`. Use the existing routine's timezone and pass scope throughout, including after midnight or a handoff.

1. Read the group's status with `python3 bin/marketing_gate.py --repo CHECKOUT --group GROUP status`. The repository must be a private origin shared by both workers. Initialize it once using `init` before enrolling the schedule.
2. Use the same command prefix with `claim --job JOB --slot SLOT --engine claude` or `codex`. Only `acquired` permits work. Save its token privately. A running claim excludes every other job in that group. A finished occurrence stays finished. If another occurrence needs resumption, recover its actual job, capabilities and nominal slot.
3. Read the returned checkpoint, pending effects, business ledger and any unmerged work before continuing. Put durable paths, branch names, PRs and provider IDs in checkpoints. For a remote worker, push recoverable work before yielding. Keep credentials, recipient details and message bodies out of coordination records.
4. Run `checkpoint --token TOKEN --note REFERENCE` at milestones and check ownership at least every 20 minutes. Record the actual durable progress. An unchanged checkpoint keeps the existing expiry in version 3. New progress can renew for up to 90 minutes within the assignment's `lease_until` and `handoff_by` deadlines. Save unfinished work before the earliest deadline. An explicit `yield` releases the lease. On `lost` or an unavailable store, stop all work and cancel helpers. A replacement receives a new token.
5. Before each externally visible change, claim its stable business operation with `begin --token TOKEN --effect KEY --note REFERENCE`. The key identifies the underlying action across providers and schedule slots. Use existing queue IDs, stable request IDs or provider idempotency keys. Only `started` permits execution. On `already-resolved`, reuse the receipt. On `reconcile`, look up the existing intent in the live provider and business ledger. When a result is verified, run `resolve --token TOKEN --effect KEY --note RECEIPT`. A group keeps one pending external operation at a time.
6. If a request has an unknown outcome, checkpoint it. Retry only with the same provider-enforced idempotency key, or after verifying the previous worker has stopped and the provider definitively rejected or never received the request. For a verified safe retry, record the evidence with `retry --token TOKEN --effect KEY --note EVIDENCE` and acquire a fresh `begin` before executing. Keep an unverifiable outcome pending. Provider-specific senders and queues remain the delivery authority.
7. Run `done --token TOKEN --note RECEIPT` after verifying the original skill's completion criteria. Unresolved effects prevent completion. Only the current owner can advance a pass.

## Storage and cloud access

Each group uses an orphan branch named `marketing-coordination-v1-<group>` in its private business repository. Git writers compare and swap the expected branch head. The branch holds coordination state and disables Git deployments. Leave the branch out of application PRs. Older finished slots and receipts remain available through immutable ancestor commits. The active file stays small enough for a GitHub connector.

Cloud sessions with restricted branch permissions can run `marketing_mcp.py prepare` followed by the same gate arguments. Submit the exact returned file content and expected blob SHA through GitHub's create-or-update-file operation. Run `marketing_mcp.py confirm RECEIPT`. Only confirmed results authorize action. A conflict requires a new read and proposal. If the connector fails, the other provider can still claim the work. Keep the local receipt private.

## Cutover and recovery

Export original briefs, schedule and event registrations. Start the shared gate on Claude, verify the saved instruction, then enroll that job on Codex at the cutover instant. Treat any earlier in-flight runs as legacy work. Reconcile such a run explicitly before handing it to a new worker.

`marketing_due.py --catalog FILE --plan` previews nominal work offline without claims. Claude gets the first 15 minutes of each new scheduled occurrence or issue event. Codex can then take over. A scheduled claim can displace a different expired or yielded slot with zero pending effects. The gate saves a regular slot’s checkpoint and attempt count for retry after one hour. A supplemental slot parks its checkpoint for the next opportunity. A live lease or an unresolved external action still reserves the group. Use the portfolio's own registries and operating procedures to verify production work. Use a separate disposable group for coordination tests.

To roll back, stop both Codex entry points and remove the job from its catalog. Wait for workers to stop, inspect pending operations in the group and reconcile them before restoring the saved Claude instructions. Preserve the private coordination history for subsequent handoffs.

## Local Codex worker

`marketing_worker.py` polls the private catalog and starts a subscription-authenticated Codex CLI only after acquiring work. It normally uses two independent worker lanes, an OS lock per lane and the shared remote gate. It saves each assignment privately, checks the durable completion or yield on exit, and backs off after a failed launch or quota error. An expired group lease can be recovered from another host. An inherited lane lock also lets a restarted supervisor detect a surviving local process.

Use `--check` with the catalog, runtime directory and worker protocol template to inspect login, heartbeat, cooldown and worker state without claiming anything. A `PAUSED` file beside the catalog stops new local claims. The native Codex recovery automation checks the supervisor hourly from the signed-in local host. A failed handoff on a dead lane degrades health even with a fresh heartbeat. The signed-in host can use `--recover-handoffs` to verify the remote result under the lane lock and release the local assignment. The recovery automation also restarts the supervisor when needed. Claude cloud schedules remain available while the Mac sleeps.


## Weekly subscription pacing

An installation opts in with `"weekly_pacing": true` in the private catalog. At most one existing job in each group can specify a `surplus_prompt`. This is a standalone brief for one distinct business improvement. It uses the shared group, effect IDs and receipts. Claude's original schedules and event identities continue to use their regular job IDs.

The supervisor reads the signed-in Codex account's included limits through the bundled app server and caches a redacted snapshot for up to ten minutes. It refreshes after reset and within two minutes near exhaustion. The required pace is the percentage of weekly allowance remaining divided by the percentage of the weekly window remaining. A ratio of 2 means the remaining allowance could support twice the even weekly rate. The shorter account window, when present, can reduce the pace.

| Mode | Target workers | New supplemental opportunities per available group |
| --- | ---: | --- |
| On pace, or fresh data unavailable | 2 | Scheduled and recovery work only |
| Moderately behind pace | 3 | Hourly |
| Well behind pace | 4 | Every 15 minutes, or every 5 minutes at a required pace of 3 or more |

At 3% or less weekly allowance, one worker can finish drawing down the window. Once an included limit is reported exhausted, new Codex claims stop until usage data confirms recovery. A reduction in capacity lets running work finish. The decision uses the subscription windows independently of additional credit balances. The health readback includes the measured percentages, reset time, chosen interval and target concurrency.

Due work takes priority. The same Claude startup window applies at every usage level. An extra opportunity is current-window only and needs an idle group with more than 15 minutes before its next scheduled pass. The dispatcher supplies `--lease-until` with the earliest upcoming scheduled time across the group's jobs. The gate caps the initial lease and every renewal at that time. When the time arrives, the native claim can park a supplemental checkpoint and fence the previous worker. A pending external action still requires reconciliation by a new owner before the group can run another pass. Supplemental job IDs start with `supplement.`. A `no-opportunity` completion gives that group's supplemental work six hours before checking again. A later supplemental worker sees the latest parked checkpoint.


## Sharing a busy group

After all registered helpers support version 3, run `upgrade --to 3` on each group with an idle, yielded or expired lease. Both transports reject older clients after the upgrade. Existing checkpoints, receipts, held objects and archive history stay available. The default `upgrade` continues to support the version 2 rollout.

A conflicting scheduled claim requests a turn. Codex can also use `wait --job JOB --slot SLOT` while its lanes or included allowance are occupied. The gate keeps one waiting occurrence per job. A returned `waiting` result names the first turn and its latest reserved time. Only an acquired claim authorizes work. Once a peer requests a turn, the current worker can use the lease it has already received, save its progress and yield. Further renewals respect that deadline. An unscoped pending action still needs its original slot to reconcile the provider result.

The first waiting occurrence has 15 minutes after release or expiry to claim. If its worker is unavailable, a different caller can proceed and the original occurrence remains discoverable. Codex reads the shared order, rotates away from the last served job and processes the longest eligible waits within that order. Deferred retries age from their retry time.

For a regular job with a named calendar dependency, add `"yield_to": ["sibling-job"]` in the private catalog. Both entry points use `regular_deadline` and `regular_reservations` at claim time. They pass `--lease-until ISO --next-slot JOB/SLOT` using the next actual scheduled peer occurrence, including when resuming old work. The group reserves that native occurrence for its first 15 minutes, even after an early release. For example, a Mac pass starting Monday at 05:30 Pacific reserves Monday's 07:10 cloud pass. Jobs with no configured calendar peer can continue while the group has no waiting work.

### Protecting the current occurrence of a time-sensitive job

Version 4 lets a group put one scheduled job first at its own clock times. After verifying both engines' helpers, run `protect-calendar --catalog FILE --job JOB` on an idle, expired or yielded version 3 group. The gate stores the job's timezone, activation time and weekday or month-day rules from the private catalog. An actual change needs an idle or inactive lease. Repeating the same enrollment is read-only. Reapply it when the target's calendar changes. Other groups can stay on version 3.

Every claim in the enrolled group receives a deadline at the target's next actual occurrence. This includes native and Codex work, supplemental work and old occurrences of the scheduled job itself. At its clock time, the exact current slot can claim ahead of earlier queued work. Claude gets the first 15 minutes. For the next 15 minutes either engine can start the slot. Afterward, other work can proceed even if the target has no worker. The latest eligible slot remains the first Codex candidate until it is served or the next occurrence arrives. An interrupted start keeps a turn for the other engine. Each engine gets one preferred attempt per occurrence, and ordinary checkpoint recovery remains available. An unresolved external action keeps its original reconciliation fence throughout.

### Giving one occurrence to one engine

When the owner gives a specific occurrence to one engine, record it with `assign --job JOB --slot YYYY-MM-DD.HHMM --engine claude|codex --note "OWNER WORDS, DATE"`. It applies to that exact slot only. Every other occurrence keeps the shared arrangement above. Recording it never interrupts a lease already granted. From then on, a claim or `wait` from the other engine gets `assigned`. That engine cannot claim the slot as fallback, backlog or recovery, and the dispatcher skips the slot without an error. For a protected occurrence, the other engine also loses its fallback window, so the whole group stays clear for the assigned engine for 30 minutes after the clock time. Afterward, independent work proceeds and the assigned engine can still claim late. If that engine never comes, the slot stays unprocessed and reported. If its own unresolved action is left on the slot, `isolate` that object to free the group. `done` clears the entry. `unassign --job JOB --slot SLOT` returns the slot to shared coverage. Use either command only at the owner's word, and name the occurrence. An instruction about one occurrence is not a standing rule for a job or business.

The status response identifies the enrolled schedule, the latest eligible protected slot, its two deadlines, the engines that still have a turn, any assigned occurrences, and the next clock boundary. Older due occurrences retain their nominal identities and normal eligibility. For a single upcoming occurrence on version 3, `reserve --job JOB --slot SLOT --at ISO` sets the shared reservation without acquiring a lease. It keeps an existing worker's already-granted expiry and bounds its future renewals.

## An uncertain action on one business object

A form timeout can leave the result unknown for days. Keep the provider action open until there is evidence of its outcome. If the provider confirms receipt of a submission, record that receipt and track moderation separately in the campaign ledger.

After every registered reader supports coordination state version 2, the deployment operator can run `upgrade` for the group. For an expired or yielded job, `isolate --job JOB --slot SLOT --effect EFFECT --scope OBJECT --note EVIDENCE --retry-minutes N` preserves the original pending intent and checkpoint for later review. Use this only when evidence identifies a single independent object and rules out an overlapping batch or outstanding worker operation. Ambiguous batches and payment-affecting operations retain the group fence.

Every new owner reads the held objects at claim. Use their exact scope for the same target, including aliases, and give `begin` a `--scope` for each affected object. Only `started` authorizes the external operation. An `effect-held` response directs the worker to skip that object and continue independent items. A restored slot checks provider evidence before resolving or retrying. If uncertainty persists, yielding restores its scoped hold and retry time.
