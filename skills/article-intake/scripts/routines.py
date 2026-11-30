#!/usr/bin/env python3
"""Print one line per Claude cloud routine from a saved RemoteTrigger `list` answer: on or off, schedule, name, and
the first words of its prompt. Usage: routines.py <file> [--all] (off routines are left out unless --all)."""
import json
import sys

text = open(sys.argv[1]).read()
data = json.loads(text[text.index("{"):])
for r in data.get("data", []):
    if not r.get("enabled") and "--all" not in sys.argv:
        continue
    prompt = (r.get("derived_state") or {}).get("prompt") or ""
    print(f"{'on ' if r.get('enabled') else 'off'} {r.get('cron_expression') or '-'} | {r.get('name')} | "
          f"{r.get('id')} | {' '.join(prompt.split())[:160]}")
if data.get("has_more"):
    # Checked 2026-11-30: RemoteTrigger `list` ignores a cursor and returns the same first 20 again.
    print("only the first 20 routines are listed; every scheduled run is named in docs/marketing-system.md "
          "and in the skills repository's AGENTS.md table; read one by id with RemoteTrigger `get`")
