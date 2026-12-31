# Use the working tab

Check what the job still needs. Use the API or a saved result while it answers that question.
On a handoff, pass on what you checked, the saved proof and the next missing fact. Check an
uncertain write at the destination before trying it again. Keep the job's claim and action gates.

## Public reads

For a plain public GET, use `file=$(python3.12 "$R/public_read.py" "$url")` from the export.
It returns a local file. Read the text and form fields there. Count all sitemap entries from the same copy.
Keep each result when checking a list of pages. Pass the file to helpers. Use `--refresh` after a change.
Keep credentials and private links out. Use the original client for signed requests, headers, writes and live checks.

## In Chrome

Keep one connection for the work. Use a tab the run opened. Check the account, item and current
page before an edit. Read the page, inspect controls, edit and check the result there. Wait for
the field you need. A slow page, a new script or a different reading tool is no reason to load it
again. If access fails, check the sign-in or permission once for that account. Keep other work moving.

Use native browser tools when present. If using the Claude in Chrome command on the Mac, keep
this Python session open in one terminal with input enabled. Run it from the private export.

```sh
python3 -i "$R/browser.py" "$RUN_ID"
```

- `tab = browser.page(url)` gets the same tab on a second call. Save the first useful result.
  For example, `tree = text(browser.use(tab, "read_page", max_chars=95000))`.
- `browser.use(tab, "computer", action="left_click", ref=ref)` acts on a checked tab. Read the
  new state there. Call `browser.verify_save(tab)` only for an uncertain save that needs a reload.
- If a click moved the tab, check `browser.context()` locally. Use `browser.follow(tab, expected_url)`
  for the exact new page on the same site. Use `browser.page(url, recover=True)` only
  after loss of the working tab or a change that makes the saved result stale. Check the account
  again after a switch. Never copy a session or type a password.
- After you see a form save, call `browser.saved(tab)`. Mark a handoff or takeover with
  `browser.keep(tab)`. Call `browser.close()` after proof. It returns counts, checks for surviving
  tabs and skips protected work. Exit also tries cleanup. Keep the export for both stages.

## Finish the browser work

Follow [scheduled cleanup](../../../docs/web-access.md#clean-up-after-a-scheduled-run) for every route,
including native Chrome and Safari, helpers and carried work. Keep a tab across stages only for
ongoing work in this pass. Verify cleanup at the last use or on failure. Record the counts in
the shared activity ledger under `app-marketing-mac` or the Codex worker key. Keep them separate
from the page loads below. A change of page needs a fresh ownership check before closing.

## At each Mac stage end

Count native browser results from the current run's `start` through its close, including its helpers.
Count each successful load, including preview starts and each navigation inside a batch.
Count each read or edit on a working tab as reuse. Count a batch with such steps once for reuse.
Skip waits, tab lists and cleanup. Check failed calls against the returned actions before counting them.
Log the core counts with the core `end` before any carried job. Start the Shorts count from
zero at its own `start`, even if it uses a tab opened in core. Credit a read of that tab in Shorts as
reuse. A refused batch contributes only the actions its result confirms.
Use the exported `marketing.mjs log`. It adds the bridge counts from the trace. Submit the
counts from tools outside that bridge as `"browser":{"open":2,"reuse":4,"verify":1,"recovery":0,"waste":0}`.
Count first loads, uses of an existing tab for another step, uncertain save checks that needed a
reload, fresh loads after lost or changed state, and needless loads, in that order. With no browser
use, set `"browser":"none"`. For checks, recoveries or a separate bridge, name the reason in
`browser_reason`. Keep page contents, URLs and account details out.

In the Mac export, the logger checks Claude’s own calls against the stage times and fills in the counts.
Use the claimed `slot` and `runner` on every record. Check `carried_browser` on the next end against
the jobs that ran between stages. A `native_review` means the trace needs a check. Inspect failed
calls and repeats before closing the slot. Keep uncertain results open. Never load a page for proof.

Even on success, log wasted loads as a `finding` with `problem` set to `browser-reopens`.
Fix the caller, replay the case, and use [the closing rule](../SKILL.md#repeating-problems).
Check the next matching live pass. The weekly audit compares both stages and both engines.
