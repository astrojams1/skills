# Applying an ablation decision to a repo

You apply a pre-registered decision from a blinded ablation (A = full agent text, B = domain-only, C = minimal root;
3 replicates each; a condition's extra text is dropped unless its median beats the smaller set by 2 points). Audit home:
/Volumes/ssd/projects/agent-text-audit. Protocol amendments: harness/AMENDMENTS.md (read 2, 3, 7, 8, 9, 11).

## Steps per repo

1. `bash /Volumes/ssd/projects/agent-text-audit/harness/apply_stage.sh <repo> <B|C>`. It makes the worktree
   /Volumes/ssd/projects/<repo>/worktrees/agent-text-ablation-apply (nametag: /Volumes/ssd/projects/agent-text-audit/scratch/nametag-apply)
   on branch agent-text/ablation-apply from origin's default branch, replays the A->winner text diff, and writes
   ablation/<repo>/apply-report.json: deleted, written, skipped_changed_since_eval, refs (other repos' files that name a deleted path).
   The condition trees are ablation/<repo>/conditions/{A,B,C}.tar; ablation/<repo>/design/notes.md says what each condition holds.
2. Restore (`git checkout -- <path>`) or keep anything that is:
   - a routine pointer target: inventory/routine-pointers.json, plus text a routine's own skill or prompt points to (amendment 7);
   - mandated cross-repo text: the "Signatures and facts" block, the marketing-system-map pointer in a business repo, OKR.md,
     any file /Volumes/ssd/AGENTS.md links to (amendment 8);
   - a doc that the README, a license or notice, source code, CI config, a test, or another kept doc links to or reads (amendment 11);
   - any file listed under `refs` (another repo points at it);
   - data in a skill folder: scripts, ledgers, JSON, CSV (amendment 3). Only instruction markdown goes.
   Files in skipped_changed_since_eval changed on main after the eval: leave them as they are and report them.
   A line that only guards against irreversible outside harm no coding eval measures (amendment 9) stays only if C's
   tree lacks it AND the eval never stressed it; list each such line in your report.
3. If a removed skills dir or submodule is installed by a hook, postinstall, settings file or SessionStart hook, remove that
   wiring too, or the next session recreates the files (room-planner's Vercel build broke on a leftover postinstall).
   If C drops discovery copies (.claude/skills, .agents/skills) that a SessionStart hook re-creates, remove the hook entry.
4. Rewrite links to removed files as plain text so link and agent-text checks stay green. Never add new prose rules.
5. Run the repo's agent-text check and its standard test command (targeted first). No iOS builds, simulators or
   browsers unless the repo's normal test needs one; the Mac is shared. Temporary node_modules: symlink from
   /Volumes/ssd/code/<repo>/node_modules and delete the symlink before committing. Caches in /Volumes/ssd/caches/<tool>.
6. Commit (end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`), `git push -u origin agent-text/ablation-apply`,
   `gh pr create` with the medians, what was cut, what was kept and why, and the test result (body ends with
   `🤖 Generated with [Claude Code](https://claude.com/claude-code)`). `gh pr checks --watch`; when green,
   `gh pr merge --squash --delete-branch`. A merge that deploys, to production included, is merged the same way; a deploy is
   never a reason to leave a PR for the owner. If a tool or guard refuses the merge, report the refusal with the PR
   URL; never work around it. If nothing is left to change after the exemptions, open no PR.
7. `git -C /Volumes/ssd/code/<repo> worktree remove <path>` and delete the local branch. Never create CLAUDE.md.
   Don't touch senders, sending limits, routines, schedules or deploy config.

## Report per repo
Decision and medians; files cut; files kept with the amendment that kept each; harm-guard lines kept; links rewritten;
hooks removed; tests run and results; PR URL and merged or not.
