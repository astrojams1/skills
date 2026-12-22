#!/usr/bin/env python3
"""The skills integration text stays in step with bin/manage.sh and with the files that point into it.

- Every `manage.sh <command>` written in code in a skill is a command bin/manage.sh accepts.
- The SKILL.md step that bin/manage.sh's install output names exists.
- The agent-instructions template keeps what other files point at: its "## Skills" section (skill-integration-prompt
  appends it), the Codex session-start line (health-check-prompt's table) and "Contributing Skill Improvements"
  (skill-orchestrator Step 6).
Run: python3 tests/test_skill_orchestrator_pointers.py [ROOT]
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "skill-orchestrator"
CMD = re.compile(r"manage\.sh\s+([a-z][a-z-]*)")
CODEX_LINE = "git submodule update --init --recursive && ./skills/bin/manage.sh check"


def code_of(text):
    """Inline code spans and fenced lines, without shell comments."""
    fenced = False
    for line in text.splitlines():
        if re.match(r"\s*(```|~~~)", line):
            fenced = not fenced
            continue
        if fenced:
            if not line.lstrip().startswith("#"):
                yield line
        else:
            yield from re.findall(r"`([^`\n]*)`", line)


def manage_commands(manage_text):
    body = manage_text[manage_text.index("main() {"):]
    return {name for label in re.findall(r"^\s*([a-z][a-z|-]*)\)\s", body, re.M) for name in label.split("|")}


def main():
    failures = []
    manage = (ROOT / "bin" / "manage.sh").read_text()
    commands = manage_commands(manage)
    if not {"install", "check", "sync", "link", "status"} <= commands:
        failures.append(f"could not read the commands in bin/manage.sh main(): {sorted(commands)}")
    for path in sorted((ROOT / "skills").glob("*/**/*.md")):
        if {"ledger", "assets"} & set(path.relative_to(ROOT).parts):
            continue
        for code in code_of(path.read_text(encoding="utf-8")):
            for name in CMD.findall(code):
                if name not in commands:
                    failures.append(f"{path.relative_to(ROOT)}: `manage.sh {name}` is not a manage.sh command "
                                    f"({', '.join(sorted(commands))})")

    skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    for step in re.findall(r"skill-orchestrator SKILL\.md Step (\d+)", manage):
        if not re.search(rf"^#+ Step {step}\b", skill_text, re.M):
            failures.append(f"bin/manage.sh points to skill-orchestrator SKILL.md Step {step}, which has no heading")

    template = (SKILL / "references" / "agent-instructions.md").read_text(encoding="utf-8")
    if not re.search(r"^## Skills$", template, re.M):
        failures.append("agent-instructions.md lost its '## Skills' section (skill-integration-prompt appends it)")
    if CODEX_LINE not in template:
        failures.append(f"agent-instructions.md lost the Codex line `{CODEX_LINE}` (health-check-prompt points to it)")
    for quoted in re.findall(r'"([^"]+)" in\s+\[references/agent-instructions\.md\]', skill_text):
        if not re.search(rf"^#+ {re.escape(quoted)}$", template, re.M):
            failures.append(f"SKILL.md points to '{quoted}' in agent-instructions.md, which has no such heading")

    for line in failures:
        print("FAIL:", line)
    if failures:
        print("Fix: change the prose to match bin/manage.sh, or restore the heading or line other files point at.")
        return 1
    print("ok: manage.sh commands in skills are real, and the skill-orchestrator pointers resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
