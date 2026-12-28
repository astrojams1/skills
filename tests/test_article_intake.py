"""A single success must not hide the other ideas or destinations."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/article-intake"
SCRIPT = SKILL / "scripts/coverage.py"
spec = importlib.util.spec_from_file_location("intake_coverage", SCRIPT)
coverage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(coverage)


class ArticleIntake(unittest.TestCase):
    def setUp(self):
        doc = (SKILL / "references/coverage.md").read_text()
        self.review = json.loads(doc.split("```json")[1].split("```")[0])
        self.items = self.review["items"]
        self.results = self.review["results"]
        self.trial = self.results["query-test"]

    def check(self):
        return coverage.check(self.review, expected=2)[2]

    def test_first_win_does_not_cover_the_other_project(self):
        self.assertEqual(coverage.check(self.review)[0], 1)
        self.assertEqual(self.check(), ["Search queries / Directory has no result"])
        self.items["Search queries"]["Directory"] = "deployed"
        self.results["deployed"] = {"status": "applied", "proof": "Directory release 8 includes query data."}
        self.assertEqual(self.check(), [])

    def test_source_count_and_shared_proof(self):
        self.items["Search queries"]["Directory"] = "no-fit"
        self.results["no-fit"] = {"status": "skip", "reason": "Directory is closed to crawlers."}
        self.items["Review reminders"] = {"Shop": "existing"}
        resolved, counts, gaps = coverage.check(self.review, expected=3)
        self.assertEqual((resolved, counts, gaps), (3, {"covered": 2, "live": 1, "skip": 1}, []))
        del self.items["Review reminders"]
        self.assertIn("source lists 3", coverage.check(self.review, expected=3)[2][0])

    def test_an_idea_without_a_fit_check_and_a_note_cannot_pass(self):
        self.items["Search queries"] = {}
        self.results["existing"] = {"status": "note", "proof": "Mentioned in the research register"}
        gaps = self.check()
        for text in ("needs a fit check", "needs a verdict", "unmatched result"):
            self.assertTrue(any(text in gap for gap in gaps))

    def test_open_research_is_partial_even_with_a_follow_up(self):
        self.items["Search queries"]["Directory"] = "waiting"
        self.results["waiting"] = {"status": "open", "owner": "Research", "reason": "Quota exhausted",
                                   "next": "Retry on the next quota reset"}
        self.assertIn("remains open", self.check()[0])
        self.assertEqual(coverage.check(self.review)[0], 1)

    def test_live_and_scheduled_experiments_need_the_entire_handoff(self):
        self.items["Search queries"]["Directory"] = "query-test"
        for status in ("live", "scheduled"):
            self.trial["status"] = status
            self.assertEqual(self.check(), [])
            for field in ("proof", "owner", "handoff", "start", "baseline", "measure", "bar", "judge", "decision"):
                with self.subTest(status=status, field=field):
                    saved = self.trial[field]
                    self.trial[field] = " "
                    self.assertIn(field, self.check()[0])
                    self.trial[field] = saved
        self.trial["start"] = "On the next release"
        self.assertEqual(self.check(), [])
        self.trial["judge"] = "later"
        self.assertIn("verdict date", self.check()[0])
        self.trial.update(start="2027-01-05", judge="2027-01-04")
        self.assertIn("starts after", self.check()[0])

    def test_cli_does_not_silently_drop_duplicate_names(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "review.json"
            path.write_text('{"items":{"A":{}, "a ":{}}}')
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("repeated key", result.stderr)

    def test_claims_need_evidence(self):
        self.items["Search queries"]["Directory"] = "existing"
        for status in ("covered", "applied", "skip"):
            self.results["existing"] = {"status": status}
            self.assertIn("lacks", self.check()[0])


if __name__ == "__main__":
    unittest.main()
