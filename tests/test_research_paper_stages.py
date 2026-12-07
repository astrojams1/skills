#!/usr/bin/env python3
"""research-paper's stages, artifacts and commands match its scripts.

- SKILL.md's "A run" steps are numbered 0..20, the same stages as STAGES in scripts/ledger.py.
- The artifact files in SKILL.md's paper/<slug>/ tree, the files `ledger.py start` scaffolds and the artifacts the
  stage headings in references/stages.md name are the same set.
- Every `scripts/<file>` the skill names exists, and every ledger.py subcommand and flag it uses is one ledger.py takes.
Run: python3 tests/test_research_paper_stages.py [ROOT]
"""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "research-paper"
ARTIFACT = re.compile(r"\b(\d\d-[a-z-]+\.md)\b")


def ledger_facts(source):
    tree = ast.parse(source)
    stages, scaffold, subcommands, flags = None, None, set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id == "STAGES":
                stages = ast.literal_eval(node.value)
            elif node.targets[0].id == "names":
                scaffold = {name + ".md" for name in ast.literal_eval(node.value)}
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.args:
            first = node.args[0]
            if isinstance(first, ast.Constant) and isinstance(first.value, str):
                if node.func.attr == "add_parser":
                    subcommands.add(first.value)
                elif node.func.attr == "add_argument" and first.value.startswith("--"):
                    flags.add(first.value)
    return stages, scaffold, subcommands, flags


def main():
    failures = []
    skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    stages_md = (SKILL_DIR / "references" / "stages.md").read_text(encoding="utf-8")
    stages, scaffold, subcommands, flags = ledger_facts((SKILL_DIR / "scripts" / "ledger.py").read_text())

    run = re.search(r"^## A run\n(.*?)(?=^## )", skill, re.M | re.S)
    steps = [int(n) for n in re.findall(r"^(\d+)\. \*\*", run.group(1), re.M)] if run else []
    if steps != list(range(len(steps))) or not steps:
        failures.append(f"SKILL.md 'A run' steps are {steps}, not 0..n in order")
    if stages is None or sorted(stages) != steps:
        failures.append(f"ledger.py STAGES {sorted(stages or {})} differ from the SKILL.md steps {steps}")

    tree = re.search(r"^paper/<slug>/\n(.*?)^```", skill, re.M | re.S)
    in_tree = set(ARTIFACT.findall(tree.group(1))) if tree else set()
    in_headings = {name for line in re.findall(r"^## Stage.*$", stages_md, re.M) for name in ARTIFACT.findall(line)}
    if not in_tree:
        failures.append("SKILL.md lost the paper/<slug>/ artifact tree")
    if scaffold is None:
        failures.append("could not find the `names` list `ledger.py start` scaffolds")
    elif in_tree != scaffold:
        failures.append(f"SKILL.md tree and ledger.py scaffold differ: {sorted(in_tree ^ scaffold)}")
    if in_tree and in_headings != in_tree:
        failures.append(f"stages.md stage headings and the SKILL.md tree differ: {sorted(in_headings ^ in_tree)}")

    texts = [skill] + [p.read_text(encoding="utf-8") for p in sorted((SKILL_DIR / "references").glob("*.md"))]
    for text in texts:
        for name in set(re.findall(r"scripts/([\w.-]+\.(?:py|sh))", text)):
            if not (SKILL_DIR / "scripts" / name).is_file():
                failures.append(f"the skill names scripts/{name}, which does not exist")
        for command in re.findall(r"ledger\.py ([a-z]+)([^`\n]*)", text):
            sub, rest = command
            if sub not in subcommands:
                failures.append(f"`ledger.py {sub}` is not a ledger.py subcommand ({', '.join(sorted(subcommands))})")
            for flag in re.findall(r"--[a-z-]+", rest):
                if flag not in flags:
                    failures.append(f"`ledger.py {sub}` uses {flag}, which ledger.py does not take")

    for line in failures:
        print("FAIL:", line)
    if failures:
        print("Fix: keep skills/research-paper/SKILL.md, references/stages.md and scripts/ledger.py in step.")
        return 1
    print(f"ok: {len(steps)} stages and {len(in_tree)} artifacts match ledger.py, and the named scripts and flags exist")
    return 0


if __name__ == "__main__":
    sys.exit(main())
