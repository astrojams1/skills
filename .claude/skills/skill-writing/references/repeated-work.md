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

## Write the scheduled prompt

Point Codex or Claude Code to the skill or the project's task instructions. Include the checkout, unattended mode,
tool access or final message format only where the runner needs them. Check that the file is reachable in that runner.

For example, a task that keeps a build register could store this prompt in either scheduler.

> From the team's build-tools checkout, run “Update the build register” in `docs/builds.md` unattended.

That section tells the run to compare the build service's finished attempts with the register, across all pages.
If the register already shows `build 42 / attempt 2 / passed`, there is no need to open its log. A new attempt or a
missing row calls for an update. Read the row back. If the write timed out, that same lookup tells the run whether
it still needs to write. A failed list call leaves coverage unknown.

## Check the saving

Replay the same inputs before and after the edit. Include a quiet run and a change that needs action. If the job can
fail partway, try a missing page or an interrupted write. Check the completed items, open work and required reports
first. Compare input and output tokens per completed run when usage is available. Otherwise report what you counted,
such as tool calls and bytes returned. Use the existing run record for the comparison.

Dupty and colleagues penalized repeated observations while training agents in two text environments. New observations
earned no bonus. Their tests measured task success and repeat behavior. The checks above adapt that idea to prompts
and measure the cost on the workflow being changed. [Paper, §§3–4](https://arxiv.org/html/2610.25957v1)
