# Design for repeated work

Start with the result the owner needs. Pick the smallest reliable read that tells the agent what to do next.
For a one-step skill, the tool's own result may suffice.

## Choose what to compare

Use the fields that change the decision. A job ID, attempt and status can tell you when to fetch a build log.
A page with a new clock or request ID can still describe the same build. Include elapsed time if it makes work due.
If two tool paths bring you back to a result you saw earlier, reuse what it settled. Choose the next check from the
work still open. Use the existing run record when a later run needs the item, its last verified result or an open step.

- **Changed or due.** Read the details needed for that item. Do the work and verify the result at its destination.
- **Unchanged.** Reuse proof while it still covers the inputs and destination. Check other due or unfinished items.
  End the run when fresh evidence covers the whole job and all required checks and reports are complete.
- **Unknown.** On a first run, a missing page, stale record or failed check, fetch the missing evidence.
  If a call returns the same error, check the missing prerequisite or try a different source. Record a persistent blocker.

After an interrupted write, look up its effect before retrying. Save a completion mark only for work you verified.
If the task must wait for a remote job, use its status or event and honor its retry interval. A later status check can
answer whether the job has finished even when two replies say “running”.

## Before trying an idea again

When a task chooses experiments or fixes, look up the closest attempts in its existing notes. Compare what each
tried, why it was meant to work, and under what conditions. A new title, another tool or a detour through other
steps can lead back to the same failed idea.

If a fair test ruled it out under today's conditions, cite the verdict and pursue a different viable approach.
Reopen the idea when a changed cause or new evidence could alter the result. Say what changed and what the next
test would distinguish. An independent repeat can also answer a question about the earlier result. Name that
question before repeating the work.

If a trial lacked the needed data, recover the missing measurement. A temporary tool failure leaves the idea open.
Use the service's retry interval and the task's existing retry limit or deadline. Keep required fresh checks and
look up any uncertain write before sending it again. Record the tested idea, conditions, outcome and evidence where
the next run already looks for decisions.

## Choose the web read

For a web research step, name its source and what each read must prove. Use the known URL for a specific page. For
discovery on a known site, use an advertised search route when available. Treat its results as leads to canonical
pages. Use a compact format such as publisher Markdown when it retains the evidence. Include a fallback for empty
results, partial pages and blocked access. Point to the [web access guide](https://github.com/astrojams1/skills/blob/main/docs/web-access.md)
from the skill step so an unattended runner can find it.

Keep the verified URL, fact and date with the run's evidence. Show when to check again, such as when a factual
claim needs current terms or a revised page. When comparing search approaches, measure the context sent to the
model using the normal tool output. Raw HTTP bytes alone describe the response size.

Reuse a job tab through inspection, edit and proof. Helpers return the result and close their tabs.
Point scheduled browser work to [cleanup](../../../docs/web-access.md#clean-up-after-a-scheduled-run)
on success and failure. Check a shared window too (James, 2026-12-29).
On a repeat, check what changed and what the next load would prove. Test the quiet case, a change,
and a lost tab. Count new loads separately from reads in place, including on successful runs.
Feed needless loads to the skill's usual problem tracker and retest the next matching run.

## Write the scheduled prompt

Point Codex or Claude Code to the skill or the project's task instructions. Include the checkout, unattended mode,
tool access or final message format only where the runner needs them. Check that the file is reachable in that runner.

For example, a task that keeps a build register could store this prompt in either scheduler.

> From the team's build-tools checkout, run “Update the build register” in `docs/builds.md` unattended.

That section tells the run to compare the build service's finished attempts with the register, across all pages.
If the register already shows `build 42 / attempt 2 / passed`, there is no need to open its log. A new attempt or a
missing row calls for an update. A write that succeeded needs no read-back. If the write timed out, one lookup
tells the run whether it still needs to write. A failed list call leaves coverage unknown.

## Check the saving

Replay the same inputs before and after the edit. Include a quiet run and a change that needs action. If the job can
fail partway, try a missing page or an interrupted write. Check the completed items, open work and required reports
first. For a task that selects ideas, also replay a renamed failed idea, a changed cause and an inconclusive trial.
Compare input and output tokens per completed run when usage is available. Otherwise report what you counted,
such as tool calls and bytes returned. Use the existing run record for the comparison.

Dupty and colleagues penalized repeated observations while training agents in two text environments. New observations
earned no bonus. Their tests measured task success and repeat behavior. The checks above adapt that idea to prompts
and measure the cost on the workflow being changed. [Paper, §§3–4](https://arxiv.org/html/2610.25957v1)
