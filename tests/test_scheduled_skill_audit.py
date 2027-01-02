import importlib.util
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch


def script(name, skill='scheduled-skill-audit'):
    path = Path(__file__).resolve().parents[1] / 'skills' / skill / 'scripts' / (name+'.py')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    with patch.object(sys, 'path', [str(path.parent)] + sys.path):
        spec.loader.exec_module(module)
    return module


audit = script('audit')
quality = script('quality')
marketing = script('marketing')
maker = script('create-short', 'app-marketing')


class TestAudit(unittest.TestCase):
    def test_cloud_outage_does_not_invent_missing_jobs(self):
        import subprocess
        catalog = {'jobs': [{'id': 'hosted', 'trigger_id': 'remote'}, {'id': 'local'}]}
        failure = subprocess.CalledProcessError(77, ['private'], stderr='private')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'marketing-orchestration').mkdir()
            (root/'marketing-orchestration/catalog.json').write_text(json.dumps(catalog))
            with patch.object(audit.code_red, 'routes', return_value=[]), \
                    patch.object(audit, 'check_schedules', return_value={}), patch.object(audit, 'PRIVATE', root), \
                    patch.object(audit, 'mac', return_value=[]), \
                    patch.object(audit, 'automations', return_value=[{'model': 'test'}]), \
                    patch.object(audit, 'workers', return_value=[]), \
                    patch.object(audit.subprocess, 'run') as call:
                call.side_effect = failure
                issues = audit.inventory(registrations_only=True)['issues']
                self.assertEqual(issues, ['Cloud inventory unavailable. Claude CLI is signed out.',
                                          'Reconcile marketing registration local'])
                failure.returncode = 1
                issues = audit.inventory(registrations_only=True)['issues']
                self.assertIn('CalledProcessError', issues[0])
                self.assertNotIn('private', str(issues))
                call.side_effect = None
                call.return_value.stdout = json.dumps([dict(source='Cloud', state='disabled', name='other')])
                self.assertIn('Reconcile marketing registration hosted',
                              audit.inventory(registrations_only=True)['issues'])

    def test_cloud_loss_and_return_each_wake_the_owner_once(self):
        repairs = script('repairs')
        db = repairs.connect(':memory:')
        self.addCleanup(db.close)
        key = 'codex-hourly-recovery'
        stamp = lambda n: f'2026-12-10T00:00:0{n}+00:00'
        lost = ['Cloud inventory unavailable. Claude CLI is signed out.']
        def check(n, issues, cloud=True):
            rows = [dict(key='remote', source='Cloud', state='active')] if cloud else []
            snap = dict(at=stamp(n), records=rows, codex=[], issues=issues)
            repairs.cloud_access(db, snap, issues)
            return repairs.state(db, key)

        self.assertEqual(check(0, [])['status'], 'unreviewed')
        repairs.reconcile(db, [], stamp(0))
        first = check(1, lost, False)
        self.assertEqual(first['signals'], ['cloud-signed-out'])
        self.assertEqual(check(2, lost, False)['through'], first['through'])
        self.assertEqual(check(3, ['incomplete'])['through'], first['through'])
        self.assertEqual(check(4, [], False)['through'], first['through'])
        with tempfile.TemporaryDirectory() as tmp:
            proof = Path(tmp)/'proof'
            proof.write_text('still unavailable')
            repairs.review(db, key, first['through'], 'blocked', proof, 'wait for access', stamp(4))
            self.assertEqual(check(5, lost, False)['status'], 'blocked')
            restored = check(6, [])
            self.assertEqual(restored['signals'], ['cloud-read-restored'])
            self.assertEqual(repairs.cloud_window(db), dict(since=stamp(0), lost=stamp(1), restored=stamp(6)))
            self.assertEqual(check(7, [])['through'], restored['through'])
            self.assertEqual(check(2, lost, False)['through'], restored['through'])
            self.assertEqual(check(8, lost, False)['new'], 2)
            self.assertEqual(repairs.cloud_window(db)['lost'], stamp(8))
            self.assertIsNone(repairs.cloud_window(db)['restored'])

    def test_cloud_requires_both_underlying_model_settings(self):
        job = dict(source='Cloud', state='active', name='demo', model='opus')
        for pins in ([], ['opus'], ['opus', None], [None, 'opus']):
            self.assertTrue(list(audit.model_issues([dict(job, other_models=pins)], [])))
        self.assertFalse(list(audit.model_issues([dict(job, other_models=['opus', 'opus'])], [])))

    def test_cli_inventory_reads_installed_worker_pin(self):
        import plistlib
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runner = root/'run-hourly-recovery.py'
            runner.write_text('["--model", "test"]')
            launch = dict(ProgramArguments=[str(runner)], StartCalendarInterval=dict(Minute=5))
            (root/'com.astro.marketing-handoff-recovery.plist').write_bytes(plistlib.dumps(launch))
            for name in ('hourly-recovery.md', 'native-standby.md', 'codex-worker-protocol.md'):
                (root/name).write_text('test')
            job = dict(id='example', prompt='run', surplus_prompt='extra', schedule=[])
            rows = list(script('runners').workers(root, root, root, [job]))
            self.assertEqual([r['model'] for r in rows], ['test', 'gpt-6.3-astra', 'gpt-6.3-astra'])

    def test_model_sources_and_limits(self):
        rules = script('schedule_rules')
        header = '---\nname: demo\ndescription: Job\nmodel: "claude-opus-5-5"\n---\n'
        self.assertEqual(rules.mac_model(header), 'claude-opus-5-5')
        self.assertFalse(rules.mac_model('body\nmodel: example'))
        demo = dict(state='active', name='demo', model='claude-opus-5-5')
        self.assertFalse(list(rules.model_issues([demo], [])))
        for val in ['claude-fable-5-2[1m]', 'Fable 5.2', 'fable', 'inherit', 'auto', '', None]:
            self.assertTrue(list(rules.model_issues([dict(demo, model=val)], [])), val)
        hook = dict(demo, state='no schedule', webhooks=1, other_models=['claude-fable-5-2'])
        self.assertTrue(any('Fable' in x for x in rules.model_issues([hook], [])))
        self.assertTrue(list(rules.model_issues([], [dict(demo, model='Fable 5.2')])))
        hints = rules.hints('Only 2 items\nwait for the owner\n--model=claude-fable-5-2')
        self.assertEqual(hints, {'limit': [1], 'approval': [2], 'model': [3]})
        self.assertEqual(rules.hints('No Fable 5.2 for scheduled jobs.'), {})

    def test_history_only_reports_new_scheduled_use(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = root / 'a/b'
            path.mkdir(parents=True)
            start = datetime(2026, 1, 1, tzinfo=timezone.utc)
            for i, job in enumerate(['old', None, 'recent']):
                data = dict(model='claude-fable-5-2', scheduledTaskId=job,
                            createdAt=(start.timestamp()+i)*1000, prompt='private')
                (path / f'local_{i}.json').write_text(json.dumps(data))
            rows = list(audit.fable_sessions(root, start))
            self.assertEqual(rows, [dict(name='recent', at='2026-01-01T00:00:02+00:00')])

    def test_mac_registry_overrides_header(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = root / 'claude-code-sessions/new/scheduled-tasks.json'
            path.parent.mkdir(parents=True)
            prompt = root / 'SKILL.md'
            prompt.write_text('---\nname: demo\ndescription: Job\nmodel: claude-opus-5-5\n---\n')
            task = dict(id='demo', enabled=True, fireAt=1900000000000, filePath=str(prompt),
                        model='claude-fable-5-2')
            path.write_text(json.dumps(dict(scheduledTasks=[task])))
            row = list(audit.mac(root, []))[0]
            self.assertEqual(row['model'], task['model'])
            self.assertTrue(list(audit.model_issues([row], [])))

    def test_newer_disabled_and_missing_paths(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = root / 'claude-code-sessions/a/b/scheduled-tasks.json'
            path.parent.mkdir(parents=True)
            task = dict(id='demo', enabled=True, fireAt=1900000000000, filePath=str(root/'absent'))
            path.write_text(json.dumps(dict(scheduledTasks=[task])))
            issues = []
            self.assertTrue(list(audit.mac(root, issues))[0]['once'])
            self.assertTrue(issues)
            newer = root / 'claude-code-sessions/b/c/scheduled-tasks.json'
            newer.parent.mkdir(parents=True)
            newer.write_text(json.dumps(dict(scheduledTasks=[dict(task, enabled=False)])))
            self.assertEqual([r['state'] for r in audit.mac(root, [])], ['disabled'])

    def test_receipt_is_insufficient_and_fix_must_rerun(self):
        snap = dict(at='2020-01-01T00:00:00+00:00', issues=[], records=[dict(key='a', state='active', job='marketing')])
        def events():
            return [json.dumps(dict(agent='codex', run_id=i, event=e, targets=['a'], status='ok',
                                    ts='2020-01-01T00:00:00+00:00'))
                    for i in ('before','after') for e in ('start','action','verify','end')]
        row = dict(key='a', role='lead', mode='no-op', result='done', evidence='receipt', runs=['before'],
                   changed=True, next='recheck')
        self.assertIn('a missing replay', audit.verify(snap, [row], events(), snap)['issues'])
        row.update(metric='sales', replay='sample', finding='miss', test_override='clock',
                   after='test link', mode='replay')
        self.assertTrue(audit.verify(snap, [row], events(), snap)['issues'])
        row['runs'].append('after')
        self.assertFalse(audit.verify(snap, [row], events(), snap)['issues'])
        for notes in ([], [row, row]):
            self.assertTrue(audit.verify(snap, notes, events(), snap)['issues'])
        self.assertTrue(audit.verify(snap, [row], [], snap)['issues'])

        for field, value in [('targets', ['another']), ('ts', '2019-01-01T00:00:00Z'), ('status', 'failed')]:
            bad = [json.dumps(dict(json.loads(e), **{field: value})) for e in events()]
            self.assertTrue(audit.verify(snap, [row], bad, snap)['issues'])
        row['runs'].append('after')
        self.assertTrue(audit.verify(snap, [row], events(), snap)['issues'])

    def test_inventory_deltas_and_mid_run_jobs(self):
        original = dict(at='2020-01-01T00:00:00Z', issues=[], skills=[], prompt_files_only=[],
                        records=[dict(key='a', name='old', state='active'), dict(key='gone', state='disabled')],
                        codex=[dict(key='runner', name='one', status='ACTIVE', model='old')])
        new = dict(original, records=[dict(key='a', name='new', state='disabled'),
                                     dict(key='hook', name='New outreach', state='no schedule', webhooks=1),
                                     dict(key='off', name='Paused', state='disabled', webhooks=1)],
                   codex=[dict(key='runner', name='two', status='PAUSED', model='new')])
        diff = audit.changes(original, new)
        self.assertEqual(diff['records']['changed'], {'a': ['name', 'state']})
        self.assertEqual(diff['records']['removed'], ['gone'])
        self.assertEqual(diff['records']['added'], ['hook', 'off'])
        self.assertEqual(diff['codex']['changed']['runner'], ['model','name','status'])
        self.assertEqual([r['key'] for r in audit.template(new)], ['hook'])
        self.assertTrue(audit.template(new)[0]['marketing'])
        self.assertIn('hook missing', audit.verify(new, [], [], original)['issues'])
        self.assertEqual(audit.changes(original, dict(new, issues=['gap'])), {'incomplete': True})

    def test_both_engines_and_workers_need_distinct_proof(self):
        snap = dict(at='2020-01-01T00:00:00Z', issues=[],
                    records=[dict(key='mac-one', name='job', state='active')],
                    codex=[dict(key='one', status='ACTIVE', name='job', rrule='daily'),
                           dict(key='two', status='ACTIVE', name='job', kind='heartbeat'),
                           dict(key='worker', source='Codex CLI', status='ACTIVE', name='fallback'),
                           dict(key='off', status='PAUSED', name='off')])
        rows = audit.template(snap)
        self.assertEqual([r['key'] for r in rows], ['mac-one', 'codex-one', 'codex-two', 'codex-worker'])
        events = []
        for row in rows:
            k = row['key']
            row.update(role='review', mode='replay', result='ok', next='watch', evidence=['log'], runs=[k])
            events.extend(json.dumps(dict(run_id=k, targets=[k], agent='codex', event=e,
                                          ts=snap['at'], status='ok')) for e in ('start','action','verify','end'))
        self.assertEqual(audit.verify(snap, rows, events, snap)['issues'], [])
        for row in rows:
            checked = audit.verify(snap, [n for n in rows if n != row], events, snap)
            self.assertIn(row['key']+' missing', checked['issues'])
        new = dict(snap, codex=[dict(snap['codex'][0], rrule='weekly'), *snap['codex'][1:]])
        self.assertIn('definition changed', str(audit.verify(new, rows, events, snap)['issues']))
        self.assertTrue(list(audit.model_issues([], [dict(name='cron', status='ACTIVE', model=None)])))

    def test_repair_history_survives_success_reopens_and_fences_stale_review(self):
        repairs = script('repairs')
        with tempfile.TemporaryDirectory() as tmp:
            proof = Path(tmp)/'proof'
            proof.write_text('replay')
            db = repairs.connect(Path(tmp)/'history.sqlite')
            self.addCleanup(db.close)
            key = 'codex-task'
            stamp = lambda n: f'2026-12-10T00:00:0{n}+00:00'
            since = audit.timestamp(stamp(0))
            snap = dict(records=[], codex=[dict(key='task', status='ACTIVE', name='a')],
                        at=stamp(0), issues=[])
            first = [(key, stamp(1), 'failed', True), (key, stamp(2), 'ok', False)]
            repairs.add(db, first, since)
            repairs.add(db, first, since)
            self.assertEqual(repairs.state(db, key)['new'], 2)
            self.assertEqual(repairs.state(db, key)['status'], 'open')
            self.assertEqual(repairs.check_reviews(db, snap, snap, [])['missing'], [key])
            with self.assertRaises(ValueError):
                repairs.review(db, key, 2, 'verified', proof, 'check', stamp(3))
            repairs.review(db, key, 2, 'watching', proof, 'next run', stamp(3))
            self.assertFalse(repairs.report(db, snap, brief=True)['items'])
            self.assertEqual(repairs.check_reviews(db, snap, snap, [])['missing'], [])
            changed = dict(snap, at=stamp(4), codex=[dict(snap['codex'][0], rrule='other')])
            self.assertEqual(repairs.check_reviews(db, snap, changed, [])['missing'], [key])
            repairs.add(db, [(key, stamp(4), 'ok', False)], since)
            self.assertEqual(repairs.state(db, key)['status'], 'check-outcome')
            with self.assertRaises(ValueError):
                repairs.review(db, key, 2, 'verified', proof, 'check', stamp(5))
            repairs.review(db, key, 3, 'verified', proof, 'watch', stamp(5))
            repairs.review(db, key, 3, 'blocked', proof, 'receipt', stamp(5))
            repairs.add(db, [(key, stamp(6), 'cloud-running', False)], since)
            self.assertFalse(repairs.report(db, snap, brief=True)['items'])
            repairs.add(db, [(key, stamp(7), 'cloud-succeeded', False)], since)
            self.assertEqual(repairs.report(db, snap, brief=True)['items'][0]['status'], 'check-dependency')
            self.assertEqual(repairs.check_reviews(db, snap, snap, [])['missing'], [key])
            repairs.review(db, key, 5, 'blocked', proof, 'receipt', stamp(8))
            self.assertFalse(repairs.report(db, snap, brief=True)['items'])
            repairs.add(db, [(key, stamp(9), 'failed', True)], since)
            self.assertEqual(repairs.state(db, key)['status'], 'open')
            self.assertEqual(repairs.report(db, dict(snap,codex=[]), brief=True)['items'][0]['active'], False)

    def test_real_waste_is_actionable_and_replays_are_separate(self):
        receipts = script('receipts')
        task = dict(key='mac-test', name='test')
        rows = [dict(run_id=r, event='end', targets=['mac-test'], status=s, ts='2026-12-10T00:00:00Z')
                for r, s in [('old-test', 'partial'), ('new-test', 'failed'), ('real', 'ok')]]
        rows[-1]['metrics_after'] = {'waste': 2}
        rows.insert(0, dict(run_id='new-test', event='start', operation='isolated-replay'))
        with patch.object(receipts, 'prior_reviews', return_value=[(None, [dict(runs=['old-test'])])]), \
             patch.object(receipts, 'events', return_value=map(json.dumps, rows)):
            self.assertEqual(list(receipts.ledger([task], None)),
                             [('mac-test', rows[-1]['ts'], 'ledger-waste', True)])

    def test_partial_review_is_not_a_failure_of_each_job_it_read(self):
        receipts = script('receipts')
        tasks = [dict(key='mac-test', name='test'), dict(key='mac-weekly-skill-improvement', name='weekly-skill-improvement'),
                 dict(key='codex-abc', name='Weekly scheduled skill audit')]
        keys = [t['key'] for t in tasks]
        at = '2027-01-02T00:00:00Z'
        rows = [dict(run_id='r', skill='scheduled-skill-audit', event='end', targets=keys, status='partial', ts=at),
                dict(run_id='f', skill='scheduled-skill-audit', event='finding', targets=['mac-test'], status='failed', ts=at),
                dict(run_id='j', skill='other', event='end', targets=['mac-test'], status='partial', ts=at)]

        def read(part):
            with patch.object(receipts, 'prior_reviews', return_value=[]), \
                 patch.object(receipts, 'events', return_value=map(json.dumps, part)):
                return {r[0]: r[2:] for r in receipts.ledger(tasks, None)}
        self.assertEqual(read(rows[:1]), {k: ('ledger-partial', True) for k in keys[1:]})
        self.assertEqual(read(rows[1:2]), {'mac-test': ('ledger-failed', True)})
        self.assertEqual(read(rows[2:]), {'mac-test': ('ledger-partial', True)})

    def test_one_off_departure_and_browser_outcome(self):
        repairs = script('repairs')
        receipts = script('receipts')
        with tempfile.TemporaryDirectory() as tmp:
            db = repairs.connect(Path(tmp)/'history.sqlite')
            self.addCleanup(db.close)
            repairs.reconcile(db, [dict(key='one')], '2026-12-10T00:00:00Z')
            repairs.reconcile(db, [], '2026-12-11T00:00:00Z')
            self.assertEqual(repairs.state(db, 'one')['signals'], ['left-schedule'])
            path = Path(tmp)/'proof'
            event = dict(runner='mac', run_id='a', ts='2026-12-11T00:00:00Z', browser=dict(waste=2),
                         status='ok', agent='codex')
            path.write_text(json.dumps(event))
            self.assertEqual(list(receipts.browser(path)), [
                ('codex-fallback-app-marketing-mac', event['ts'], 'browser-waste', True)])
            path.write_text(json.dumps(event)+'\n'+json.dumps(dict(event, corrects=event['ts'],
                                                                  ts='2026-12-11T01:00:00Z',
                                                                  browser=dict(waste=0))))
            self.assertFalse(list(receipts.browser(path)))

    def test_discover_before_scheduling(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            code = home/'code'
            repo = code/'new'
            src = repo/'.agents/skills/spare/SKILL.md'
            src.parent.mkdir(parents=True)
            src.write_text('one')
            install = home/'.codex/skills/installed'
            install.parent.mkdir(parents=True)
            install.symlink_to(src.parent)
            (src.parent/'loop').symlink_to(src.parent)
            issues = []
            first = audit.skills(home, code, issues)
            self.assertEqual(len(first), 1)
            self.assertEqual(len(first[0]['aliases']), 1)
            cmd = home/'.claude/commands/sub/test.md'
            cmd.parent.mkdir(parents=True)
            cmd.write_text('old command')
            src.write_text('two')
            new = audit.skills(home, code, issues)
            diff = audit.changes(dict(skills=first), dict(skills=new, records=[], codex=[], prompt_files_only=[]))
            self.assertEqual(diff['skills']['added'], [str(cmd.resolve())])
            self.assertEqual(diff['skills']['changed'][str(src.resolve())], ['sha'])
            self.assertFalse(issues)

    def test_new_marketing_project(self):
        job = dict(id='future', repo='/project/brand')
        log = 'skills/future/ledger.jsonl'
        self.assertEqual(marketing.log_path(job, [log, 'runs.jsonl']), log)
        self.assertEqual(marketing.log_path(job, ['runs.jsonl']), 'runs.jsonl')
        with self.assertRaises(ValueError):
            marketing.log_path(job, [log, '.claude/skills/future/LEDGER.md'])
        self.assertEqual(marketing.log_path(dict(job, audit_log='other.jsonl'), ['other.jsonl']), 'other.jsonl')
        self.assertFalse(list(marketing.rows('{"job":"other"}', 'future', 'brand')))

    def test_vegas_slot_survives_a_late_finish_and_nearby_issue(self):
        job = 'vegas-microworks-outreach'
        config = dict(id=job, timezone='UTC', schedule=[dict(at='12:55', days=list(range(7)),
                      coalesce=True, **{'pass':'midday'})], **{'from':'2026-12-01T00:00:00Z'})
        state = {'finished': {job+'/2026-12-29.1255':'ok', job+'/2026-12-30.1255':'ok'}}
        data = [
            dict(at='2026-12-29T13:00Z', run='reply', source='issue 11'),
            dict(at='2026-12-29T13:06Z', run='weekly', source='weekly report'),
            dict(at='2026-12-30T14:03Z', run='midday', source='slot 2026-12-30.1255; row 7'),
            dict(at='2026-12-30T14:08Z', run='midday', source='slot 2026-12-30.1255, attempt 2'),
        ]
        logs = list(marketing.rows('\n'.join(map(json.dumps, data)), job, 'vegas-microworks'))
        report = marketing.measure(config, state, logs, datetime(2026,12,31,tzinfo=timezone.utc))
        self.assertEqual(report['direct_slot_matches'], 1)
        self.assertEqual(report['multiple_direct_logs'], ['2026-12-30.1255'])
        self.assertEqual(report['no_close_log_match'], ['2026-12-29.1255'])
        self.assertEqual(report['time_only_matches'], 0)

    def test_slots_are_not_interchangeable(self):
        config = dict(id='a', timezone='UTC', schedule=[dict(at='04:00', days=list(range(7)),
                      coalesce=True, **{'pass':'reply'})], **{'from':'2026-11-01T00:00:00Z'})
        now = datetime(2026,12,12,5,tzinfo=timezone.utc)
        state = {'finished': {'a/2026-12-10.0400':'ok', 'a/2026-12-11.0400':'superseded',
                              'a/2026-12-12.0400':'ok', 'b/2026-12-09.0400':'ok'}}
        logs = list(marketing.rows('## 2026-12-10T08:20Z | run 0123 | noop\n'
                    '- metrics: nominal_slot=2026-12-10.0400 sends=0\n'
                    '## 2026-12-11T04:20Z | run 0124 | success\n- metrics: sends=28 folded=28\n',
                    'a','cleanstreets'))
        self.assertEqual(len(logs), 1)
        logs.extend([dict(ts='2026-12-11T04:03Z', **{'pass':'webhook'}),
                     dict(ts='2026-12-12T04:10Z', run_id='mc-reply-abc'), dict(ts='2026-12-11T04:05Z', run_id='surplus')])
        r = marketing.measure(config, state, logs, now)
        self.assertEqual((r['due'], r['closed'], r['direct_slot_matches'], r['time_only_matches']), (7,3,1,1))
        self.assertEqual(r['superseded'], r['no_close_log_match'])
        config['schedule'] = [dict(at='05:00', monthdays=[1,15], **{'pass':'site'})]
        self.assertEqual(marketing.measure(config, state, logs, now)['due'], 0)

    def test_carried_calls_not_a_third_stage(self):
        receipts = script("receipts")
        now = datetime(2026,12,29,17,tzinfo=timezone.utc)
        quiet = dict(open=0, reuse=0, verify=0, recovery=0, prevented=0, waste=0)
        row = dict(run_id='shorts', runner='mac', event='end', ts='2026-12-29T16:00Z',
                   browser=quiet, carried_browser=dict(quiet, open=3, reuse=10), native_review=True)
        counts = marketing.browser_counts([row], now.replace(day=22), now)
        self.assertEqual((counts['stages'], counts['carried_windows'], counts['open'], counts['reuse'],
                          counts['native_review']), (1,1,3,10,1))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'ledger.jsonl'
            path.write_text(json.dumps(row))
            self.assertEqual(list(receipts.browser(path)), [
                ('mac-app-marketing-mac',row['ts'],'browser-evidence',True)])
            row['carried_browser']['waste'] = 1
            path.write_text(json.dumps(row))
            self.assertIn(('mac-app-marketing-mac',row['ts'],'browser-waste',True),list(receipts.browser(path)))

    def test_browser_counts_include_late_runs_and_show_missing_evidence(self):
        now = datetime(2026,12,21,17,tzinfo=timezone.utc)
        start = now.replace(day=14)
        event = dict(ts='2026-12-21T16:59Z', run_id='core', status='ok',
                     browser=dict(open=1, reuse=3, recovery=0, verify=1, waste=2, prevented=0, separate=True))
        rows = [event, dict(event, ts='2026-12-12T14:00Z'),
                dict(event, run_id='shorts', browser=None)]
        counts = marketing.browser_counts(rows, start, now)
        self.assertEqual((counts['stages'], counts['unmeasured'], counts['waste'], counts['separate']),
                         (2, 1, 2, 1))
        rows.append(dict(event, ts='2026-12-21T16:59:10Z', corrects=event['ts']))
        self.assertEqual(marketing.browser_counts(rows, start, now), counts)
        key = 'mac-app-marketing-mac'
        snap = dict(at='2020-01-01T00:00:00+00:00', issues=[], records=[dict(key=key, state='active')])
        self.assertIn(key+' missing browser_review', audit.verify(snap, [dict(key=key)], [], snap)['issues'])

    def test_copy_and_cadence(self):
        r = quality.summarize([dict(body='First', followUp='The note'),
                               dict(body='Second', followUp='the  NOTE ')])['fields']
        self.assertEqual(r['body']['largest_group'], 1)
        self.assertEqual(r['followUp']['largest_group'], 2)
        self.assertEqual(r['to']['largest_group'], 0)
        runs = [dict(event=e, created_at='2026-12-12T01:'+m+':00Z', conclusion='success')
                for m,e in [('20','schedule'), ('12','push'), ('05','schedule')]]
        self.assertEqual(quality.cadence(runs)['longest_minutes'], 15)
        self.assertIsNone(quality.cadence([])['last'])

    def test_delivery_day_uses_total_counts(self):
        calls = []
        def get(args):
            calls.append(args[-1])
            return dict(total_count=132 if 'status=success' in args[-1] else 143)
        day = quality.recent('repo', 'clock', datetime(2026, 12, 10, 2, 10, tzinfo=timezone.utc), get)
        self.assertEqual(day['scheduled_starts'], 143)
        self.assertEqual(day['successful'], 132)
        self.assertTrue(all('event=schedule' in x for x in calls))
        self.assertEqual(day['start'], '2026-12-09T02:00:00+00:00')

    def test_empty_caption_read_is_not_success(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            result = folder / 'parent-legibility.json'
            for words in ([], [{'ratio': 3}], [{'ratio': 6}]):
                with patch.object(maker.subprocess, 'run', side_effect=lambda *a, **kw: result.write_text(json.dumps(words)) and
                                  maker.subprocess.CompletedProcess(a, 0)), \
                     patch.object(maker, 'check', return_value='hash'):
                    if not words or words[0]['ratio'] < 4.5:
                        with self.assertRaises(ValueError):
                            maker.confirm_captions(folder, 'hash')
                    else:
                        self.assertEqual(maker.confirm_captions(folder, 'hash')['minimum'], 6)

    def test_creation_only(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)
            cmd = maker.command(f, f / 'out')
            self.assertEqual(cmd[cmd.index('--model')+1], 'gpt-6.3-astra')
            self.assertEqual(cmd[cmd.index('--sandbox')+1], 'workspace-write')
            with self.assertRaises(ValueError):
                maker.check(f)
            for n in ['cut.mp4','script.md','script-review.json','checklist.md','evidence.md']:
                (f / n).write_text('fixture')
            with patch.object(maker.subprocess, 'check_output') as read:
                read.return_value = '{"streams":[{"width":1080,"height":1920}],"format":{"duration":"12"}}'
                self.assertEqual(len(maker.check(f)), 64)
                read.return_value = '{"streams":[{"width":1920,"height":1080}],"format":{"duration":"12"}}'
                with self.assertRaises(ValueError):
                    maker.check(f)


class TestOriginalWork(unittest.TestCase):
    def test_weekly_review_needs_distinct_sources_and_active_job(self):
        from hashlib import sha256
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stamp = '2020-01-01T00:00:00+00:00'
            snap = dict(at=stamp, issues=[], records=[dict(key='job', state='active')])
            def proof(kind, **data):
                path = root / (kind + '.json')
                path.write_text(json.dumps(dict(kind=kind, task='job', checked_at=stamp, **data)))
                return dict(file=path.name, sha256=sha256(path.read_bytes()).hexdigest())
            history = proof('history', basis='job-ledger', record='source', observation='one result',
                            source='campaign', window='this week')
            outcome = proof('outcome', test='follow the handoff', expected='one', actual='one', reader='queue')
            note = dict(key='job', runs=['audit'], mode='replay', changed=False)
            def problems():
                return list(audit.work_review.problems(audit.tasks(snap), [note], root, snap))
            self.assertTrue(problems())
            note['work_review'] = dict(history=history, outcome=outcome, decision='keep',
                                       reason='confirmed', owner='code', comparison='unchanged', next='verify')
            self.assertFalse(problems())
            note.update(changed=True)
            self.assertTrue(problems())
            note.update(changed=False)
            note['work_review']['history'] = outcome
            self.assertTrue(problems())
            note['work_review']['history'] = history
            (root/'history.json').write_text('{}')
            self.assertTrue(problems())
            for basis, record in [('job-ledger', 'audit'), ('unavailable', ''), ('no-run', '')]:
                note['work_review']['history'] = proof('history', basis=basis, record=record, gap='no primary',
                                                       observation='quiet', source='log', window='this week')
                self.assertTrue(problems())
            note['work_review']['decision'] = 'watch'
            self.assertFalse(problems())
            self.assertTrue(list(audit.work_review.problems([dict(key='other')], [note], root, snap)))

    def test_dispatch_with_no_session_cannot_disappear(self):
        from datetime import timedelta
        receipts = script('receipts')
        at = datetime(2026, 12, 15, 10, 53, tzinfo=timezone.utc)
        jobs = [dict(key='mac-demo', source='Mac', last_dispatch=at.isoformat())]
        with tempfile.TemporaryDirectory() as tmp, patch.object(receipts, 'SUPPORT', Path(tmp)):
            def signals(minutes):
                return [i[2] for i in receipts.mac(at - timedelta(days=1), at + timedelta(minutes=minutes), jobs)]
            self.assertEqual(signals(15), [])
            self.assertEqual(signals(61), ['dispatch-without-session'])
            path = Path(tmp)/'Claude/claude-code-sessions/a/b/local_test.json'
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(dict(scheduledTaskId='demo', createdAt=at.timestamp()*1000, completedTurns=1)))
            self.assertEqual(signals(61), ['turn-recorded'])

    def test_missing_target_on_end_is_recovered_from_same_start(self):
        receipts = script('receipts')
        rows = [dict(run_id='one', event='start', targets=['exact']),
                dict(run_id='other', event='end', ts='other', status='failed'),
                dict(run_id='one', event='finding', ts='flag', status='running'),
                dict(run_id='one', event='end', ts='finish', status='partial')]
        with patch.object(receipts, 'prior_reviews', return_value=[]), \
             patch.object(receipts, 'events', return_value=map(json.dumps, rows)):
            self.assertEqual(list(receipts.ledger([dict(key='exact', name='name')], None)),
                             [('exact', 'flag', 'ledger-running', True),
                              ('exact', 'finish', 'ledger-partial', True)])

    def test_hourly_subchecks_can_fail_after_the_worker_completes(self):
        receipts = script('receipts')
        rows = [dict(started_at='old', status='completed'),
                dict(started_at='ok', status='completed', schedule_scan='ok', followup='current'),
                dict(started_at='ready', status='completed', schedule_scan='ok', followup='pending source'),
                dict(started_at='timeout', status='completed', schedule_scan='ok', followup='partial'),
                dict(started_at='both', status='completed', schedule_scan='partial', followup='partial source'),
                dict(started_at='error', status='failed', schedule_scan='unavailable', followup='failed')]
        with tempfile.TemporaryDirectory() as root, patch.object(receipts, 'PRIVATE', Path(root)):
            folder = Path(root)/'marketing-orchestration/worker-runtime'
            folder.mkdir(parents=True)
            (folder/'hourly-recovery.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
            (folder/'scheduler.json').write_text('{"recent":[]}')
            actual = list(receipts.workers())
        self.assertEqual([(at, status) for key, at, status, alert in actual if alert],
                         [('timeout', 'followup-partial'), ('both', 'schedule-partial'),
                          ('both', 'followup-partial'), ('error', 'failed'),
                          ('error', 'schedule-unavailable'), ('error', 'followup-failed')])
        self.assertEqual(sum(status == 'completed' for _, _, status, _ in actual), 5)
        self.assertEqual({key for key, *_ in actual}, {'codex-hourly-recovery'})


if __name__ == '__main__':
    unittest.main()
