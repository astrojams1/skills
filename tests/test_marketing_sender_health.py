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
