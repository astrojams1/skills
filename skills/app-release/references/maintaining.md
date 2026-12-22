# Changing the release process: where a change belongs

Every app's release runs on this shared skill plus a thin repository skill. When the owner asks to change "the release
skill" or "the app store submission process", or a run teaches something worth keeping, decide where it belongs
**before editing**, every time, and say which you chose and why.

## Decide

| The change is… | It belongs in | Examples |
|---|---|---|
| True of every app on these stores | **This skill** (skills repository, `skills/app-release/`) | A new store rule or API behavior, a script bug or feature, a safer default, a gate, ledger format, approval policy, a gotcha that cost a retry |
| Something every app should have, in the app itself | **This skill**, as a catalog entry in [standards](standards.md) | A control, a screen or a link every app ships the same way |
| True of one kind of app | **This skill**, in [app types](app-types.md) | A rule for games, news apps, kids apps, paid downloads |
| A fact or choice of one app | **The app repository**: `app-release.config.json`, the store data, or its repository skill | IDs, vault item names, copy, screenshots, price, its extra gates, the owner's preference for that app |
| Both | Split it: the general part here, the app's part there, in two pull requests that link each other | A root-caused rejection: the check that stops the next app here, the answer in that app's review notes |

When unsure, ask: would the next app need this? If yes, it goes here. An owner preference stated about one app stays
with that app unless the owner says it applies to all of them.

## Change this skill

1. **Edit the source, never a copy.** The source is `skills/app-release/` in `astrojams1/skills`
   (`/Volumes/ssd/code/skills` on the owner's Mac). Never edit `.claude/skills/`, `.agents/skills/` or an app's
   `skills/` submodule checkout: those are regenerated or lost on the next sync.
2. Work on a branch and follow the skills repository's `AGENTS.md`. A script change comes with a test in
   `tests/app-release/`. Bump `metadata.version`: patch for wording and fixes, minor for a new command or gate, major
   for a format change apps must migrate to. Add a sanitized row or lesson to [the skill ledger](../ledger/LEDGER.md).
3. **Check every app that uses it.** Search the consumer repositories (folders under `/Volumes/ssd/code` with
   `app-release.config.json`) for config fields, store data fields and commands the change affects. A breaking change
   ships with each app's migration, or waits.
4. Open the pull request and merge it once checks pass (`/Volumes/ssd/AGENTS.md`, "Pull requests"). After it merges, bump each app's submodule (`skills/` or
   `vendor/skills/`: `git -C <submodule> fetch origin main && git -C <submodule> checkout origin/main`, or
   `./skills/bin/manage.sh sync`) in that app's own pull request, and run a read-only command there (`asc.mjs status`,
   `android-release.mjs tracks`, `ledger.mjs status`) to confirm it still works.
5. If the skills repository cannot be changed in this session, add no local workaround that hides the gap: record the
   proposed change in the app's ledger (`ledger.mjs record --gate skill.app-release …`) and tell the owner.

`ledger.mjs status` warns when the app's copy is behind the skills repository's main. Bump the submodule (its own
small pull request) before a release relies on the newer behavior.

## Change an app's repository skill

Keep it thin: facts, choices and gates only that app has. A procedure, a command's behavior or a store rule belongs
here instead. If an app's skill contradicts this skill, fix whichever is wrong; never leave both.

## Report

Say where each part of the change landed (pull request links), why there, which other apps it affects, and what still
needs merging or a submodule bump before the apps run the new behavior.
