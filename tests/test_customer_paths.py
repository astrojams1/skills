"""Check the public handoff without any private business records."""
import runpy
import unittest
from pathlib import Path

check = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            "skills/marketing-research/scripts/check_paths.py"))["problems"]
plan = {"projects": [{"id": "apps"}, {"id": "books"}]}
header = "## Customer paths\n| Goal | Step | Choice | Check |\n|---|---|---|---|\n"
first = "| apps | [view](https://example.org) | Fix link | Visits |\n"
second = "| books | [read](https://example.org/book) | Check sample | Paid copies |\n"


class CustomerPaths(unittest.TestCase):
    def test_addition_to_growth_plan_needs_a_path_even_without_a_new_skill(self):
        self.assertEqual(check(header + first + second, plan), [])
        self.assertIn("missing active goals: books", check(header + first, plan))
        self.assertIn("missing active goals: books", check(header + first + "## Later\n" + second, plan))

    def test_repetition_blank_cells_and_unsupported_claims_fail(self):
        for line in (second + second, second.replace("Paid copies", " "),
                     second.replace("https://", ""), second.replace("Check sample", "TBD")):
            with self.subTest(line=line):
                self.assertTrue(check(header + first + line, plan))


if __name__ == "__main__":
    unittest.main()
