#!/usr/bin/env python3
"""Pointers into vegas-microworks-marketing keep resolving.

The paused Mac task's stored prompt and the app-marketing Mac pass both follow "A run" in this skill, and the
skills repository's AGENTS.md task table points at its bold lead "The old weekly task is paused". The skill quotes
the stored prompt word for word; when the paused task's file is on this Mac, it must match.
Set VMW_SKILL=<path> to check another copy.
"""
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = Path(os.environ.get("VMW_SKILL", ROOT / "skills/vegas-microworks-marketing/SKILL.md"))
TASK = Path.home() / ".claude/scheduled-tasks/vegas-microworks-marketing/SKILL.md"
PROMPT = ('Run `git -C /Volumes/ssd/code/skills fetch -q origin`, then read the skill with '
          '`git -C /Volumes/ssd/code/skills show origin/main:skills/vegas-microworks-marketing/SKILL.md` '
          'and follow "A run" in it unattended.')


class Pointers(unittest.TestCase):
    def setUp(self):
        self.text = SKILL.read_text(encoding="utf-8")

    def test_a_run_heading(self):
        self.assertTrue(re.search(r"^## A run$", self.text, re.M),
                        f"{SKILL}: keep the heading '## A run'; the stored prompt and mac-pass.md follow it")

    def test_paused_task_bold_lead(self):
        self.assertTrue("**The old weekly task is paused.**" in self.text,
                        f"{SKILL}: keep the bold lead 'The old weekly task is paused.'; AGENTS.md's task table points there")

    def test_stored_prompt_quoted_word_for_word(self):
        self.assertTrue("> " + PROMPT + "\n" in self.text,
                        f"{SKILL}: quote the paused task's stored prompt word for word")

    @unittest.skipUnless(TASK.exists(), "the paused task's file is only on the owner's Mac")
    def test_paused_task_file_matches(self):
        body = TASK.read_text(encoding="utf-8").split("---", 2)[-1].strip()
        self.assertEqual(body, PROMPT, f"{TASK} no longer matches the prompt this skill quotes; change both together")


if __name__ == "__main__":
    unittest.main()
