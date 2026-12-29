"""Scheduled browser hygiene on synthetic transcripts. No live tabs, profiles or web calls."""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/scheduled-skill-audit/scripts'))
import browser_cleanup as cleanup
import receipts


class BrowserProof(unittest.TestCase):
    def test_chrome_batch_and_safari_without_inspecting_pages(self):
        self.assertTrue(cleanup.opens('mcp__claude-in-chrome__tabs_context_mcp', {'createIfEmpty': True}))
        self.assertTrue(cleanup.opens('mcp__claude_browser__browser_batch', {
            'actions': [dict(name='navigate', input=dict(newTab=True))]}))
        self.assertTrue(cleanup.opens('exec', "osascript archive/safari27.scpt"))
        self.assertTrue(cleanup.opens('Bash', dict(command='open -gj -a Safari')))
        self.assertTrue(cleanup.opens('js', dict(code='await cua.createBrowserTab("chrome", uri)')))
        self.assertFalse(cleanup.opens('mcp__claude-in-chrome__tabs_context_mcp', {'createIfEmpty': False}))
        self.assertFalse(cleanup.opens('js', dict(code='await cua.getApp("Safari")')))
        self.assertFalse(cleanup.opens('web_search', dict(query='open tabs')))

    def test_only_a_balanced_private_receipt_counts(self):
        good = dict(opened=2, closed=1, kept=1, reason='unsaved')
        self.assertTrue(cleanup.valid(good))
        self.assertTrue(cleanup.valid(dict(opened=1, closed=1, kept=0)))
        for wrong in (None, {}, dict(good, reason='review'), dict(good, kept=True),
                      dict(good, opened=1), dict(good, closed=-1)):
            self.assertFalse(cleanup.valid(wrong))

    def test_job_identity_time_and_helper_failure(self):
        at = datetime(2026, 12, 29, 15, 0, tzinfo=timezone.utc)
        earlier, later = at-timedelta(seconds=5), at+timedelta(seconds=5)
        job = dict(name='scheduled', key='mac-scheduled')
        def record(proof, time=later, target='scheduled'):
            return json.dumps(dict(event='verify', run_id='r', targets=[target], ts=time.isoformat(),
                                   browser_cleanup=proof))
        proof = dict(opened=2, closed=2, kept=0)
        with tempfile.TemporaryDirectory() as d:
            parent = Path(d)/'parent'
            helper = Path(d)/'helper'
            parent.write_text(json.dumps(dict(type='response_item', timestamp=later.isoformat(),
                payload=dict(type='function_call_output', output='createBrowserTab("private")'))))
            helper.write_text(json.dumps(dict(type='assistant', timestamp=at.isoformat(), message=dict(
                content=[dict(type='tool_use', name='mcp__claude-in-chrome__navigate',
                              input=dict(newTab=True, url='private'))]))))
            runs = [(job['key'], earlier.timestamp()*1000, later.timestamp()*1000, [parent, helper])]
            def read(*events):
                with patch.object(cleanup, 'sessions', return_value=runs), \
                     patch.object(receipts, 'events', return_value=events), \
                     patch.object(receipts, 'prior_reviews', return_value=[]):
                    return list(receipts.ledger([job], earlier, check_browser=True))
            self.assertEqual(read(record(proof)), [])
            alert = [('mac-scheduled', at.isoformat(), 'browser-cleanup-missing', True)]
            self.assertEqual(read(record(proof, earlier), record(proof, target='other')), alert)
            self.assertIn('browser-cleanup-review', {r[2] for r in read(record(dict(proof, closed=0)))})
            helper.write_text(json.dumps(dict(type='response_item', timestamp=at.isoformat(),
                payload=dict(type='function_call', name='js', arguments=json.dumps(
                    dict(code='await cua.createBrowserTab("chrome", uri)'))))))
            self.assertEqual(read(), alert)
            helper.write_text('')
            self.assertEqual(read(), [])


if __name__ == '__main__':
    unittest.main()
