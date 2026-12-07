#!/bin/bash
# Re-probe every run of a repo with its fixed probe (amendments 13-14), then re-judge and re-score. Usage: reprobe-all.sh <repo>
cd /Volumes/ssd/projects/agent-text-audit
R=$1
S=ablation/$R/design/spec.json; T=ablation/$R/design/task.json
for id in $(python3 -c "import json;[print(json.loads(l)['runid']) for l in open('ablation/$R/sealed/key.jsonl')]"); do
  [ -f ablation/$R/runs/$id/probe.json ] || continue
  [ -f ablation/$R/runs/$id/v1.probe.json ] || cp ablation/$R/runs/$id/probe.json ablation/$R/runs/$id/v1.probe.json
  python3 harness/ablate.py reprobe $R $S $T $id 2>&1 | tail -1
done
for f in ablation/$R/judged/*.json; do case $f in *.v1.json|*.before-reprobe.json) ;; *) mv "$f" "${f%.json}.v1.json";; esac; done
python3 harness/ablate.py judge $R $T 2>&1 | tail -2
python3 harness/ablate.py score $R 2>&1 | tail -3
