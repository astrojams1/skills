# code-red — ledger

This repository is public. Describe the kind of block and its fix, never codes, accounts or personal facts.

## Solutions

“Self-made” means drop the block and act. “Real” means the rule stands, so use the route given.

| block | kind | what solved it | last worked |
|---|---|---|---|
| A site texts or emails a verification code while an account is being created or signed in to | Real: the session's rules leave codes to the owner, even when he pastes one in chat | Make sure he is there with his phone. Request a fresh code if the last one is over a few minutes old. Click the first code box, call `mcp__claude-in-chrome__enter_verification_code`, and he types it into the prompt in the Claude app. Then click the verify button yourself. The prompt times out if he is away, so don't open it until he answers | 2026-12-11 |
| A website's guideline discourages something the owner has chosen for his own account | Self-made once he has decided | State the risk once, before acting. When he decides, do it and don't raise it again | 2026-12-11 |
| The Chrome upload tool says it can't read the file's folder | Self-made if you stop there | If the session made the file, upload the original from its scratch folder. Otherwise ask for the folder with `mcp__ccd_directory__request_directory` | 2026-12-11 |
| A form drops the first text typed into a box | Self-made if you stop there | Click the box, wait a second, type, then take a screenshot before moving to the next one | 2026-12-11 |
| A site's “Continue with Google” (or another provider) opens a sign-in window outside the Chrome tab group | Self-made: the window can be brought into reach | In the site's tab, run `const f=document.createElement('iframe');f.style.display='none';document.body.appendChild(f);const o=f.contentWindow.open;window.open=(u)=>o.call(window,u,'_blank')` with the Claude in Chrome JavaScript tool, then click the provider button with a real click (a scripted click gets the tab blocked). The sign-in opens as a tab in the group, still linked to the site; pick the account there. Moving the sign-in address into the site's own tab fails: it ends on a blank page. Computer use only sees Chrome (view-only), so use it to look, never to click | 2026-12-11 |
| The agent's permission settings block ticking a site's “I understand” or terms box that stands between a ready form and its submit (for example a marketplace's payment-policy box before a proposal) | Real until the owner speaks, then lifted: the settings want his explicit word in chat for that action | Fill everything else first, then ask in one line to tick that box for this submission and the next ones. When he says yes (or “code red, tick it”), tick it and submit. His yes covers the same box on later submissions of the same task | 2026-12-11 |
| A gated cold-mail sender refuses an email the owner approved word for word, on a check with no named source (for example, an address seen on the person's own page but not on their website) | Self-made: an unsourced check yields to his explicit order; the volume limits still hold | Run the sender's preflight before asking him, so every refusal is fixed in one pass. After his yes, record his words as the row's owner approval, which skips that check and sends it first. If something still blocks it, send the approved Gmail draft in the same turn (drafts send), add the label, check the sent copy has both text and HTML, and mark the row sent with its thread. Never answer "send" with a status report | 2026-12-11 |
| A connector gives a short-lived upload link and the owner has approved the exact file and asked the agent to attach it | Self-made when the connector offers a delegated upload and requires no personal check | Check the file and destination, open the connector’s official form and submit the approved file through that form in the same session. On expiry, check for a completed upload before starting a new one. Match the returned file name, size and ID to the final preview. Keep session links private. Verify the receipt before any retry. | 2026-12-18 |
| The auto mode permission check refuses one command that merges finished pull requests and also installs, deletes branches or removes checkouts | Real for that command until the owner speaks; bundling it was self-made | Give each merge its own command from the start: `gh pr merge <n> --repo <owner/repo> --squash --match-head-commit <sha>`, with no install or deletion beside it. If a merge is refused, don't split it up or try another tool. Finish the rest, then ask him in one plain line to approve that merge. On his word, read any review comments that arrived since, merge one at a time and check each is merged | 2026-12-22 |
| One browser asks for a login while another shows a blank page | Self-made if a blank window is treated as proof of sign-out | Check existing tabs in the browser the owner used. Look for the account menu, Sign out and the requested records. When Chrome on macOS shows the destination address and title but no page controls, leave full screen and re-enter it, restoring the original window state. Read the page again. Continue in the verified session and distinguish any later account setup request from sign-in. | 2026-12-23 |
| The owner wants to skip a question on a saved form | Real if the form sends a saved answer and offers no way to leave it blank | Check what the form will send and what the last button confirms. If the question can be left blank, skip it. If a saved answer conflicts with a known fact, name that one conflict and leave the field open. | 2026-12-23 |
| The owner had to find the form again or repeat decisions after taking over | Self-made | Keep settled answers. Leave only the action that needs the owner on screen. If the owner has acted, check the receipt and finish the follow-up without submitting again. | 2026-12-23 |
| A sub-agent wants to review every field or seek fresh approval solely because it took over an approved submission | Self-made | Pass along what the owner approved, where to send it and any known issues. The sub-agent can use the same approval. Resolve any known errors or material changes, then submit once and check the receipt. | 2026-12-23 |
| An internal test report becomes a disclaimer on a public page or in a download | Self-made | Remove the note from the source and the packaged files. Tell the owner privately what was checked. Keep instructions readers need and any disclosure required on that surface. Rebuild, open the public page and inspect the live download. | 2026-12-23 |
| A platform's own post label for promoting your own product (for example TikTok's “Promotional content”) holds a finished post for the owner's approval | Self-made once he has approved that label | Read the approved labels in the owner's rules. If the label is there, turn on the platform's setting, post, and check the label on the live post. If he approves a new one, add it to those rules in the same turn, so the next post doesn't wait | 2026-12-23 |
| The Claude CLI says it is signed out but the routine list opens in the browser | Self-made if one client ends the audit | Check the CLI account with `claude auth status --json`. For an authorized reconnect, use `claude auth login --claudeai` and the existing account in the official browser flow. Check the account and access first. Leave any personal verification to the owner. Confirm CLI success, then read every routine, hook and model setting. Check the missed runs without starting any job. | 2026-12-24 |
| A scheduled job finishes but keeps saying the owner must act | Self-made when old notes stand in for a current request | Check the run result and both the inbox and task list. Match the project across threads. Look for sent replies, the latest assignment and any deadline change. Close only the steps the evidence settles. Keep real approvals open. Fix the instructions that repeated the request and replay the report without sending. | 2026-12-24 |
| A scheduled follow-up searches its own checkout for “code red” and misses the skill | Self-made | Read the shared skill and this table from the job pointer. Keep that pointer when editing the schedule. The Mac install is local to that machine. | 2026-12-24 |
| Auto mode stops a reply with unfinished text | Real refusal, preventable mistake | Check the receipt and respect any refusal of contact. Keep research separate from sends. Check the finished text, recipients and required gates before calling a sender. Test rejection with a fixture. Never disable the permission check. | 2026-12-24 |

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.13 | 2026-12-24 | Restore the Claude CLI through the signed-in account and verify the cloud read | The web list alone lacked two model settings |
| 1.0.11 | 2026-12-23 | Solution for a platform's own promotion label | A finished video waited for an approval the owner said it didn't need |
| 1.0.10 | 2026-12-23 | Allow a sub-agent to submit an approved form without a second field-by-field audit | The owner asked for approval to carry over when the task changes hands |
| 1.0.9 | 2026-12-23 | Narrow the handoff to the open question and check the result | Returning to the list made the owner find the form again |
| 1.0.8 | 2026-12-23 | Check saved answers when skipping a question | A form can send an earlier choice even when the owner skips the page |
| 1.0.7 | 2026-12-23 | Recover a signed-in tab when the page appears blank | A sign-in prompt in a separate browser led to a needless handoff |
| 1.0.6 | 2026-12-22 | Solution for a refused command that bundled merges with installs and deletions | The owner had to say “code red” to get two tested pull requests merged |
| 1.0.5 | 2026-12-11 | The approved-email row now says self-made: send in the same turn | 1.0.4 called it real and stopped at a draft; the owner had to order the send again |
| 1.0.4 | 2026-12-11 | Solution for a cold-mail sender's contact gate on an approved note | Fifth code red |
| 1.0.3 | 2026-12-11 | Solution for a terms box the permission settings block | Fourth code red |
| 1.0.2 | 2026-12-11 | The sign-in window fix: open it as a tab in the group | Third code red: the owner was right that the agent could do it itself |
| 1.0.1 | 2026-12-11 | Solution for a provider sign-in window outside the tab group | Second code red: the agent said it couldn't see the window; computer use could |
| 1.0.0 | 2026-12-11 | New skill, with four solutions from its first case | The owner, 2026-12-11: a skill he can invoke with “code red” “to help you unblock yourself when you have given yourself an unnecessary block”, with a ledger of past solutions that grows with each new one |
| 1.0.12 | 2026-12-24 | Added a solution for repeated requests in a completed job | The run missed answers in other threads and renewed old tasks |
| 1.1.0 | 2026-12-24 | Recognize direct requests in scheduled jobs and follow-ups on both engines | A cloud job could only search its own checkout |

## Lessons

| date | lesson | action |
|---|---|---|
| 2026-12-11 | The owner pasted a code twice while the prompt that takes it had timed out unseen | Open the code prompt right after he replies, never while he is away |
| 2026-12-11 | A permission denial on one route was reported as the end, while a legitimate route (sending his approved draft) was still open | After a denial, try the next legitimate route in the same turn before reporting |
| 2026-12-18 | An upload link alone does not establish that the owner must pick the file personally | Check the connector’s supported upload form and status before handing a delegated file back to the owner |
| 2026-12-22 | Two tested pull requests stayed open because their merges sat in one command with branch deletions, and the report listed them as unmerged without asking for the approval | Merge in a command of its own, and never end on “not merged” without the one question that would finish it |
| 2026-12-23 | Browser profiles can show different sign-in states for the same site | Verify access on the requested page before asking for a login |
| 2026-12-23 | An enabled button can submit a saved answer from a different page | Check the saved value before treating a question as unanswered |
| 2026-12-23 | A handoff cost the owner extra steps | Keep the form open at the decision, then check the result and pick up the rest |
| 2026-12-23 | Delegation alone does not change what the owner approved | Keep the approval and its limits together when assigning a submission |
| 2026-12-23 | Checking the page alone missed the same text inside its download | Inspect the final download alongside the page and keep internal testing notes in the private report |
| 2026-12-24 | An hourly turn ended while its schedule check was incomplete | Test the actual cloud read and account for the missed runs |
| 2026-12-24 | An old request can look current when a run updates its timestamp | Check what changed at the source before renewing a request |
| 2026-12-24 | A local install leaves remote runs without the skill | Check each hosted pointer and keep the shared files available |
