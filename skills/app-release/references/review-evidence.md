# Review evidence and reply-only requests

**Follow the current message's requested next step.** A rejection does not always call for a new build or submission:
when Apple asks for a reply, use its [review reply process](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/reply-to-app-review-messages/).
These checks serve that request; they add no gate to unrelated apps.

## Read the whole request

- Match the team, app, submission, version and attached build before preparing answers.
- Expand each new message. If the accessibility text stops mid-sentence or skips a numbered question, read the
  rendered message in screenshots, scrolled to its end. A message the owner pasted is enough to prepare the answer
  when correspondence cannot be reached.
- Keep the guideline, every question, attachments and the requested action in the app's records.
- Keep three things apart: what Apple says, what the evidence proves, and what is still unknown. A reason you infer is
  a recommendation, not a reviewer's instruction.
- Reread every later message. A new guideline cited does not clear an earlier one.
- When Apple asks for both Notes and a reply, put the full answer and its evidence in **both**. Saving Notes does not
  send a reply.

## Originality and template questions

For a 4.3/4.2.6 request ([guidelines](https://developer.apple.com/app-store/review/guidelines/#design)), answer the
actual questions in order. The nine-part request has covered:

| Question | Evidence to prepare |
|---|---|
| Purpose and problem | The real workflow in your own words, beyond the marketing description. |
| Intended users | The specific audience and its task. |
| Unmet need | Concrete differences and limits; never claim no competing app exists without evidence. |
| Beta testing and changes | Real feedback and the fixes in the submitted build. Keep simulator QA, owner use and external beta feedback apart. |
| Standalone product or suite | Its scope against the team's other apps (`GET /v1/apps`). |
| Consolidation | Whether another app could contain it, and why it has its own purpose. |
| Shared code or assets on the account | Source and resources compared; name shared components and their role. |
| Shared third-party code or content | Frameworks, libraries and content sources, and the app's own work. |
| Content provider and submitting account | Who provided the concept, content and brand, and who submits it. Never infer ownership from a repository name. |

Check answers against the **submitted build's source and kept QA records**; later features prove nothing about that
build. State gaps honestly. Never invent beta testers, endorsements, exclusive features, rights or client facts: ask
the owner for facts only he has. Describe generated media and development tools accurately; using them does not make
an app a template.

If Apple says to reply without resubmitting, send the complete, evidenced reply through the authorized session and
read it back. Keep the version and issue open while Apple considers it. A sent reply is not a submission, approval or
release. If a requested fact is missing, send the rest and record that exact dependency.

## A rejection repeats after a fix

Read the new message and its attachments before extending the old diagnosis. A prior fix, a passing fixture test or a
new build does not prove the reviewer took the same path. Recheck the exact build, saved Notes and every app or
embedded-web flow the complaint touches; for a changed third-party page, keep its date and what it showed. Never
present a suspected cause as Apple's finding.

A repeated request does not show that an earlier video was missing or outdated. Open the thread and its attachment,
compare its hash with the kept evidence, and read back the saved Notes before asking the owner to redo anything.

If the message gives no reproducible path and the cause is still unknown, reply with the verified behavior and ask
Apple for the screen, steps or screenshot needed. Keep the issue open. Don't create unrelated purchases, claim an
earlier guideline is cleared, or resubmit the same package blindly.

## Device recordings

A request for a physical-device recording on the latest OS needs that actual evidence: it starts on the Home Screen,
launches the app, and shows every feature and the in-app privacy policy and contact.

- Check the current OS release and the device's OS on the recording date (last-seen device metadata is not enough),
  confirm the submitted build, keep the recording unaltered and check the reviewer can open it.
- A video of an earlier build cannot prove a new flow. Reuse the owner's existing recordings and feedback without
  reopening an approval he already gave for that exact build.
- Inspect a new recording before sending it and record only what it visibly shows; claim no OS or build it does not
  show.
- Simulator captures, a written phone check and local purchase tests do not satisfy a physical-device request, and
  device pairing alone is not testing. Leave missing evidence open and keep preparing the rest; never send a partial
  package as complete. Ask only for the missing evidence, never for mirroring or a particular transport ("Never
  require mirroring" in [SKILL.md](../SKILL.md#rules)).

## Minimum functionality

For Guideline 4.2 ([minimum functionality](https://developer.apple.com/app-store/review/guidelines/#minimum-functionality)),
check the app's value with no account and no cached content, then record the weakness and the correction. A demo with
sample numbers shows only presentation.

- Do a real task from a fresh install: enter or fetch inputs, act, save the result, relaunch and find it again. Check
  the offline or unavailable-service path where the task supports it.
- Keep a promised account-free feature usable without sign-in, with an entry point a new user can find.
- Label sample inputs, charts and saved examples. Keep estimates apart from real account data.
- Test calculation and storage boundaries: expired data, zero values, incomplete setup.
- Keep native evidence and exact review steps for the corrected build. Simulator evidence is valid here unless Apple
  asks for a physical-device recording.
- A live-data check must fail when the session or result it needs is missing; a skipped or print-only check proves
  nothing.

Read the latest message again before resubmitting.
