from datetime import datetime, timezone
from pathlib import Path
import json
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import marketing_sender_health as health

NOW = datetime(2026, 12, 12, 0, 5, tzinfo=timezone.utc)


class SenderEvidence(unittest.TestCase):
    def test_counts_only_and_read_only(self):
        def fetch(cmd):
            if cmd[0] == "gh":
                self.assertEqual(cmd[1:4], ["api", "--method", "GET"])
                self.assertIn("event=schedule", cmd[-1])
                if "labels-sweep.yml" in cmd[-1]:
                    self.assertNotIn("status=success", cmd[-1])
                    return {"workflow_runs": []}
                self.assertIn("status=success", cmd[-1])
                return {"total_count": 0}
            self.assertEqual(cmd[-1], "https://money-coaching-eight.vercel.app/api/outreach?mode=queue")
            self.assertNotIn("--location", cmd)
            return {"mode": "queue", "outbox": {"pending": ["private-id"]}}
        result = health.audit(NOW, fetch)
        self.assertEqual(result["from"], "2026-12-11T22:55:00+00:00")
        self.assertEqual(result["until"], "2026-12-11T23:55:00+00:00")
        self.assertEqual(result["successful_scheduled_runs"], dict.fromkeys(health.WORKFLOWS, 0))
        self.assertEqual(result["pending_import"], {"money-coaching": 1})
        self.assertNotIn("private-id", json.dumps(result))

    def test_label_failure_stays_open_until_a_completed_pass(self):
        last = dict(created_at="2026-12-11T13:00:00Z", status="completed", conclusion="failure", run_number=5)
        current = dict(last, status="in_progress", conclusion=None, run_number=6)
        def fetch(cmd):
            self.assertEqual(cmd[:4], ["gh", "api", "--method", "GET"])
            self.assertIn("labels-sweep.yml/runs?event=schedule", cmd[-1])
            return {"workflow_runs": [current, last]}
        first = health.audit(NOW, lambda c: fetch(c) if "labels-sweep" in c[-1] else {})["daily_label_checks"]
        self.assertEqual(set(first), {"money-coaching", "vegas-microworks"})
        for r in first.values():
            self.assertEqual((r["last_result"], r["run"], r["in_progress"]), ("unresolved", 5, True))
        current.update(status="completed", conclusion="success")
        for r in health.label_checks(NOW, fetch).values():
            self.assertEqual((r["last_result"], r["run"], r["overdue"]), ("passed", 6, False))
        self.assertTrue(health.label_checks(NOW.replace(day=15), fetch)["money-coaching"]["overdue"])
        self.assertEqual(health.label_checks(NOW, lambda c: {})["money-coaching"], {"last_result": "unavailable"})

    def test_missing_and_slow_providers_cannot_look_empty(self):
        def fetch(cmd):
            if cmd[0] == "gh":
                raise subprocess.TimeoutExpired(cmd, 20)
            return {"mode": "queue", "held": ["configuration"]}
        report = health.audit(NOW, fetch)
        self.assertEqual(len(report["unavailable"]), 4)
        self.assertEqual(report["successful_scheduled_runs"], {})
        self.assertEqual(report["pending_import"], {})


if __name__ == "__main__":
    unittest.main()
