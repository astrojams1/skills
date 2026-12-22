#!/usr/bin/env python3
"""The skill integration prompt works with or without the design system.

- The prompt sits between one ---START--- line and one ---END--- line.
- Phase 1 guards the submodule add, so a rerun on an installed repo doesn't fail.
- Phase 2 has the .skillsexclude block, and Phase 4 has the Design System section commented out (the default).
- Outside the exclude block, no `git add` names .skillsexclude: when the owner removes the block to include the
  design system, that file doesn't exist, `git add` fails and the prompt says to stop on any failure.
Run: python3 tests/test_skill_integration_prompt_blocks.py [ROOT]
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "skill-integration-prompt" / "SKILL.md"
EXCLUDE = re.compile(r"<!-- REMOVE THE BLOCK BELOW.*?-->(.*?)<!-- END EXCLUDE BLOCK -->", re.S)


def phase(prompt, number):
    found = re.search(rf"^## Phase {number}\b.*?(?=^## Phase |\Z)", prompt, re.M | re.S)
    return found.group(0) if found else ""


def main():
    failures = []
    text = SKILL.read_text(encoding="utf-8")
    starts = re.findall(r"^---START---$", text, re.M)
    ends = re.findall(r"^---END---$", text, re.M)
    if len(starts) != 1 or len(ends) != 1:
        failures.append("the skill needs exactly one ---START--- line and one ---END--- line")
        prompt = text
    else:
        prompt = re.split(r"^---END---$", re.split(r"^---START---$", text, flags=re.M)[1], flags=re.M)[0]

    if "if [ -f skills/bin/manage.sh ]" not in phase(prompt, 1):
        failures.append("Phase 1 lost the `if [ -f skills/bin/manage.sh ]` guard around the submodule add")
    exclude = EXCLUDE.search(phase(prompt, 2))
    if not exclude or ".skillsexclude" not in exclude.group(1):
        failures.append("Phase 2 lost the marked .skillsexclude block")
    design = re.search(r"<!--\s*\n### Design System.*?-->", phase(prompt, 4), re.S)
    if not design:
        failures.append("Phase 4 should hold the Design System section commented out with <!-- ... -->")

    rest = EXCLUDE.sub("", prompt)
    for line in rest.splitlines():
        if re.search(r"\bgit add\b", line) and ".skillsexclude" in line:
            failures.append(f"`{line.strip()}` fails once the exclude block is removed; stage .skillsexclude "
                            "inside the block")

    for line in failures:
        print("FAIL:", line)
    if failures:
        print("Fix: restore the marked blocks in skills/skill-integration-prompt/SKILL.md.")
        return 1
    print("ok: the skill integration prompt works with and without the design system")
    return 0


if __name__ == "__main__":
    sys.exit(main())
