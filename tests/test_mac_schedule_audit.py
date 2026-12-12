"""bin/mac_schedule_audit.py reads both schedulers' formats and flags what docs/mac-schedule.md forbids.

Run: python3 tests/test_mac_schedule_audit.py
"""
import datetime
import os
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bin"))
import mac_schedule_audit as audit  # noqa: E402


class ScheduleAudit(unittest.TestCase):
    def test_cron_weekdays_put_sunday_last(self):
        self.assertEqual(audit.cron_starts("30 1 * * 0"), [(6, 90)])
        self.assertEqual(audit.cron_starts("0 3 * * 7"), [(6, 180)])
        self.assertEqual([d for d, _ in audit.cron_starts("0 9 * * 1-5")], [0, 1, 2, 3, 4])

    def test_rrule_daily_and_weekly(self):
        self.assertEqual(len(audit.rrule_starts("FREQ=DAILY;BYHOUR=4;BYMINUTE=30")), 7)
        self.assertEqual(audit.rrule_starts("FREQ=WEEKLY;BYDAY=MO;BYHOUR=2;BYMINUTE=45"), [(0, 165)])

    def test_flags_daytime_and_crowded_starts_only(self):
        jobs = [("claude", "build", audit.cron_starts("5 9 * * *")),
                ("codex", "hello", audit.rrule_starts("FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0")),
                ("codex", "night", audit.rrule_starts("FREQ=WEEKLY;BYDAY=TU;BYHOUR=2;BYMINUTE=45"))]
        found = audit.findings(jobs)
        self.assertIn("too close: codex:hello and claude:build start 5 min apart on Mon", found)
        self.assertTrue(any("outside window: claude:build starts Tue 09:05" == f for f in found))
        self.assertFalse(any("night" in f for f in found))

    def test_latest_disable_wins_and_dated_starts_are_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = {"id": "a", "enabled": True, "cronExpression": "0 3 * * *"}
            for i, task in enumerate([old, dict(old, enabled=False)]):
                p = Path(tmp) / str(i)
                p.write_text(json.dumps({"scheduledTasks": [task]}))
                os.utime(p, (100 + i, 100 + i))
            self.assertEqual(audit.claude_jobs(Path(tmp) / "*"), [])
        now = datetime.datetime(2026, 12, 12, tzinfo=datetime.timezone.utc)
        tasks = [{"id": "later", "fireAt": 1797613200000}, {"id": "past", "fireAt": 1},
                 {"id": "iso", "fireAt": "2026-12-19T17:00:00Z"}]
        self.assertEqual([n for _, n in audit.dated_jobs(tasks, now)], ["claude:later", "claude:iso"])
        self.assertEqual(audit.claude_jobs(tasks=tasks), [])

    def test_three_starts_report_all_three_pairs(self):
        jobs = [("codex", name, [(0, 120 + i)]) for i, name in enumerate("abc")]
        self.assertEqual(len(audit.findings(jobs)), 3)

    def test_reads_only_enabled_local_jobs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a" / "b").mkdir(parents=True)
            (root / "a" / "b" / "scheduled-tasks.json").write_text(json.dumps({"scheduledTasks": [
                {"id": "on", "enabled": True, "cronExpression": "30 1 * * *"},
                {"id": "off", "enabled": False, "cronExpression": "0 9 * * *"},
                {"id": "once", "enabled": True, "fireAt": "2026-12-18T17:00:00Z"}]}))
            self.assertEqual([j[1] for j in audit.claude_jobs(root / "*" / "*" / "scheduled-tasks.json")], ["on"])
            for name, body in {"local": 'status = "ACTIVE"\nrrule = "FREQ=DAILY;BYHOUR=4;BYMINUTE=0"\n'
                                        'execution_environment = "local"\n',
                               "paused": 'status = "PAUSED"\nrrule = "FREQ=DAILY;BYHOUR=9"\n'
                                         'execution_environment = "local"\n',
                               "cloud": 'status = "ACTIVE"\nrrule = "FREQ=DAILY;BYHOUR=9"\n'
                                        'execution_environment = "cloud"\n'}.items():
                (root / "codex" / name).mkdir(parents=True)
                (root / "codex" / name / "automation.toml").write_text(body)
            self.assertEqual([j[1] for j in audit.codex_jobs(root / "codex")], ["local"])


if __name__ == "__main__":
    unittest.main()
