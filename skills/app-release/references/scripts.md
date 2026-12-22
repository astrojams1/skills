# Scripts

The scripts are in this skill's `scripts/` (Node 22, no dependencies; `app-preview.swift` runs with `swift`). Run
them from the app repository, where they find its configuration, with `S=skills/skills/app-release/scripts` (or
`vendor/skills/...` where the repository's own `skills/` folder is taken).

Each script prints its commands when run with `--help` (`ledger.mjs` once the app's ledger exists; [ledger](ledger.md)
lists its commands). `asc.mjs` and `review-sweep.mjs` print only command names; the step that uses a command
describes it ([iOS](ios.md), [the daily review run](daily-review-run.md), [media](media.md),
[promotion](promotion.md)).
