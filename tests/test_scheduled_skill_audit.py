import importlib.util
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch


def script(name, skill='scheduled-skill-audit'):
    path = Path(__file__).resolve().parents[1] / 'skills' / skill / 'scripts' / (name+'.py')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


audit = script('audit')
quality = script('quality')
marketing = script('marketing')
maker = script('create-short', 'app-marketing')


class TestAudit(unittest.TestCase):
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
        snap = dict(issues=[], records=[dict(key='a', state='active', job='marketing')])
        def events():
            return [json.dumps(dict(agent='codex', run_id=i, event=e))
                    for i in ('before','after') for e in ('start','action','verify','end')]
        row = dict(key='a', role='lead', mode='no-op', result='done', evidence='receipt', runs=['before'],
                   changed=True, next='recheck')
        self.assertIn('a missing replay', audit.verify(snap, [row], events())['issues'])
        row.update(metric='sales', replay='sample', finding='miss', test_override='clock',
                   after='test link', mode='replay')
        self.assertTrue(audit.verify(snap, [row], events())['issues'])
        row['runs'].append('after')
        self.assertFalse(audit.verify(snap, [row], events())['issues'])
        for notes in ([], [row, row]):
            self.assertTrue(audit.verify(snap, notes, events())['issues'])
        self.assertTrue(audit.verify(snap, [row], [])['issues'])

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

    def test_empty_caption_read_is_not_success(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            result = folder / 'parent-legibility.json'
            for words in ([], [{'ratio': 3}], [{'ratio': 6}]):
                with patch.object(maker.subprocess, 'run', side_effect=lambda *a, **kw: result.write_text(json.dumps(words))), \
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


if __name__ == '__main__':
    unittest.main()
