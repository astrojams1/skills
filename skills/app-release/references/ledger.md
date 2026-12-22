# Release ledger protocol

Every app keeps the same three records, plus one shared one. Paths come from `app-release.config.json`.

| Record | Path (config) | What it holds | How it changes |
|---|---|---|---|
| **Gate ledger** | `ledger.gates` (JSON) | Each gate's state, owner, evidence basis, result, evidence and next action, with an append-only history | Only through `ledger.mjs record` |
| **Gate view** | `ledger.view` (Markdown) | Generated from the JSON | `ledger.mjs render`; never by hand (`check` fails on an edited view) |
| **Run log** | `ledger.runs` (Markdown) | One dated entry per run, even one that changes nothing: request, builds with ids, commit and SHA-256, submissions, what was manual, cost, retries, lessons, and an issue/fix table reconciled with the `issue.*` gates | By hand, in the same pull request as the work |
| **Activity ledger** | `activityLog` (the owner's `events.jsonl`) | One event per record, across all skills | Appended by `ledger.mjs record` |

The skill's own [LEDGER.md](../ledger/LEDGER.md) holds sanitized summaries and lessons across apps. It is history,
never live state or permission for another app.

## Commands

```bash
node $S/ledger.mjs init --objective "Ship 1.0 free on both stores"     # once
node $S/ledger.mjs status                                             # unfinished gates, stale ones flagged
node $S/ledger.mjs record --gate apple.review --state waiting_provider --owner provider --basis observed \
  --summary "Submission s1 WAITING_FOR_REVIEW with build 12" --evidence "asc.mjs status" --next "asc.mjs status until Apple decides"
node $S/ledger.mjs validate | render | check | issues
```

An omitted `--owner`, `--basis` or `--next` keeps the gate's value; `--next ""` clears it.

## Gate semantics

| State | Meaning |
|---|---|
| todo / in_progress | Planned / under way; next action required |
| waiting_user | A specific owner fact, physical action, verification or approval is needed |
| waiting_provider | Apple or Google accepted a request and has not finished (processing, review) |
| waiting_verification | Done by someone, not yet read back or checked on the real target |
| uncertain | A mutation's outcome is unknown; read provider state before any retry |
| failed | The attempt failed; diagnosis and recovery recorded |
| done | Observed evidence proves the gate's stated result |
| not_applicable | A documented reason excludes the gate for this release |

`record` refuses a new gate without an owner, `done` without `--basis observed` and `--evidence`, and an unfinished
gate without `--next`, so a user's report stays `waiting_verification` until you read it back. Owners are `agent`,
`user` or `provider`; bases are `observed`, `user_reported` or `inferred`.

Use `waiting_user` only for a demonstrated human dependency, after checking the authorized alternatives. A failed
automation route belongs to the agent: record the attempt and the recovery, and keep independent gates moving. One
UI check that cannot run does not put every build, listing or release gate on the owner. Keep unavailable native QA
apart from prepared previews.

Release gate ids start with `scope`, `account`, `web`, `apple` or `google` and come first in the view; anything else
(`design.*`, `widget.*`, `ui.*`) is product verification. Common release gates:

`scope`, `web.deploy`, `web.smoke`, `apple.membership`, `apple.agreement`, `apple.tax`, `apple.bank`, `apple.dsa`,
`apple.app`, `apple.build`, `apple.native`, `apple.listing`, `apple.privacy`, `apple.upload`,
`apple.testflight`, `apple.device`, `apple.review`, `apple.release`, `google.identity`, `google.device`,
`google.phone`, `google.app`, `google.play-api`, `google.build`, `google.native`, `google.listing`,
`google.artwork`, `google.disclosures`, `google.closed-test`, `google.production-access`, `google.review`,
`google.release`. Use only the applicable ones; completing `apple.upload` cannot complete `apple.review`.

## Issue log and completion check

Every problem the run meets is an `issue.<stable-short-id>` gate in the same JSON. Reopen the same issue when it
recurs; its history keeps the earlier failure and fix.

1. **On discovery,** before retrying or changing approach, record the symptom, observed evidence, the affected
   operation and the next investigation. That includes unexpected tool failures, wrong assumptions, failed QA,
   provider errors and defects in this procedure. Keep secrets and signed URLs out.
2. **Update it** as diagnosis and recovery become known. The run log's table names the issue, symptom and root cause,
   the correction or alternatives tried, the verification and the final state.
3. **Fix agent-controlled issues before finishing.** A code defect gets a regression check that fails before the fix
   and passes after; rerun the failed workflow where you can. A setup or usage mistake: verify the corrected step.
   Shared fixes go in this skill, app fixes in the app. A proposed patch, an unrelated passing test or a follow-up is
   not recovery.
4. **Close** with `done`, observed evidence and a summary of the fix and its check. `not_applicable` is only for a
   shown false alarm, duplicate or superseded requirement, never to waive an unfixed issue.
5. **Reconcile** every unexpected failure in command, test and provider output with the issue entries, even when a
   later command succeeded. If none happened, the dated run log says **none observed**.
6. Run `validate`, `check` and `issues` before declaring completion; `issues` fails until every issue is closed with
   evidence and no release gate is left failed or uncertain.

A real outside dependency stays open with the alternatives tried, the exact dependency, who owns it and the next
readback. Keep independent work moving. `issues` stays nonzero and the run partial; never relabel the issue fixed or
make up an owner task. Finishing the release and publishing a skill fix are separate outcomes.

## Rejection recovery and prevention

Every rejection or information request follows this loop, even when the fix is only review information or an
attachment.

1. **Keep the record.** Save the reviewer's message, guideline, submission and build, and the requested next steps,
   apart from your diagnosis. A rejected state alone does not show the cause; if the message cannot be read, record
   that and keep gathering evidence.
2. **Find the cause** from the message and the observed app, metadata or evidence, and record cause, fix and
   verification in the issue/fix table. Answer every requested item; tell an incomplete review package apart from an
   app bug.
3. **Fix and verify** the app or its review package against the submitted build, not a later source. For an
   information request such as Guideline 2.1, check purpose, audience, value, setup and access, external services,
   regional behavior and any authorization papers. If Apple asks for a reply and Notes, save and read back both. Never
   infer legal facts or credentials the owner must supply. Device recordings follow [review
   evidence](review-evidence.md#device-recordings).
4. **Prevent it in the shared source before closing.** Name the earlier check that missed it and add the smallest
   reusable prevention: guidance, a preflight, an app-type checklist or a regression test. Turn a one-app request into
   a conditional check, not a new store rule for every app; keep an app's contacts, commercial choices and artifacts
   in its own records. Verify the prevention catches the original failure and that the corrected evidence passes it
   ([maintaining](maintaining.md)).
5. **Record the lesson** in the skill ledger, and link the shared change and its status (`skill.app-release`) from
   the app's issue and run records. Before later submissions, reread those lessons against the current app and store
   rules.

Once the app fix and every required piece of evidence are verified, mark the rejected items resolved and resubmit;
an unmerged skill fix does not block it. A reply, attachment, saved Notes, passing check or skill PR is not a
resubmission. Verify provider states yourself: the app fix, the prevention, the skill's adoption, acceptance, approval
and release stay separate. If the app's fix or evidence is still missing, the issue stays open with the exact
dependency.

## Discipline

- Record each consequential attempt and result before waiting, asking, changing direction or ending a turn. Keep
  attempted, accepted, processing, verified, rejected and superseded apart.
- A provider acknowledgment proves receipt, not completion. Read provider state before rerunning a mutation whose
  outcome is unknown.
- Each active gate has an owner, evidence, a last-observed time and an exact next action. For a gate `status` flags as
  stale, read the provider back and record it, or close the gate.
- Builds carry number or version code, commit, dirty flag, toolchain and SHA-256 (the scripts' `summary.json`). Keep
  superseded and cancelled build ids so nobody uploads them later.
- Record scope decisions (price, territories) and the owner's authorizations with references to his words. A ledger
  records past authority; it never grants new authority.
- Unknown token, cost or time metrics are `null`, never estimates.

## Before committing

Inspect every change for private addresses, phone numbers, bank or tax identifiers, identity documents, keys, tokens,
cookies and signed download URLs. Public identifiers (app, build and submission ids) are fine. The ledger tool is not
a secret scanner.

## Handoff

Before ending a session, record current build and submission ids, paths tried, exact blockers and owner instructions,
what can run independently, and the first readback needed on resume. Update the app's records first, then the skill
ledger when the skills repository is writable; never block a release to sync the skill.
