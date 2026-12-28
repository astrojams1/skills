# article-intake — ledger

The skill's own record. Append rows; never rewrite them. Each article review goes in the private reviews log at
`/Volumes/ssd/projects/article-intake/reviews.md`.

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-11-30 | New skill: reads an article the owner shares, lists every place it could land (skills in every repository, AGENTS.md files, Claude cloud routines, Claude Desktop tasks, Codex automations, projects), checks what we already run, decides apply, trial, note or skip, and makes the changes that pass. `scripts/inventory.sh` lists the Mac's surfaces. | The owner, 2026-11-30: when he passes an article, "see if it's worth applying the idea anywhere, and if it is, to go ahead and apply it." First case: Cloudflare's Search for Agents. |
| 1.1.0 | 2026-11-30 | A trial gets its count built first and names app-marketing's `experiments` as its home; a note carries an `Open question:` that the research run now reads; the inventory leaves out every file of a skills-repository discovery copy, references included | First test run on Cloudflare's Search for Agents |
| 1.1.1 | 2026-11-30 | `scripts/routines.py` prints one line per cloud routine from a saved `RemoteTrigger` list; every repository change goes through a worktree off `origin/main` | The list answer was 100 KB, and app-sites' main checkout was on a marketing run's branch |
| 1.2.0 | 2026-12-06 | Agent text audit: cut restated text (a list of other repositories' skill folders, the routines.py paging note, worktree steps from the shared AGENTS.md), merged duplicate gotchas, and fixed four pointers to renamed `/Volumes/ssd/AGENTS.md` sections | Prose that a script or the shared AGENTS.md already shows cost reading time, and the old section names no longer existed |
| 1.3.0 | 2026-12-09 | Harness anti-pattern audit: "A run" opens with the goal and what to weigh; discovery (reviews log, inventory, routines, merged PRs) is one step with its commands; the "say in one line what it is" scaffold becomes "name it from its own docs"; the separate Verify step folds into Apply as what done looks like, without a forced read-back; the report gains a Problems line | Anthropic's "Unhobbling agent harnesses" (2026-12-08): goal, reasons and completion criteria over a fixed ten-step script for judgment work; unattended work needs a place to report environment problems |
| 1.4.0 | 2026-12-28 | List every idea and where it fits. Ship or set up each worthwhile use. Check coverage, trial handoffs and rollout decisions. | The owner asked for the full value of each source after a review focused on a single tool. |

## Lessons

| date | lesson | action |
|---|---|---|
| 2026-11-30 | The first article was misread from its title as a search API we could call; Codex had already shipped our own version | Steps 1 and 4: name the product from its docs, and search merged PRs before planning |
| 2026-11-30 | The first test run found our endpoint uncounted, a note path no run read, and discovery copies in the mentions list | Count before trialling; `Open question:` read by marketing-research 1.4.0; inventory fix |
| 2026-12-28 | A win for one project left the rest of a list unaccounted for. | Compare the original list with results by place. Fill past gaps and keep questions open until a real test can run. |
