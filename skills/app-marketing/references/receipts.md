# Keep the original submission evidence

**Keep enough evidence to settle the first attempt.** Use this for an invited editorial form, a directory form or an IndexNow notification
on either engine. Keep the shared gate and its normal ownership rules. Never make a second request for proof.

## Check the original object first

Read the gate and `marketing/submissions/<effect>.jsonl` in the private app-sites repo. Match the job, original
slot, effect, object, app ID or URL and exact host. Check the ledger for evidence from earlier runs and for
other names for this object. A held object stays on hold while other work continues.

For an existing hold, look for a matching reference, destination or provider decision. Check the inbox that
actually received the confirmation when authorized. A support address may belong to a partner. Do not switch
the published contact to get a copy. Use a changed feed, new mail, restored access, conflicting evidence or
a due retry to decide when to check again. Never treat an unrelated receipt, HTTP 200 on a form, a generic
response, an empty result, a timeout or a missing listing as the verdict.

## Stop work on an old attempt

The owner asked to end open-ended checks on 2026-12-21. Read the list from `marketing.mjs check`
even on a short pass. Compare it with the gate. A retired attempt keeps its original duplicate protection
and an unknown outcome. Skip the lookup, retry and repeated report. Never use it as a receipt or a win.
A different job, slot, scope, active owner or later evidence calls for review. On a new provider decision,
append the evidence. Only its owning job can settle delivery.

Use a final `retired` line only after reviewing a once-per-site directory attempt or an obsolete daily
edition. Keep the original identity, reason and digest of the previous lines. Set `acknowledged` to null
and `retry` to false. Use `decision` of `once-per-directory` or `superseded-edition`. Set `evidenceSha256`
to the SHA-256 of the exact prior bytes, including the last newline. Elapsed time alone proves nothing.
Never apply this to mail, payments or active work.

## Capture one new action

Confirm that the site offers a verifiable acknowledgment. For a new action, prepare the exact object and
the evidence path before `begin`. Include that path in the private gate note. Only a fresh `started` for
this job, effect and scope permits the original request. Use [the recorder](../scripts/submission-evidence.mjs)
around it. Pass the app-sites checkout as `root`, the gate result as `begin` and the actual identity as `info`.
Use `monitored`, `external` or `none` for the contact route. Keep addresses out of the record.

```js
import { captureSubmission } from './submission-evidence.mjs';
const info = { job, slot, effect, scope, host, endpoint, contact, object };
const evidence = await captureSubmission(root, begin, info, originalRequest);
```

For a form, register the response listener before the click, match the exact POST URL and method and
set `endpoint` to the expected pathname without a query and return its Playwright response from `originalRequest`. For IndexNow return the single POST's fetch response.
Use the API host as `host` and identify the notified site in `scope`. Keep the changed URLs and revision
in the private ledger. Never combine hosts or infer one host's result from another.

For an editorial form use `story-<outlet>-<app ID>` for the effect and `editorial.<outlet domain>` for the scope.
Check past contact across the desk before acting. Record the public app ID or canonical destination as `object`.
Append a redacted `decision` stage to the private receipt with `acknowledged: true` only for explicit confirmation.
If an overlay can appear, check the button is reachable right before the click. Observe the request as well as
the response, so a failed click can be distinguished from lost proof after a submission.

For a directory, `object` is the canonical app ID or destination. For IndexNow it is the notified host.
For a daily feed whose old edition was retired, verify that a later dated page is live and that the
current reading belongs to today in the publisher’s time zone. Use the verified feed and the original
day path from the record. Before `begin`, call `dailyEdition(feed, host, originalDay)` from the recorder.
Use its exact effect and scope across jobs and retries. Pass `{ ...edition, job, slot, editionFeed: feed }`
as the recorder input. Send only the URL list passed to the callback. A run date, new key or older
feed cannot establish a new edition. Never replay the old pair.

The recorder saves the HTTP status before parsing, then the format and any recognized reference.
For TapBook check the JSON `ok` and `ref` fields. For streamed form replies, read the action result
before discarding content. A clipped tail can retain only the surrounding page. For IndexNow keep the
origin response separate from any proxy connection acknowledgment.
Inspect `evidence.text` in memory. Keep a redacted provider decision in the private ledger immediately.
Write the checkpoint even on a timeout or malformed response. Preserve and push the evidence file with
the run's work. Never commit response bodies, headers, message text, form values or credentials.
The recorder refuses an existing file. After a proven rejection and an authorized gate retry, archive
the previous file under its original slot before a fresh attempt.

Only the owning job may settle the gate. Use `resolve` with proof of the exact effect. Use `retry` only
with provider proof of non-delivery or enforced idempotency. A changed URL set needs its own evidence.
