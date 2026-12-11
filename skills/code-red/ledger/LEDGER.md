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
| A site's “Continue with Google” (or another provider) opens a sign-in window outside the Chrome tab group | Self-made to say you can't see it; real that you can't click it: computer use grants a browser at the view-only “read” tier | Request computer-use access to Google Chrome (view-only), list its windows and screenshot the new small one. Tell the owner the exact account or button on screen, and check the original tab once he has clicked | 2026-12-11 |

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.1 | 2026-12-11 | Solution for a provider sign-in window outside the tab group | Second code red: the agent said it couldn't see the window; computer use could |
| 1.0.0 | 2026-12-11 | New skill, with four solutions from its first case | The owner, 2026-12-11: a skill he can invoke with “code red” “to help you unblock yourself when you have given yourself an unnecessary block”, with a ledger of past solutions that grows with each new one |

## Lessons

| date | lesson | action |
|---|---|---|
| 2026-12-11 | The owner pasted a code twice while the prompt that takes it had timed out unseen | Open the code prompt right after he replies, never while he is away |
