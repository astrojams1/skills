# Home folder and project organization

The owner rules in `/Users/astro/AGENTS.md` win over this file.

Inventory every top-level entry in the home folder, hidden ones too. Give each a purpose, evidence, disposition and
next action. Keep the baseline at `/Volumes/ssd/codex/2026-10-11/create-a-skill-x20/outputs/home-folder-audit.json`
and its readable `.md` companion. A known purpose is not proof the entry is still needed: flag unconfirmed
dependencies for review rather than inventing a reason to keep them. On nightly runs, reconcile added and removed
entries and changed evidence, then look into selected large or misplaced folders. Reuse prior inventories and check new or
growing entries rather than scanning everything each night. Treat hidden service folders, `Library`, standard macOS folders, credentials and
app-managed state apart from loose personal files. Read metadata and repository markers before contents.

Find Git repository roots by a `.git` folder **or file**. Stop descending at a repo, and never traverse symlinks,
cloud mounts, dependencies, app state, caches or virtual disks. Handle nested repos and worktrees with Git. Never
scan every source file or collect remote URLs, which may hold credentials.

For each proposed move, record the source, exact destination, allocated size, Git and worktree status, active
references from apps, terminals and jobs, app project links, config references, name clashes and the way back.
Keep stable existing names and avoid guessed merges. Moving a folder frees no space; only a proven redundant copy
does, and unique or uncommitted work is kept.

When a tool project is also a Git repository, propose one checkout under `code` with a project folder or link under
`projects` where the app supports it. Never make a second checkout or duplicate data to fill both places. Leave
app-managed worktrees where the app keeps them unless it supports moving them. Never edit app SQLite databases or
move Codex's worktree store automatically.

Home-folder organization is proposal work. Save a concrete plan at
`/Volumes/ssd/codex/2026-10-11/create-a-skill-x20/outputs/organization-proposals.md`, with active references and the
link or registration updates each move needs. Without the owner's OK for that move, never move user projects, rewrite
app registrations, delete duplicates or personal files, or break existing paths. Safe cache and resource work goes
on regardless.

In a cleanup proposal, tell apart a cache that can be rebuilt, a generated artifact, a backup, a downloaded
installer, an apparent duplicate and unique personal data. Age alone does not make a file disposable. Show real
savings and what removal costs. Look for an app's own controls for large caches and VM images before proposing a
file deletion. Prove a duplicate by metadata, and by hashes when it matters; the same name is not enough.
