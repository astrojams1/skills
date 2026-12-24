"""Exercise owner decisions against the two independent schedule readers."""
import hashlib
import json
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/scheduled-skill-audit/scripts'))
import audit
import repairs
import schedule_targets as targets


class ScheduleTargets(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.catalog, self.cloud, self.prompts, self.receipts, self.rules = [], [], {}, {}, {}
        for i, (job, days, dow) in enumerate([('cs-field-updates', [1, 4], '2,5'),
                                               ('cs-field-updates-other', [0, 2, 3, 5, 6], '0,1,3,4,6')]):
            ident = 'trigger-' + str(i)
            rule = dict(days=days, at='10:30', **{'pass': 'full'})
            self.rules[job] = dict(rule, timezone='America/Los_Angeles', effort='example/retired')
            self.catalog.append(dict(id=job, trigger_id=ident, timezone='America/Los_Angeles', schedule=[rule]))
            cron = '30 10 * * ' + dow
            content = 'nominal slot (cron ' + cron + ' in America/Los_Angeles)'
            digest = hashlib.sha256(content.encode()).hexdigest()
            full = 'CRON_TZ=America/Los_Angeles ' + cron
            self.cloud.append(dict(source='Cloud', key='cloud-' + str(i), job=job, state='active',
                                   schedule=full, prompt_sha=digest))
            self.prompts[ident] = dict(job=job, prompt=content, sha256=digest)
            self.receipts[ident] = dict(job=job, cron=full, sha256=digest, updatedAt='2099-01-01T00:00:00Z')

    def check(self, online=True):
        for name, value in [('native-prompt-updates', self.prompts), ('native-deployment-receipts', self.receipts)]:
            (self.root/(name+'.json')).write_text(json.dumps(value))
        return targets.compare(self.rules, self.catalog, self.cloud if online else [], self.root, online)

    def test_agreeing_old_clocks_reopen_both_engines_even_after_success(self):
        self.assertEqual(self.check(), {})
        for i in range(2):
            self.cloud[i]['schedule'] = self.cloud[i]['schedule'].replace('30 10 ', '30 10,14,18 ')
            self.catalog[i]['schedule'].extend([dict(self.catalog[i]['schedule'][0], at=t, **{'pass': 'x'})
                                               for t in ('14:30', '18:30')])
        alerts = self.check()
        keys = {'cloud-0', 'cloud-1', 'codex-fallback-cs-field-updates', 'codex-fallback-cs-field-updates-other'}
        self.assertEqual(set(alerts), keys)
        db = repairs.connect(':memory:')
        self.addCleanup(db.close)
        snap = dict(at='2026-12-24T14:00:00+00:00', schedule_alerts=alerts)
        for key in keys:
            proof = self.root/'proof'
            proof.write_text('original review')
            repairs.review(db, key, 0, 'watching', proof, 'check output', '2026-12-23T10:00:00+00:00')
        repairs.schedule_alerts(db, snap)
        repairs.schedule_alerts(db, dict(snap, at='2026-12-24T15:00:00+00:00'))
        for key in keys:
            item = repairs.state(db, key)
            self.assertEqual(item['status'], 'open')
            self.assertEqual(item['new'], 1)
            self.assertIn('schedule-target', item['signals'][0])
        self.assertEqual(len(self.check(online=False)), 2)

    def test_each_copy_and_owner_checked_independently(self):
        self.assertEqual(self.check(False), {})
        self.cloud[1]['state'] = 'disabled'
        self.catalog[0]['timezone'] = 'UTC'
        self.assertEqual(set(self.check()), {'cloud-1', 'codex-fallback-cs-field-updates'})
        self.catalog[0]['timezone'] = 'America/Los_Angeles'
        self.cloud[1]['state'] = 'active'
        self.catalog[1]['schedule'][0]['days'] = [0, 2]
        self.assertEqual(set(self.check()), {'codex-fallback-cs-field-updates-other'})
        self.catalog[1]['schedule'][0]['days'] = [0, 2, 3, 5, 6]
        self.cloud[1]['prompt_sha'] = 'changed'
        self.assertEqual(set(self.check()), {'cloud-1'})
        self.prompts['trigger-0']['prompt'] = 'cron 30 10,14,18 * * 2,5 in America/Los_Angeles'
        self.assertIn('cloud-0', self.check())
        self.assertNotIn('trigger-', str(self.check()))

    def test_missing_deployment_and_missing_plan_are_visible(self):
        del self.receipts['trigger-1']
        self.assertEqual(set(self.check()), {'cloud-1'})
        self.catalog.clear()
        self.assertGreaterEqual(len(self.check()), 2)
        with self.assertRaises(ValueError):
            targets.compare({}, [], [], self.root, True)

    def test_deployment_boundary_midweek_and_no_afternoon_dispatch(self):
        ts = datetime.fromisoformat
        cut = ts('2026-12-24T06:03:00-08:00')
        old = ts('2026-12-23T18:33:00-08:00')
        for key, day in [('cs-field-updates', '25'), ('cs-field-updates-other', '24')]:
            def check(at, last=old):
                return targets.dispatch(self.rules[key], cut, last, ts('2026-12-' + day + 'T' + at + '-08:00'))

            self.assertIsNone(check('10:44'))
            self.assertEqual(check('10:45'), 'missing-start')
            morning = ts('2026-12-' + day + 'T10:34-08:00')
            self.assertIsNone(check('19:23', morning))
            for hour in ('14', '18'):
                last = ts('2026-12-' + day + 'T' + hour + ':31-08:00')
                self.assertEqual(check('19:23', last), 'unexpected-start')

    def test_cached_targets_still_checked_during_network_failure(self):
        issues = []
        with patch.object(targets.subprocess, 'run', side_effect=[
                OSError('offline'), unittest.mock.Mock(stdout=json.dumps({'schedule_targets': self.rules}))]) as run:
            self.assertEqual(targets.load(self.root, issues, True), self.rules)
        self.assertEqual(len(issues), 1)
        self.assertEqual(run.call_count, 2)
