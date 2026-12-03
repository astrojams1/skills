# Skills Repository

This repository contains reusable AI agent skills that can be applied across projects.

## Repository Structure

Edit the source in `skills/<name>/`. Refresh the discovery copies for Codex and Claude Code with `./bin/manage.sh link`. See the [repository layout](docs/skill-catalog.md#repository-structure) to locate tools and supporting files.

Use the [web access guide](docs/web-access.md) for targeted search on a known site, incomplete or blocked pages, and submissions without a clear receipt.

## Writing Good Skills

Write and rework every skill with [`skills/skill-writing/SKILL.md`](skills/skill-writing/SKILL.md). It holds the
standard shape, the run rules block every scheduled skill carries, and the plain-words rules (an 8th grader should
follow each sentence). `python3 skills/skill-writing/scripts/readability.py skills/*/SKILL.md` grades them, and
`tests/test_readability.py` fails any `SKILL.md` over grade 9 (James, 2026-11-10).

- **The description is for the model.** Say what the skill does, then "Use when…" with the words a person would type.
- **Write gotchas.** They are the highest-signal part. Add one each time a run trips on something.
- **Use the folder.** Detail goes in `references/`, code in `scripts/`, templates and data in `assets/`.
- **Start small and grow.** Most good skills began as a few lines and one gotcha.

For a skill or scheduled task that repeats work, use the [authoring guide for repeat runs](skills/skill-writing/references/repeated-work.md) to choose a cheap first check, a retry condition and proof of completion.

## The Marketing System Map

[`docs/marketing-system.md`](docs/marketing-system.md) maps all marketing: every business, skill, scheduled run,
engine (Claude and Codex), coordination group, register and sender, plus a dated log of changes. Read it before you
change any part of marketing, and update it in the same PR (James, 2026-11-26: "anytime that we make a change to our
marketing system ... it updates the map"). That includes changes made from another repository, by either engine, and
by scheduled runs that improve skills. `python3 tests/test_marketing_map.py` checks it.

## Signatures and facts (shared rules, James 2026-11-30)

- **Anything that needs James's signature goes through Autograph**, never a "blocked on James" or "for James" line, an emailed PDF or another e-sign service. Fill the whole document as an unsigned PDF, then create a request: read <https://autograph-astrojams.vercel.app/skill.md>; the Bearer key is `AUTOGRAPH_AGENT_KEY` or `op://API Tokens/Autograph agent key/credential`; on the Mac, `/Volumes/ssd/code/autograph/scripts/autograph.mjs` (workflow: `/Volumes/ssd/code/autograph/docs/agent-workflow.md`). Put `Sign: [title](link)` in the chat or run report; the link goes nowhere else, and ledgers carry only the request ID. Later runs check the request by ID, download the signed PDF and finish the job themselves.
- **Facts are on file, not dug up.** Read `docs/facts.md` before searching mail, Drive or old documents. Any fact a run has to search for (legal name, EIN, address, tax classification, account IDs, prices, form answers, who someone is) goes into `docs/facts.md` in the same run, with its source and date. Secrets go in 1Password, never there.

In this repository, `docs/facts.md` holds the facts shared across the businesses (owner, teams, websites, sending addresses). Each business repository keeps its own `docs/facts.md` and its own copy of this block, because a cloud run reads only its own repository. Every skill here that may meet a signature follows this block, and the run rules below never count a signature as an owner-only step.

## Skills Run by Routines

Every scheduled skill carries the short run rules block from `skills/skill-writing/SKILL.md`, word for word. The rules below are the full form.

- **A routine's prompt never restates its skill.** The prompt of a routine or scheduled task says only what the skill can't know: which skill to run, where the repository is checked out, that the run is unattended, how to load tools in that environment, and the final message format when a notification shows it. Every step, rule and limit lives in the skill (or the file it points to), so the two can't drift apart. When a prompt seems to need more, move that text into the skill (James, 2026-11-08).
- **A scheduled run clears its known work.** Each run works through every open item it can safely do together (every backlog idea, every app pending release, every due thread), not one item a run. Skip only what is blocked, with the reason, so no backlog builds up between runs, above all for skills that run rarely (James, 2026-11-08).
- **A run fixes what it finds.** Every issue a scheduled run sees, inside or outside the item it was working on (a wrong fact on a site, a broken link, a failing check, a stale prompt, a script bug), is fixed in that run, shipped and verified. Logging it, noting it or "leaving it alone" is not a fix. Only a step that truly needs James (a payment, a sign-in, an approval; never a signature, which goes to him through Autograph as "Signatures and facts" says), a store submission or review gate, an outside rule that forbids the act today, or an outside service that is down after another way was tried may stay open, and the run's summary names each with what unblocks it. A skill's ledger should refuse an open item without its blocker, as `app-marketing`'s does (James, 2026-11-10).
- **Owner-only means four things (James, 2026-12-03: "you can do them yourself").** Only typing his password, approving a two-factor prompt, paying, or signing (through Autograph) is his. Everything else is the run's: checking an app or site in his signed-in browser on the Mac, reading a value a signed-in page shows, sending an email he has asked for from his Gmail on the Mac, and every judgement call a skill owns. When a signed-in session has expired, the step waits for a run that finds it signed in again; it is never handed to him as a task. `marketing.mjs log` refuses a standing problem line whose owner step is none of the four.
- **No pull request ever waits on James to merge (James, 2026-12-03).** A run merges its own PRs once checks pass. If its session has no merge tool or the merge is refused, it leaves the PR open with checks green, says so plainly, and the next run that can merge does it (the Mac pass, or the weekly `abandoned-prs` job). It never reports a merge as James's step, in a push, a summary or a `left_open` line.
- **A throttle is a cap, wherever it lives.** A limit on how much a run does is a cap whether it sits in `SKILL.md`, a reference ("one good guide a week per app"), a script default (`windowDays`) or a data file (`repeat_days` over 1). Pacing never holds finished work back: a Short goes public the moment it passes review, never at a later `publishAt` (James, 2026-11-12). A cap stays only with a reason James gave or a rule a third party sets (Hacker News's limits), written in `cap-allowlist.txt`. `python3 bin/check_caps.py . skills` fails on any other, and `tests/test_no_hidden_caps.py` runs it; consumer repos with a skill-improver run the same check (James, 2026-11-10).
- **Every scheduled task is listed below, with where its prompt lives.** Cloud routines show up in the routine list; tasks on James's Mac (Cowork or Codex) don't, so an audit that reads only the routine list misses them, as the 2026-11-08 audit missed `app-marketing-mac`. Each Mac task's stored prompt is a pointer, written in its skill, and a skill that finds a stale prompt follows itself and reports the stale words. When a prompt must change, use its stored task file where available. For a task that can only be edited by the owner, give James the exact pointer to paste.
- **Done means seen in a run.** A change to how a scheduled skill paces or caps its work is done when the next run's ledger shows the new behaviour, not when the PR merges.

| Mac scheduled task | When | Stored prompt (pointer) |
|---|---|---|
| `app-marketing-mac` | Daily, about 05:35 Pacific | `skills/app-marketing/references/mac-pass.md`, "Start the Mac task", read from the main checkout `/Volumes/ssd/code/skills` (since 2026-11-12; each run fast-forwards it). Runs in Auto permission mode. After its core stage ships it carries the Show HN post and the Vegas Microworks weekly pass ("Other Mac jobs this task carries"), then makes Shorts last, as their own logged stage |
| `app-marketing-show-hn` | Paused; `app-marketing-mac` carries it on a booked weekday (2026-11-12) | `skills/app-marketing/references/hacker-news.md`, "Start the Show HN task", which now stops at once |
| `abandoned-prs-weekly` | Weekly | `skills/abandoned-prs/SKILL.md`, "Start the weekly task", read from the main checkout `/Volumes/ssd/code/skills` (since 2026-11-12) |
| `uncommitted-work-weekly` | Weekly | `skills/uncommitted-work/SKILL.md`, "Start the weekly task", read from the main checkout `/Volumes/ssd/code/skills` (since 2026-11-12) |
| `app-store-review-submissions-daily` | Daily 09:05 Pacific | `skills/app-release/references/daily-review-run.md`, "Start the daily task", read from the main checkout `/Volumes/ssd/code/skills` (since 2026-11-12) |
| `vegas-microworks-marketing` | Paused; `app-marketing-mac` carries it on Wednesdays, or when the last completed weekly pass is over 7 days old (2026-11-12) | `skills/vegas-microworks-marketing/SKILL.md`, "The old weekly task is paused" (it ran in the default permission mode and stalled on its first prompt) |
| Cloud routine "Marketing research (weekly)" | Mondays 03:17 Pacific | `skills/marketing-research/SKILL.md`, "A run" (Claude only; it takes no outward action, so it has no Codex gate) |
| Cloud routine "Vegas Microworks outreach (daily)" | Weekdays 04:55, 12:55 and 16:55 Pacific | `astrojams1/vegas-microworks` `docs/outreach.md`, "Each daily run" |
| `mac-memory-maintenance` | Daily 03:00 Pacific | Codex invokes `$mac-memory-maintenance` through its installed symlink |
| `money-coaching-lead-gen` | Paused; the cloud routine "Money coaching lead gen (daily)" replaced it | `astrojams1/money-coaching` `skills/lead-gen/SKILL.md`, "The Mac task's prompt" |

Every Mac task pointer above reads the main checkout `/Volumes/ssd/code/skills`, and each start section exports
`origin/main`. The maintenance symlink still uses `/Volumes/ssd/code/skills-mac-maintenance`; keep that checkout
available while the symlink points to it.

## Available Skills

Use the [skill catalog](docs/skill-catalog.md#available-skills) to choose or install a skill. It includes [internal skills](docs/skill-catalog.md#internal-skills) and [skill categories](docs/skill-catalog.md#skill-categories) for planning new ones.

## Rules

1. **AGENTS.md is the only agent instructions file.** Claude Code and Codex both read `AGENTS.md` (Claude Code reads it when no `CLAUDE.md` exists). Never create `CLAUDE.md`, in this repo or in consumer repos. Run `tests/test-identity.sh` to verify.
2. **Skills follow the Agent Skills spec.** Each skill is a directory under `skills/` containing a `SKILL.md` with valid YAML frontmatter. Run `tests/test_skills_spec.py` to verify. Read the [Agent Skills specification](https://agentskills.io/specification) before creating or changing a skill.
3. **Skills are self-contained.** Each skill must contain all instructions needed to apply it to a project, with no external dependencies on other skill files.
4. **Keep skills actionable.** Write skills as step-by-step instructions an AI agent can follow, not as abstract documentation.
5. **Use progressive disclosure.** Keep `SKILL.md` concise (< 500 lines). Move detailed reference material (full HTML patterns, verbose CSS) into `references/` files that agents load on demand.
6. **SKILL.md summarizes; references/ implements.** `SKILL.md` should state *what* and *why* — principles, token definitions, component names, brief behavioral summaries, and pointers to `references/`. It should NOT contain full implementation examples (exact class strings, HTML snippets, code blocks) when those already exist in `references/` files. If a concept needs a code example, put the example in `references/` and add a one-line summary + link in `SKILL.md`.
7. **Dependent skills reference, never duplicate.** When one skill depends on another (e.g., a migration prompt depends on the design system skill), it must reference the source skill's sections by name rather than re-specifying the same information. Migration-specific additions (translation mappings, workflow phases, constraints) are fine; re-stating the source skill's class strings, property values, or patterns is not.
8. **Zero failing tests.** All tests must pass before committing. No exceptions — even pre-existing failures must be fixed, not ignored. Run `bash tests/test-manage.sh`, `bash tests/test-identity.sh`, `python3 tests/test_skills_spec.py`, `python3 tests/test_no_hidden_caps.py`, `python3 tests/test_readability.py`, `python3 tests/test_discovery_copies.py`, `python3 tests/test_youtube_shorts_fit.py`, `node --test tests/app-release/*.test.mjs`, `node --test tests/ouro-website/*.test.mjs`, `node --test tests/astrojams-website/*.test.mjs` and `node --test tests/youtube-shorts/*.test.mjs` (Node 22) to verify.

## Workflow Orchestration

### 1. Plan Mode Default

- Enter plan mode for ANY non-trivial task (3+ steps or architectural decisions)
- If something goes sideways, STOP and re-plan immediately — don't keep pushing
- Use plan mode for verification steps, not just building
- Write detailed specs upfront to reduce ambiguity

### 2. Subagent Strategy

- Use subagents liberally to keep main context window clean
- Offload research, exploration, and parallel analysis to subagents
- For complex problems, throw more compute at it via subagents
- One task per subagent for focused execution

### 3. Self-Improvement Loop

- After ANY correction from the user: update `tasks/lessons.md` with the pattern
- Write rules for yourself that prevent the same mistake
- Ruthlessly iterate on these lessons until mistake rate drops
- Review lessons at session start for relevant project context

### 4. Verification Before Done

- Never mark a task complete without proving it works
- Diff behavior between main and your changes when relevant
- Ask yourself: "Would a staff engineer approve this?"
- Run tests, check logs, demonstrate correctness

### 5. Demand Elegance (Balanced)

- For non-trivial changes: pause and ask "is there a more elegant way?"
- If a fix feels hacky: "Knowing everything I know now, implement the elegant solution"
- Skip this for simple, obvious fixes — don't over-engineer
- Challenge your own work before presenting it

### 6. Autonomous Bug Fixing

- When given a bug report: just fix it. Don't ask for hand-holding
- Point at logs, errors, failing tests — then resolve them
- Zero context switching required from the user
- Go fix failing CI tests without being told how
- **Fix what you find.** If you encounter type errors, lint warnings, or failing tests during any task — fix them. Never dismiss issues as "pre-existing" or "not caused by my changes." Leave the codebase better than you found it
- When you see errors like missing module declarations or type mismatches in test files, resolve them (install types, add declarations, fix imports) — don't just report them

## Task Management

1. **Plan First**: Write plan to `tasks/todo.md` with checkable items
2. **Verify Plan**: Check in before starting implementation
3. **Track Progress**: Mark items complete as you go
4. **Explain Changes**: High-level summary at each step
5. **Document Results**: Add review section to `tasks/todo.md`
6. **Capture Lessons**: Update `tasks/lessons.md` after corrections

## Core Principles

- **Simplicity First**: Make every change as simple as possible. Impact minimal code.
- **No Laziness**: Find root causes. No temporary fixes. Senior developer standards.
- **Minimal Impact**: Changes should only touch what's necessary. Avoid introducing bugs.
