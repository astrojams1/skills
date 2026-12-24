# vegas-microworks-marketing: ledger

Append versions and lessons here. The shared activity ledger holds the record of each run.

## Versions

| Version | Date | Change | Why |
|---|---|---|---|
| 1.0.0 | 2026-11-10 | Move Node and worktree setup into the skill. Keep the marketing playbook in the site repo. | Keep the Mac task prompt to a pointer. |
| 1.1.0 | 2026-11-11 | Point to the cloud outreach routine; the Mac pass no longer builds waves. | Outreach runs in the cloud so it doesn't depend on the Mac. |

- 1.2.0 (2026-11-12): No gambling imagery in any Vegas Microworks material. The owner's standing rule was not written in this skill, and a slot-machine YouTube Short was made and scheduled; it was taken down before going live.
- 1.3.0 (2026-11-12): The owner's autonomy rule is quoted in Authority. The stored prompt now fetches and reads this skill from `origin/main`, not the stale side checkout. Gotchas record why the weekly run never started: no permission mode on the task, so its first read waited on a prompt. The site repo's playbooks now set prices, target named bills, refuse gambling words, add an opt-out to every email and measure visits per approach (astrojams1/vegas-microworks#13).
- 1.3.1 (2026-11-12): Gotcha: a `run_scheduled_task` test run inherits the launching session's permission mode, so it can't prove the cron run starts without a prompt.
- 1.4.0 (2026-11-12): The app-marketing Mac pass starts the weekly pass, on a Wednesday or when the last completed weekly pass (`vmw-weekly-` run id) is more than 7 days old. The `vegas-microworks-marketing` Mac task is paused and replaced. It ran in the default permission mode and stalled on its first prompt, and only the owner can set a task's mode, so the pass moved into `app-marketing-mac`, which runs in Auto mode.
- 1.5.0 (2026-11-13): When the Mac pass carries the weekly pass, it starts no Short makers: it lists due Shorts for the pass's Shorts stage, which makes them one at a time, and it never hands back while a helper runs (James, 2026-11-12: at most three subagents on the Mac). On 2026-11-13 three makers ran at once beside the LOB maker, each with a three-reviewer panel. (1.5.1 corrects 1.5.0's note: the fourth Short was not lost; its maker was still working after 15:00Z.)
- 1.5.1 (2026-11-13): Corrects 1.5.0: drops "never hand back while a helper runs", which rested on a wrong read that the fourth Short was lost.
- Run 2026-11-12 (first full weekly pass): shipped four tools and three guides (the whole ideas list) and scheduled eight Shorts, one per tool or guide. Lessons: a fresh worktree needs `npm ci` before `npm test`; Nevada and county licensing sites refuse automated fetches, so check facts in the browser or against the statute at leg.state.nv.us; give each parallel Shorts builder its own look and loop folder up front; never a dark green or gold palette for this brand; an episode's `music` must be a string for `shorts.mjs record`. The site playbook carries the first and the palette rule.
- Run 2026-11-13 (vmw-weekly-20261113T142500Z, carried by the Mac pass): shipped Software by name (`/software/`, 29 product pages, EXP-003, verdict 2026-11-27) and four Shorts, all public and in the registry (checked by oEmbed 200 and the registry: haDp126Hdm4, IvOaPeEKNEw, E5r2pKFvmiI, YtWu8xoQ6rE). Fixed in the site playbook: step 8 still said to schedule Shorts into 5 PM slots; step 0 needs `prospects.mjs fetch` in a fresh worktree; the Analytics API has no rows for about two days after posting, so read the watch page's view count. The Neon connector failed from about 13:36 to after 15:00 UTC; the run finished the rest and did the Neon steps when it came back. `shorts.mjs phrase vegas-microworks` prints an App Store end card, which would be false for a business with no app; the makers ended on the page address instead.

- 1.6.0 (2026-12-06): Agent text audit: cut restated text (when the Mac pass starts this pass, the cloud outreach routine's details, the autonomy quote, history of the paused task) and the Gotchas, which were history. The gambling rule, the paused task's bold lead and stored prompt, and "A run" stay.
- 1.7.0 (2026-12-09): Harness anti-pattern audit: step 3's bare "Verify" now points at the playbook's own checks ("Each weekly run", step 3 Check) and says where the outcome is logged. Why: Anthropic's "Unhobbling agent harnesses" (2026-12-08): a generic verify step that names no check is a ritual; the playbook already holds the specific checks. Step 3 now commits and pushes all work, unfinished too, before removing the worktree, as `/Volumes/ssd/AGENTS.md` "Storage" requires; "push anything worth keeping" could discard work.
- 1.7.1 (2026-12-12) Recover setup from the failed step. A failed fetch need not lose the week.

## 1.8.0 · 2026-12-19

Hand one customer story to the Mac pass per due episode (James, 2026-12-19).

## 1.9.0 · 2026-12-20

Keep both voice checks on weekly Shorts and retries. James flagged clipped lines and rushed speech in One More Book.

## 1.9.1 · 2026-12-24

Read the brief from the Mac export. The last run downloaded one file three times to read separate sections.
