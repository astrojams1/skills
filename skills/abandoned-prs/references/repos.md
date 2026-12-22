# Repository notes

What earlier runs learned. The repository's own `AGENTS.md` wins if they differ.

## astrojams1/space-worms-2

- Merge directly with a merge commit. GitHub auto-merge is not used.
- The `merge-when-green` label starts the full Verify suite. Ordinary PR checks are
  not enough. Each full run costs CI time, so don't start one for a PR you may close.
- It merges only what measures better. A rig or latency change without a measured
  gain waits or closes.
- A cost raise needs the owner's explicit approval, even when the PR is ready.
- Merges to `main` start Deploy CF Production by themselves. Check how it ended.
- `local-skills/*/LEDGER.md` rows conflict often. Renumber the incoming row.
- Staging and load-test PRs are marked never-merge and stay open.

## astrojams1/skills

- The only PR check is a Vercel preview. Run `bin/test` locally on the merged result.
- Bump a changed skill's `metadata.version`.
- A public repository: check that a PR carries no personal data before merging.

## astrojams1/cleanstreets

- Skill versions in `.claude/skills/` move forward when a PR is brought up to date.

## astrojams1/datacenter

- Work merges into `codex/datacenter-foundation`, the branch of the standing draft #1, not `main`.
- Every PR needs matched before and after captures. Verify takes 20 to 60 minutes.

## astrojams1/games

- The only check is a Vercel build. Run `pnpm test` and play the game at phone size.

## astrojams1/metrics

- Files in `api/` need `.js` on relative imports. A preview shares the production database.

## astrojams1/robo-auto

- Some branch names start paid runs when pushed. Read `tools/vercel-build.cjs` before naming or pushing one.
