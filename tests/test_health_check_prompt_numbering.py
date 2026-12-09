#!/usr/bin/env python3
"""The health check prompt's numbered commands, rules and report sections match every place that cites them.

- The prompt sits between one ---START--- and one ---END--- marker.
- Commands, format rules and report sections are numbered 1..n with no gaps.
- Each "command N", "format rule N" and "section N" cited in health-check-prompt or health-check-review exists, and
  the named ones hold what the prose says: command 8 is the diff, 12 the manage.sh log, 13 `manage.sh check`,
  14 `manage.sh status`; format rules 7 and 9 cover the `+` prefix and the internal-skill diff lines; section 7 is the
  manage.sh version.
- Every manage.sh command in the prompt strips ANSI color codes.
Run: python3 tests/test_health_check_prompt_numbering.py [ROOT]
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
PROMPT_SKILL = ROOT / "skills" / "health-check-prompt" / "SKILL.md"
REVIEW_SKILL = ROOT / "skills" / "health-check-review" / "SKILL.md"
ANSI_STRIP = "| sed 's/\\x1b\\[[0-9;]*m//g'"


def numbered(items, what, failures):
    numbers = sorted(items)
    if numbers != list(range(1, len(numbers) + 1)):
        failures.append(f"{what} are numbered {numbers}, not 1..{len(numbers)}")


def cited(text, word):
    """Numbers cited as '<word> N', '<word>s N and M' (case-insensitive)."""
    found = set()
    for first, second in re.findall(rf"\b{word}s? (\d+)(?: and (\d+))?", text, re.I):
        found.add(int(first))
        if second:
            found.add(int(second))
    return found


def main():
    failures = []
    text = PROMPT_SKILL.read_text(encoding="utf-8")
    review = REVIEW_SKILL.read_text(encoding="utf-8")
    starts = re.findall(r"^---START---$", text, re.M)
    ends = re.findall(r"^---END---$", text, re.M)
    if len(starts) != 1 or len(ends) != 1:
        failures.append("health-check-prompt needs exactly one ---START--- line and one ---END--- line")
        prompt = text
    else:
        prompt = re.split(r"^---END---$", re.split(r"^---START---$", text, flags=re.M)[1], flags=re.M)[0]

    block = re.search(r"### Commands to run.*?```bash\n(.*?)```", prompt, re.S)
    commands = {}
    if not block:
        failures.append("the prompt has no '### Commands to run' bash block")
    else:
        current = None
        for line in block.group(1).splitlines():
            head = re.match(r"# (\d+)\. ", line)
            if head:
                current = int(head.group(1))
                commands[current] = []
            elif current is not None and line.strip():
                commands[current].append(line)
                if re.search(r"manage\.sh [a-z]", line) and not line.rstrip().endswith(ANSI_STRIP):
                    failures.append(f"command {current} runs manage.sh without stripping ANSI: {line.strip()}")
    numbered(commands, "commands", failures)
    expect = {8: "diff -rq", 12: "bin/manage.sh", 13: "manage.sh check", 14: "manage.sh status"}
    for number, needle in expect.items():
        if not any(needle in line for line in commands.get(number, [])):
            failures.append(f"command {number} should run `{needle}` (the prompt cites it by number)")
    for number in cited(text, "command") - set(commands):
        failures.append(f"health-check-prompt cites command {number}, which does not exist")

    rules_block = re.search(r"\*\*Format rules.*?\n(.*?)\n\n", prompt, re.S)
    rules = {}
    if rules_block:
        for number, body in re.findall(r"^(\d+)\. (.*?)(?=^\d+\. |\Z)", rules_block.group(1), re.M | re.S):
            rules[int(number)] = body
    numbered(rules, "format rules", failures)
    for number in cited(text, "format rule") - set(rules):
        failures.append(f"health-check-prompt cites format rule {number}, which does not exist")
    if "`+`" not in rules.get(7, ""):
        failures.append("format rule 7 should cover the `+` prefix (the gotchas cite it)")
    if "Only in" not in rules.get(9, ""):
        failures.append("format rule 9 should cover the internal-skill diff lines (the gotchas cite it)")

    sections = {}
    template = re.search(r"## Skills Health Report\n(.*?)```", prompt, re.S)
    if not template:
        failures.append("the prompt has no '## Skills Health Report' template")
    else:
        sections = {int(n): title for n, title in re.findall(r"^### (\d+)\. (.+)$", template.group(1), re.M)}
    numbered(sections, "report sections", failures)
    if "manage.sh version" not in sections.get(7, ""):
        failures.append("report section 7 should be 'manage.sh version' (health-check-review reads it by number)")
    for number in cited(review, "section") - set(sections):
        failures.append(f"health-check-review cites section {number}, which the report template lacks")

    for line in failures:
        print("FAIL:", line)
    if failures:
        print("Fix: renumber every citation in health-check-prompt and health-check-review together, and end each "
              "manage.sh command with " + ANSI_STRIP)
        return 1
    print(f"ok: {len(commands)} commands, {len(rules)} format rules and {len(sections)} report sections match their "
          "citations")
    return 0


if __name__ == "__main__":
    sys.exit(main())
