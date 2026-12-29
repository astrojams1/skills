# When a model changes

## Check releases

In Monday’s research brief, check [OpenAI’s model notes](https://help.openai.com/en/articles/9624314-model-release-notes),
[Codex changes](https://learn.chatgpt.com/docs/changelog), [Claude changes](https://claude.com/changelog)
and [Anthropic’s platform notes](https://platform.claude.com/docs/en/release-notes/overview).
Compare with the last dated check and the [release log](../../marketing-research/ledger/video-models.md).
Append changed facts and decisions there. Include updates to an existing model or tool.
Check what the account and the tool we use can actually run. An API launch alone tells us little about the desktop app.

In **Sessions**, write the check date and links. For each relevant change, give the model ID,
release date, role, specific weakness it might fix and the test that could show it.
Distinguish released, available, allowed, tested and adopted. Note unchanged sources or gaps.
Send a credible improvement to the growth review, even for a stopped effort. A release can change
the case for a test. It cannot change the production rule, campaign status or posting schedule.

## Compare like work

On the Mac, read `/Volumes/ssd/projects/app-shorts/model-benchmark.json` for saved cases and the last private verdict.
Keep the answer key away from the reviewers. For a new test save the brief, inputs, old cut, judging criteria
and the result that would change the decision. Include a case that failed before and a strong example.
Use the same materials and tools. Keep other roles fixed to isolate the change you want to measure.

- **Maker.** Only Codex Astra 6.3 creates or revises YouTube videos under the owner’s current
  [film direction](../../youtube-shorts/references/direction.md). Record other makers as candidates
  pending a change to that instruction. It covers private test cuts too.
- **Reviewer.** Compare reviewers on the same saved cuts. Hide model names and earlier votes.
  Check which known defects each catches and how often a clean cut gets flagged.
  After both verdicts, match timing claims against [frames from the same file](../../youtube-shorts/references/cut-review.md).
  Keep marked frames in the private key. Giving them to a reviewer would reveal where to look.
- **Quality.** For eligible cuts, shuffle the order for independent reviewers. After one watch,
  ask what the viewer wanted, what changed and why. Record the preference, missed words, unreadable
  captions, factual errors, revisions and time. A new reviewer can change scores for the same work.

Write the comparison in the private episode folder. Link the result from the private benchmark’s `trials` list.
Record the trial ID, role, versions, evidence,
result and keep, retest or reject decision. Retest a promising result on a different brief.
A repeated win without lost accuracy or clarity supports a recommendation to the growth review.
Keep a tie or sparse result open as evidence of uncertainty. Revisit it when the inputs change.

## Record the team

The uploader matches the maker’s `candidate.json` to the exact video bytes.
Before an eligible upload, save known roles in `model-roles.json` beside the master.
Use the actual model IDs and snapshot or build when known. Omit unknown fields.
A release date, a scheduled model or the current default cannot identify a past contributor.

| Field | What to save |
|---|---|
| `episode`, `sha256`, `evidence` | Episode ID, digest of the final video and where the role evidence came from |
| `maker`, `script`, `sound`, `reviewer` | Who made the film, wrote the script, made the audio and judged the cut |
| `workflow`, `trial` | Production guide revision and any private comparison ID |

The upload saves the models and final review scores in the private registry.
For older work the report checks the saved master and matching receipts. Conflicts and missing
records stay unattributed. Rejections and private experiments belong in the trial record.
They never count as published videos.

## Read the result

From the growth skill run `node scripts/evaluate.mjs --models`. Add `--app SLUG` for a product.
It groups [first readings](metrics.md#compare-first-reads) by role, workflow and business goal.
Look at the sample sizes and unknowns. Compare similar lengths, subjects and audiences.
Check who stayed, how long, subscribers gained and the separate download or lead outcome.
A higher review score can coexist with weak reach. A view win alone cannot establish business lift.

For an authorized campaign test, compare matched app weeks with and without a new Short.
Set the target gain and the read date before release. Include retirements, delayed downloads
and production time in the decision. Tell the growth review which part improved and what remains unknown.
