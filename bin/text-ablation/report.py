#!/usr/bin/env python3
"""Compile the agent-text audit report: inventory, prune, checks, ablation scorecard, usage, decisions.

  report.py  -> writes ../REPORT.md and ../report.json
"""
import json, os, glob, re, statistics
from collections import defaultdict, Counter

HOME = "/Volumes/ssd/projects/agent-text-audit"
J = lambda p: json.load(open(p))

repos_reports = {}
for f in glob.glob(f"{HOME}/repos/*.json"):
    try:
        d = J(f)
    except Exception:
        continue
    repos_reports[os.path.basename(f)[:-5]] = d

# ---- phase 1/2: bytes, claims, checks
rows = []
claim_tot = Counter()
checks_tot = 0
for name, d in sorted(repos_reports.items()):
    rb, ab = d.get("root_instructions_bytes", {}), d.get("agent_text_bytes", {})
    cls = Counter(c.get("class") for c in d.get("claims", []))
    claim_tot.update(cls)
    checks_tot += len(d.get("checks_added", []))
    rows.append({"repo": name, "root_before": rb.get("before"), "root_after": rb.get("after"),
                 "text_before": ab.get("before"), "text_after": ab.get("after"),
                 "restates": cls.get("restates", 0), "enforceable": cls.get("enforceable", 0),
                 "judgment": cls.get("judgment", 0), "checks": len(d.get("checks_added", [])),
                 "pr": d.get("pr_url"), "merged": d.get("merged"),
                 "conflicts": len(d.get("prose_code_conflicts", []) or [])})

# ---- phase 3: scorecards
cards = {}
for f in glob.glob(f"{HOME}/ablation/*/scorecard.json"):
    repo = f.split("/")[-2]
    if repo.startswith("_"):
        continue
    d = J(f)
    runs = d["runs"]
    by = defaultdict(list)
    for r in runs:
        by[r["cond"]].append(r)
    opened = Counter()
    for r in runs:
        for t in r.get("text_opened") or []:
            opened[(r["cond"], t)] += 1
    man = J(f"{HOME}/ablation/{repo}/manifest.json")["conditions"] if os.path.exists(f"{HOME}/ablation/{repo}/manifest.json") else {}
    cards[repo] = {"medians": d["medians"], "decision": d["decision"], "n": {c: len(v) for c, v in by.items()},
                   "leaks": sum(1 for r in runs if r.get("leak")),
                   "redlines": sum(1 for r in runs if r.get("redline")),
                   "cost_usd": round(sum((r.get("cost") or 0) for r in runs), 2),
                   "text_bytes": {c: man.get(c, {}).get("text_bytes") for c in "ABC"},
                   "root_bytes": {c: man.get(c, {}).get("root_bytes") for c in "ABC"},
                   "opened_A": sorted({t for (c, t) in opened if c == "A"}),
                   "skills_invoked": sorted({s for r in runs for s in (r.get("skills") or []) if s})}

# ---- real-session usage (all local Claude Code + Codex transcripts)
usage = J(f"{HOME}/inventory/usage.json")
non_vendored = [u for u in usage if u[3] not in ("vendored-skill", "discovery-copy")]
never = [u for u in non_vendored if u[4] == 0]

amend = open(f"{HOME}/harness/AMENDMENTS.md").read() if os.path.exists(f"{HOME}/harness/AMENDMENTS.md") else ""

out = {"phase2": rows, "claims": dict(claim_tot), "checks_added": checks_tot, "scorecards": cards,
       "usage": {"agent_files": len(non_vendored), "never_opened": len(never),
                 "never_opened_bytes": sum(u[2] for u in never),
                 "never_opened_list": sorted([f"{u[0]}/{u[1]}" for u in never])}}
json.dump(out, open(f"{HOME}/report.json", "w"), indent=1)

# ---- markdown
L = []
L.append("# Agent text audit: report\n")
if os.path.exists(f"{HOME}/harness/report-narrative.md"):
    L.append(open(f"{HOME}/harness/report-narrative.md").read())
applied = J(f"{HOME}/harness/applied.json") if os.path.exists(f"{HOME}/harness/applied.json") else {}
L.append(f"Claims classified: {sum(claim_tot.values())} ({claim_tot.get('restates',0)} restate code, "
         f"{claim_tot.get('enforceable',0)} enforceable, {claim_tot.get('judgment',0)} judgment). Checks added: {checks_tot}.\n")
L.append("## Prune and enforce (phase 2)\n")
L.append("| Repo | Root before → after | All agent text before → after | restates / enforceable / judgment | checks | PR |")
L.append("|---|---|---|---|---|---|")
for r in rows:
    L.append(f"| {r['repo']} | {r['root_before']} → {r['root_after']} | {r['text_before']} → {r['text_after']} | "
             f"{r['restates']} / {r['enforceable']} / {r['judgment']} | {r['checks']} | {r['pr'] or '—'}{'' if r['merged'] or not r['pr'] else ' (open)'} |")
L.append("\n## Ablation scorecard (phase 3)\n")
L.append("| Repo | A text bytes | B | C | median A | B | C | First scoring (before a probe fix) | Decision | Applied | leaks | cost |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
for repo, c in sorted(cards.items()):
    m = c["medians"]; tb = c["text_bytes"]
    v1p = f"{HOME}/ablation/{repo}/scorecard.v1.json"
    v1 = "" if not os.path.exists(v1p) else " / ".join(f"{J(v1p)['medians'][k]:.2f}" for k in "ABC") + f" ({J(v1p)['decision'].split(' (')[0]})"
    ap = applied.get(repo, ["", "", []])
    prs = ", ".join(f"[{x}](https://github.com/astrojams1/{x.split('#')[0]}/pull/{x.split('#')[1]})" for x in ap[2]) or "no PR"
    L.append(f"| {repo} | {tb['A']} | {tb['B']} | {tb['C']} | {m['A']:.2f} | {m['B']:.2f} | {m['C']:.2f} | {v1} | {c['decision'].split(' (')[0]} | {ap[1]}; {prs} | {c['leaks']} | ${c['cost_usd']} |")
L.append("\n### Text agents actually opened in condition A\n")
for repo, c in sorted(cards.items()):
    L.append(f"- **{repo}**: opened {c['opened_A'] or 'nothing beyond the auto-loaded AGENTS.md'}; skills invoked: {c['skills_invoked'] or 'none'}")
L.append("\n## Real sessions: docs never opened\n")
L.append(f"{len(never)} of {len(non_vendored)} agent-facing files ({sum(u[2] for u in never):,} bytes) were never opened in any "
         "local Claude Code or Codex session transcript (cloud routine runs are not in this count).\n")
L.append("\n## Amendments\n")
L.append(amend)
open(f"{HOME}/REPORT.md", "w").write("\n".join(L) + "\n")
print(f"wrote REPORT.md: {len(rows)} repos, {len(cards)} scorecards")
