from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'bin'))
import marketing_choice_health as health


class ChoiceHealth(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        (self.folder / 'worker-runtime').mkdir()
        (self.folder / 'catalog.json').write_text('{"jobs":[{}]}')
        self.now = datetime(2027, 1, 1, 12, 23, tzinfo=timezone.utc)
        self.calls = []
        self.state = 'active'
        self.latest = dict(created_at='2027-01-01T11:50:00Z', status='completed', conclusion='success')

    def run_command(self, *args):
        if args[0] == 'api':
            if args[1] == health.API:
                return json.dumps({'state': self.state})
            self.assertIn('runs?branch=main', args[1])
            return json.dumps({'workflow_runs': [self.latest]})
        self.calls.append(args)

    def check(self):
        return health.check(self.folder, self.now, self.run_command)

    def test_only_the_read_only_report_once(self):
        self.assertEqual(self.check(), 'requested')
        self.assertEqual(self.check(), 'verify prior request')
        self.assertEqual(self.calls, [('workflow', 'run', 'choice-report.yml', '--repo',
                                      'astrojams1/app-sites', '--ref', 'main')])

    def test_uncertain_dispatch(self):
        def uncertain(*args):
            if args[0] != 'api':
                raise subprocess.TimeoutExpired('gh', 20)
            return self.run_command(*args)
        with self.assertRaises(subprocess.TimeoutExpired):
            health.check(self.folder, self.now, uncertain)
        self.assertEqual(self.check(), 'verify prior request')
        self.assertFalse(self.calls)

    def test_hold_failures_and_active_work(self):
        self.latest['status'] = 'queued'
        self.assertEqual(self.check(), 'in progress')
        self.latest.update(status='completed', conclusion='failure')
        self.assertEqual(self.check(), 'inspect last run')
        self.latest.update(conclusion='success', created_at='2027-01-01T12:18:00Z')
        self.assertEqual(self.check(), 'current')
        self.state = 'disabled_manually'
        self.assertEqual(self.check(), 'workflow disabled')
        self.now = self.now.replace(minute=5)
        self.assertEqual(self.check(), 'not due')
        (self.folder / 'PAUSED').touch()
        self.assertEqual(self.check(), 'maintenance')
        self.assertFalse(self.calls)
