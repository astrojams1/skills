import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/scheduled-skill-audit/scripts'))
import commitments as c


class Commitments(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = c.repairs.connect(Path(folder.name)/'test.db')
        self.addCleanup(self.db.close)
        c.setup(self.db)
        self.now = datetime(2026, 12, 29, 2, tzinfo=timezone.utc)
        self.proof = Path(folder.name)/'proof'
        self.proof.write_text('verified on source')
        self.watch = Path(folder.name)/'reviews.jsonl'
        self.watch.write_text('')
        self.db.execute("INSERT INTO registered VALUES('owner')")
        self.item = dict(id='photos', action='inspect originals', owner='owner', state='prepared',
                         source='run:42', check='2026-12-30T11:00-08:00', due='2026-12-30T17:00-08:00')

    def record(self, items, **kw):
        c.record(self.db, dict(task='owner', proof=str(self.proof), outcome='reviewed', items=items, **kw), self.now)

    def test_green_runs_are_reviewed_and_dont_clear_work(self):
        for i, result in enumerate(['cloud-succeeded','thread-completed','ledger-ok']):
            c.repairs.add(self.db, [('owner', (self.now+timedelta(minutes=i)).isoformat(), result, False)], self.now)
            c.collect(self.db, self.now, self.watch)
            refs = c.pending(self.db,'owner')
            self.assertEqual(len(refs),1)
            self.record([self.item] if not i else [], batch=c.batch(refs))
        self.assertFalse(c.report(self.db,self.now)['work'])
        self.assertIn('late', c.report(self.db,self.now+timedelta(days=3))['work']['owner/photos']['why'])

    def test_disappearing_owner_and_proof(self):
        self.record([self.item])
        self.db.execute('DELETE FROM registered')
        self.proof.unlink()
        self.assertEqual(c.report(self.db,self.now)['work']['owner/photos']['why'], ['missing proof','missing owner'])

    def test_partial_answer_and_race(self):
        self.record([self.item, dict(self.item,id='answers',state='waiting',dependency='subject')])
        with self.assertRaises(ValueError):
            self.record([dict(self.item,state='delivered',version=1,receipt='done')])
        self.record([dict(self.item,state='delivered',version=1,receipt='msg:abc123')])
        with self.assertRaises(ValueError):
            self.record([dict(self.item,version=1)])
        self.assertEqual(list(c.report(self.db,self.now+timedelta(days=4))['work']),['owner/answers'])

    def test_stale_batch_and_missing_dependency(self):
        c.capture(self.db,'owner','ref','yesterday')
        b = c.batch(['ref'])
        c.capture(self.db,'owner','another','today')
        with self.assertRaises(ValueError):
            self.record([], batch=b)
        for bad in [dict(self.item,state='waiting'),dict(self.item,check='2027-02-01T19:00Z')]:
            with self.assertRaises(ValueError):
                self.record([bad])

    def test_source_removal_never_proves_delivery(self):
        part = dict(self.item,owner='inbox-processor',due='2026-12-30',check='2026-12-29')
        data = dict(threads=[dict(thread='t',items=[part])])
        c.sync(self.db,data,self.now)
        self.assertEqual(c.sync(self.db,dict(threads=[]),self.now),['cs/t/photos'])
        part.update(state='delivered',receipt='msg:abcd')
        self.assertFalse(c.sync(self.db,dict(threads=[],closed=data['threads']),self.now))
        self.assertEqual(len(c.pending(self.db,c.OWNERS['inbox-processor'])),2)
        self.assertFalse(c.report(self.db,self.now)['work'])


if __name__ == '__main__':
    unittest.main()
