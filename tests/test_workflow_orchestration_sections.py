#!/usr/bin/env python3
"""Every section that workflow-orchestration's run step tells a project to copy exists.

skill-integration-prompt has consumer agents copy "every section it names" into AGENTS.md, so a renamed or missing
section breaks that step.
Run: python3 tests/test_workflow_orchestration_sections.py [ROOT]
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "workflow-orchestration" / "SKILL.md"


def main():
    failures = []
    text = SKILL.read_text(encoding="utf-8")
    headings = set(re.findall(r"^## (.+?)\s*$", text, re.M))
    run = re.search(r"^## A run\n(.*?)(?=^## )", text, re.M | re.S)
    named = re.findall(r"\*\*([A-Z][^*]+)\*\*", run.group(1)) if run else []
    named = [name for name in named if name != "Paste."]
    if not named:
        failures.append("the 'A run' step names no sections to copy")
    for name in named:
        if name not in headings:
            failures.append(f"'A run' names the '{name}' section, but SKILL.md has no '## {name}' heading")
    for line in failures:
        print("FAIL:", line)
    if failures:
        print("Fix: keep the section names in 'A run' and the ## headings the same.")
        return 1
    print(f"ok: workflow-orchestration has every section it names ({', '.join(named)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
