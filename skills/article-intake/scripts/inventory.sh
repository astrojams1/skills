#!/usr/bin/env bash
# List every place on the owner's Mac where an idea from an article could land.
# Usage: inventory.sh [search words...]
# With words, it also prints which skills, AGENTS.md files and scheduled prompts already mention them.
# Cloud routines are not listed here: use the RemoteTrigger tool (action "list").
set -u
CODE=/Volumes/ssd/code
PROJECTS=/Volumes/ssd/projects
[ -d "$CODE" ] || { echo "SSD not mounted: $CODE is missing. Stop and report." >&2; exit 1; }

# Worktrees and side checkouts repeat a main repository. Skip them.
skip='/(node_modules|worktrees|\.worktrees|\.git)/|/code/(skills-[^/]+|lob-wt|importron-[^/]+|fsrn-subs[^/]*|space-worms-app-release-[^/]+|space-worms-browser-storage|pipsqueak-wordlist-review)/'

# Print a skill's description, including a folded (>-) one.
# Copies of the skills repository repeat it: its submodule mounted in another repository (a folder with
# bin/manage.sh), and discovery copies in .claude/skills or .agents/skills. Repository-owned skills there stay.
not_copy() { while read -r f; do
  rel=${f#"$CODE"/}; repo=${rel%%/*}
  if [ "$repo" != skills ]; then
    for m in skills vendor/skills; do
      case "$f" in "$CODE/$repo/$m/"*) [ -f "$CODE/$repo/$m/bin/manage.sh" ] && continue 2;; esac
    done
  fi
  case "$f" in
    */.claude/skills/*) n=${f##*/.claude/skills/};;
    */.agents/skills/*) n=${f##*/.agents/skills/};;
    *) n=;;
  esac
  n=${n%%/*}
  [ -n "$n" ] && [ -d "$CODE/skills/skills/$n" ] && continue
  echo "$f"; done; }

# Find files under the code folder without walking dependency or build folders.
findcode() { find "$CODE" -maxdepth 6 \( -name node_modules -o -name .git -o -name Pods -o -name build -o -name dist -o -name DerivedData -o -name .next \) -prune -o "$@" -print 2>/dev/null; }
desc() { awk '/^description:/{sub(/^description: *>?-? */,""); d=$0; if (d!="") {print substr(d,1,140); exit} getline; sub(/^ +/,""); print substr($0,1,140); exit}' "$1"; }

echo "## Skills in repositories"
# The skills repository first, then skills kept in other repositories (submodule copies of it are skipped).
findcode -name SKILL.md | grep -vE "$skip" | not_copy | sort | while read -r f; do
  echo "- ${f#$CODE/}: $(desc "$f")"
done

echo; echo "## Skills installed for this Mac (Claude and Codex)"
for d in "$HOME/.claude/skills" "$HOME/.codex/skills"; do
  for s in "$d"/*; do
    [ -e "$s" ] || continue
    case "$(basename "$s")" in .*|synced) continue;; esac
    echo "- ${s/#$HOME/~} -> $(readlink "$s" 2>/dev/null || echo 'own folder')"
  done
done

echo; echo "## Agent instructions (AGENTS.md)"
echo "- /Volumes/ssd/AGENTS.md (shared, not in git)"
find "$CODE" -maxdepth 2 -name AGENTS.md 2>/dev/null | grep -vE "$skip" | sort | sed 's/^/- /'

echo; echo "## Claude Desktop scheduled tasks (Mac)"
for t in "$HOME/.claude/scheduled-tasks"/*/; do
  [ -d "$t" ] || continue
  echo "- $(basename "$t"): ${t/#$HOME/~}SKILL.md"
done

echo; echo "## Codex automations (Mac)"
for a in "$HOME/.codex/automations"/*/automation.toml; do
  [ -f "$a" ] || continue
  name=$(awk -F' = ' '/^name =/{gsub(/"/,"",$2);print $2;exit}' "$a")
  status=$(awk -F' = ' '/^status =/{gsub(/"/,"",$2);print $2;exit}' "$a")
  rule=$(awk -F' = ' '/^rrule =/{gsub(/"/,"",$2);print $2;exit}' "$a")
  echo "- $(basename "$(dirname "$a")") [$status] $name; $rule"
done

echo; echo "## Projects"
ls -1 "$PROJECTS" 2>/dev/null | sed 's/^/- /'

if [ $# -gt 0 ]; then
  pattern=$(printf '%s|' "$@"); pattern=${pattern%|}
  echo; echo "## Already mentions: $*"
  { findcode \( -name SKILL.md -o -name AGENTS.md -o -path '*/references/*.md' -o -path '*/docs/*.md' \) | grep -vE "$skip" | not_copy
    echo /Volumes/ssd/AGENTS.md
    ls "$HOME"/.claude/scheduled-tasks/*/SKILL.md "$HOME"/.codex/automations/*/automation.toml 2>/dev/null
  } | sort -u | xargs grep -liE "$pattern" 2>/dev/null | sed 's/^/- /'
fi
