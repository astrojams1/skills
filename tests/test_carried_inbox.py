import gzip
import json
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
begin = runpy.run_path(str(ROOT / 'skills/app-marketing/scripts/start_inbox.py'))['begin']


class Inbox(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'events.jsonl'
        self.core = 'mkt-mac-20261230T133546Z'
        self.ledger = {'ROOT': self.path.parent, 'append': self.append}

    def append(self, row):
        with self.path.open('a') as out:
            print(json.dumps(row), file=out)

    def test_wait_for_start_then_resume_without_repeating(self):
        row = begin(self.core, 'claude', self.ledger)
        start = json.loads(self.path.read_bytes())
        self.assertEqual((start['event'], start['run_id']), ('start', row['run_id']))
        self.assertIn('instagram_direct', row['url'])
        self.assertEqual(begin(self.core, 'claude', self.ledger)['state'], 'resume')
        self.assertEqual(len(self.path.read_text().splitlines()), 1)
        with self.assertRaises(ValueError):
            begin(self.core, 'codex', self.ledger)
        self.append(dict(start, event='end'))
        with gzip.open(self.path.parent / 'events-20261230T135000Z-abc.jsonl.gz', 'wb') as f:
            f.write(self.path.read_bytes())
        self.path.unlink()
        done = begin(self.core, 'claude', self.ledger)
        self.assertEqual(done['state'], 'ended')
        self.assertNotIn('url', done)
        self.assertFalse(self.path.exists())

    def test_no_address_if_the_start_fails(self):
        with self.assertRaises(OSError):
            begin(self.core, 'codex', dict(self.ledger, append=lambda _: self.path.read_bytes()))
        with self.assertRaises(ValueError):
            begin('mkt-cloud-20261230T133546Z', 'codex', self.ledger)


if __name__ == '__main__':
    unittest.main()
