#!/bin/bash
# apply_stage.sh <repo> <B|C> : stage an ablation decision in a fresh worktree and print the report (no commit).
set -u; R=$1; COND=$2; C=/Volumes/ssd/code/$R
DEF=$(git -C $C ls-remote --symref origin HEAD | awk '/^ref:/{sub("refs/heads/","",$2);print $2}')
W=/Volumes/ssd/projects/$R/worktrees/agent-text-ablation-apply
[ "$R" = nametag ] && W=/Volumes/ssd/projects/agent-text-audit/scratch/nametag-apply
git -C $C fetch -q origin && git -C $C worktree add -q $W -b agent-text/ablation-apply origin/$DEF || exit 1
python3 /Volumes/ssd/projects/agent-text-audit/harness/apply_decision.py $R $COND $W > /Volumes/ssd/projects/agent-text-audit/ablation/$R/apply-report.json
cd $W && echo "== $R -> $COND (base $DEF) at $W" && git status --short | head -40
python3 -c "
import json; r=json.load(open('/Volumes/ssd/projects/agent-text-audit/ablation/$R/apply-report.json'))
print('skipped_changed_since_eval:', r['skipped_changed_since_eval'])
print('refs from other repos:', {k:v for k,v in r['refs'].items() if v})"
