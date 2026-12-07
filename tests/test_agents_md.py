#!/usr/bin/env python3
"""AGENTS.md's promises hold.

1. Every pointer in the "Scheduled tasks" table names a file and a heading (or bold lead) that exist. Stored task
   prompts only point there, so a renamed heading would strand a routine.
2. Every scheduled skill carries the run rules block from skills/skill-writing/SKILL.md word for word.
3. The shared "Signatures and facts" block is present.

Pointers into another repository (`astrojams1/<repo>`) are read from /Volumes/ssd/code/<repo> at origin/main when that
checkout exists, and skipped otherwise.
Run: python3 tests/test_agents_md.py
"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = Path("/Volumes/ssd/code")
POINTER = re.compile(r"(?:`astrojams1/([\w.-]+)`\s+)?`([\w./-]+\.md)`,\s+\"([^\"]+)\"")
SKILL_CALL = re.compile(r"`\$([a-z0-9-]+)`")
RUN_RULES_LEAD = "**Run rules (James"


def table_rows(agents_text):
    section = agents_text.partition("## Scheduled tasks")[2].split("\n## ", 1)[0]
    rows = [line for line in section.splitlines() if line.startswith("|")]
    return [row for row in rows[2:] if row.strip("|- ")]


def run_rules_block(root):
    text = (root / "skills" / "skill-writing" / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(r"```markdown\n(\*\*Run rules.*?)```", text, re.S)
    return match.group(1).strip() if match else None


def read_target(root, repo, path):
    if not repo:
        target = root / path
        return target.read_text(encoding="utf-8") if target.is_file() else None
    checkout = CODE / repo
    if not (checkout / ".git").exists():
        return "SKIP"
    result = subprocess.run(["git", "-C", str(checkout), "show", f"origin/main:{path}"], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def has_heading(text, heading):
    return re.search(rf"^(#+\s+|\*\*){re.escape(heading)}", text, re.M) is not None


def pointer_problems(root):
    problems, scheduled = [], set()
    rows = table_rows((root / "AGENTS.md").read_text(encoding="utf-8"))
    if not rows:
        return ["AGENTS.md has no '## Scheduled tasks' table"], scheduled
    for row in rows:
        task = row.split("|")[1].strip()
        pointers, calls = POINTER.findall(row), SKILL_CALL.findall(row)
        if not pointers and not calls:
            problems.append(f"{task}: names no `path.md`, \"Heading\" pointer and no `$skill`")
        for repo, path, heading in pointers:
            where = f"astrojams1/{repo} {path}" if repo else path
            text = read_target(root, repo, path)
            if text == "SKIP":
                print(f"  skip: {task} -> {where} (no checkout at {CODE / repo})")
            elif text is None:
                problems.append(f"{task}: {where} does not exist")
            elif not has_heading(text, heading):
                problems.append(f"{task}: {where} has no heading or bold lead \"{heading}\"")
            if not repo and path.startswith("skills/"):
                scheduled.add(path.split("/")[1])
        for name in calls:
            if not (root / "skills" / name / "SKILL.md").is_file():
                problems.append(f"{task}: skills/{name}/SKILL.md does not exist")
            scheduled.add(name)
    return problems, scheduled


def run_rules_problems(root, scheduled):
    block = run_rules_block(root)
    if block is None:
        return ["skills/skill-writing/SKILL.md has no ```markdown run rules block"]
    problems = []
    for skill_md in sorted((root / "skills").glob("*/SKILL.md")):
        name, text = skill_md.parent.name, skill_md.read_text(encoding="utf-8")
        if name == "skill-writing" or (RUN_RULES_LEAD not in text and name not in scheduled):
            continue
        if block not in text:
            why = "is scheduled in AGENTS.md" if name in scheduled else "has a run rules block"
            problems.append(f"skills/{name}/SKILL.md {why} but does not carry skill-writing's block word for word")
    return problems


def signature_problems(root):
    text = (root / "AGENTS.md").read_text(encoding="utf-8")
    section = text.partition("## Signatures and facts")[2].split("\n## ", 1)[0]
    if not section or "Autograph" not in section or "docs/facts.md" not in section:
        return ["AGENTS.md lacks the shared \"## Signatures and facts\" block (Autograph and docs/facts.md)"]
    return []


def all_problems(root):
    problems, scheduled = pointer_problems(root)
    return problems + run_rules_problems(root, scheduled) + signature_problems(root)


class AgentsMd(unittest.TestCase):
    def test_this_repository(self):
        problems = all_problems(ROOT)
        self.assertEqual(problems, [], "\n" + "\n".join(problems) + "\nFix the file or AGENTS.md so they agree.")

    def test_a_broken_copy_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            block = run_rules_block(ROOT)
            (root / "skills" / "skill-writing").mkdir(parents=True)
            (root / "skills" / "skill-writing" / "SKILL.md").write_text(f"```markdown\n{block}\n```\n")
            (root / "skills" / "weekly").mkdir()
            (root / "skills" / "weekly" / "SKILL.md").write_text("## Start the task\n\n**Run rules (James, x).**\n")
            (root / "AGENTS.md").write_text(
                "## Scheduled tasks\n\n| Task | When | Points to |\n|---|---|---|\n"
                "| `weekly` | Weekly | `skills/weekly/SKILL.md`, \"Start the weekly task\" |\n"
                "| `gone` | Daily | `skills/gone/SKILL.md`, \"A run\" |\n| `bare` | Daily | nothing |\n")
            found = "\n".join(all_problems(root))
            for expected in ["no heading or bold lead \"Start the weekly task\"", "skills/gone/SKILL.md does not exist",
                             "`bare`: names no", "weekly/SKILL.md is scheduled", "Signatures and facts"]:
                self.assertIn(expected, found)


if __name__ == "__main__":
    unittest.main()
