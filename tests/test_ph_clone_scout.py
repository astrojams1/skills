"""No network, keychain or real mail. Exercise the report, the sender boundary and the Inbox receipt."""
import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/ph-clone-scout/scripts'))
import report as scout

SUNDAY = dt.datetime(2026, 12, 20, 3, 50, tzinfo=scout.PACIFIC)
WEEK = '2026-12-14'


def fixture(picks=0):
    rows = [dict(name=f'Lead {n}', slug=f'lead-{n}', idea='A paid job.', blocker='A rival does it.',
                 test='Check what buyers still do by hand.') for n in range(3)]
    return dict(monday=WEEK, coverage_ok=True, picks=rows[:picks], near_misses=rows[picks:])


class Mailbox:
    def __init__(self):
        self.owner = scout.OWNER
        self.stored = False
        self.labels = ['SENT', 'UNREAD', 'Claude']
        self.writes = []
        self.title = scout.subject(dt.date.fromisoformat(WEEK))

    def __call__(self, path, add_inbox=False):
        if path == 'profile':
            return {'emailAddress': self.owner}
        if path.startswith('messages?labelIds='):
            return {'messages': [{'id': 'aaa'}]}
        if path.startswith('messages?q='):
            return {'messages': [{'id': 'bbb'}] if self.stored else []}
        if add_inbox:
            self.writes.append(path)
            self.labels.append('INBOX')
            return {}
        headers = {'From': f'Owner <{self.owner}>', 'To': self.owner, 'Subject': self.title}
        return dict(labelIds=self.labels.copy(), threadId='bbb', internalDate='1797767400000',
                    payload={'headers': [dict(name=k, value=v) for k, v in headers.items()]})


class Reports(unittest.TestCase):
    def test_all_counts(self):
        for count in range(4):
            mail = scout.report(fixture(count))
            self.assertEqual(set(mail), {'to', 'subject', 'body'})
            self.assertEqual(mail['to'], scout.OWNER)
            self.assertEqual(mail['subject'], 'Product Hunt clone picks, week of Dec 14')
            self.assertEqual(mail['body'].count('https://www.producthunt.com/products/'), 3)
            self.assertEqual(mail['body'].count('A rival does it.'), 3 - count)
            self.assertEqual(mail['body'].count('Check what buyers'), 3 - count)
            self.assertEqual('Near-misses' in mail['body'], count < 3)
            self.assertEqual('Picks\n' in mail['body'], count > 0)

    def test_no_padding_or_blank_rejections(self):
        data = dict(fixture(), near_misses=[])
        with self.assertRaises(ValueError):
            scout.report(data)
        data['no_close_calls'] = 'The calendar tools all ship the feature for free.'
        self.assertIn('calendar', scout.report(data)['body'])
        for bad in [dict(data, coverage_ok=False), dict(data, monday='2026-12-15'),
                    dict(data, no_close_calls='astrojams1+office@gmail.com')]:
            with self.assertRaises(ValueError):
                scout.report(bad)

    def setUp(self):
        self.mail = Mailbox()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = patch.object(scout, 'HOME', Path(tmp.name))
        home.start()
        self.addCleanup(home.stop)
        self.state = scout.HOME / 'state.json'
        self.state.write_text(json.dumps({'deliveries': {'2026-11-30': {}}, 'keep': 42}))
        sender = patch.object(scout, 'sender', return_value=b'{"id":"bbb","html":true,"labeled":true}')
        self.send = sender.start()
        self.addCleanup(sender.stop)

    def test_archive_repaired_once(self):
        result = scout.deliver(fixture(1), self.mail, SUNDAY)
        self.assertTrue(result['inbox'])
        self.assertEqual(self.mail.writes, ['messages/bbb/modify'])
        self.assertEqual(set(self.mail.labels), {'SENT', 'UNREAD', 'Claude', 'INBOX'})
        state = json.loads(self.state.read_text())
        self.assertEqual(state['keep'], 42)
        self.assertIn('2026-11-30', state['deliveries'])
        self.assertEqual(state['deliveries'][WEEK]['message_id'], 'bbb')
        self.assertFalse(scout.deliver(fixture(), self.mail, SUNDAY)['sent'])
        self.send.assert_called_once_with(scout.report(fixture(1)), dry=False)

    def test_no_changes_to_existing_inbox(self):
        self.mail.labels.append('INBOX')
        scout.deliver(fixture(), self.mail, SUNDAY)
        self.assertEqual(self.mail.writes, [])

    def test_prior_send_and_uncertain_send(self):
        self.mail.stored = True
        self.assertFalse(scout.deliver(fixture(), self.mail, SUNDAY)['sent'])
        self.send.assert_not_called()
        self.mail.stored = False
        self.send.side_effect = TimeoutError
        with self.assertRaisesRegex(RuntimeError, 'unconfirmed'):
            scout.deliver(fixture(), self.mail, SUNDAY)
        self.send.assert_called_once()
        self.assertNotIn(WEEK, json.loads(self.state.read_text())['deliveries'])

    def test_stop_before_send(self):
        with self.assertRaises(ValueError):
            scout.deliver(fixture(), self.mail, SUNDAY - dt.timedelta(days=1))
        with self.assertRaises(ValueError):
            scout.deliver(dict(fixture(), monday='2026-12-07'), self.mail, SUNDAY)
        with patch.object(scout, 'find_sent', side_effect=TimeoutError), self.assertRaises(TimeoutError):
            scout.deliver(fixture(), self.mail, SUNDAY)
        self.mail.owner = 'another@example.org'
        with self.assertRaises(ValueError):
            scout.deliver(fixture(), self.mail, SUNDAY)
        self.send.assert_not_called()

    def test_wrong_receipt_never_relabels(self):
        self.mail.title = 'Other mail'
        with self.assertRaises(ValueError):
            scout.deliver(fixture(), self.mail, SUNDAY)
        self.assertEqual(self.mail.writes, [])
        self.assertNotIn(WEEK, json.loads(self.state.read_text())['deliveries'])


if __name__ == '__main__':
    unittest.main()
