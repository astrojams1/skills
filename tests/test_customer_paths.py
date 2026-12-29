"""Check the public handoff without any private business records."""
import runpy
import unittest
from pathlib import Path

check = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            "skills/marketing-research/scripts/check_paths.py"))["problems"]
plan = {"projects": [{"id": "apps"}, {"id": "books"}]}
header = "## Customer paths\n| Goal | Step | Choice | Check | Peer exchange |\n|---|---|---|---|---|\n"
first = "| apps | [view](https://example.org) | Fix link | Visits | Pass — buyers need private help |\n"
second = "| books | [read](https://example.org/book) | Check sample | Paid copies | Try — let readers swap stories |\n"


class CustomerPaths(unittest.TestCase):
    def test_addition_to_growth_plan_needs_a_path_even_without_a_new_skill(self):
        self.assertEqual(check(header + first + second, plan), [])
        self.assertIn("missing active goals: books", check(header + first, plan))
        self.assertIn("missing active goals: books", check(header + first + "## Later\n" + second, plan))

    def test_purchase_alone_does_not_cover_the_audience(self):
        peer = "Try — let readers swap stories"
        for omission in ("", "TBD", "Pass", "Open a forum", "Learn later"):
            self.assertTrue(check(header + first + second.replace(peer, omission), plan))
        self.assertTrue(check(header + first + second.replace(" " + peer + " |", ""), plan))
        self.assertEqual(check(header + first + second.replace(peer, "Learn — see who returns to reply"), plan), [])

    def test_repetition_blank_cells_and_unsupported_claims_fail(self):
        for line in (second + second, second.replace("Paid copies", " "),
                     second.replace("https://", ""), second.replace("Check sample", "TBD")):
            with self.subTest(line=line):
                self.assertTrue(check(header + first + line, plan))


if __name__ == "__main__":
    unittest.main()
