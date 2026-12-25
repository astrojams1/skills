import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'skills/app-release/scripts'))
from check_daily_ledger import problems, records

RUN = 'app-review-daily-20250101T010100Z'
SITE = RUN + '-astrojams-website'


def events(key, *phases):
    return [dict(run_id=key, skill='website' if key == SITE else 'app-release',
                 event=p, evidence='audit.log' if p == 'verify' else None) for p in phases]


class DailyLedger(unittest.TestCase):
    def test_partial_children(self):
        parent = events(RUN, 'start', 'action', 'verify')
        for child, count in [(events(SITE, 'start', 'end'), 2),
                             (events(SITE, 'start', 'verify', 'end'), 1)]:
            self.assertEqual(len(list(problems(parent + child, RUN, RUN))), count)
        site = events(SITE, 'start', 'finding', 'verify')
        self.assertEqual(list(problems(parent[:1] + site, RUN, SITE)), [])
        closed = site + events(SITE, 'end')
        self.assertEqual(list(problems(parent + closed, RUN, RUN)), [])
        self.assertTrue(list(problems(closed, RUN, SITE)))
        self.assertTrue(list(problems(parent + closed + events(SITE, 'end'), RUN, RUN)))
        self.assertTrue(list(problems(parent + site, RUN, RUN)))
        self.assertTrue(list(problems(parent, RUN, SITE)))
        self.assertTrue(list(problems(parent + events(RUN, 'action'), RUN, RUN)))
        site[-1].pop('evidence')
        self.assertTrue(list(problems(site, RUN, SITE)))

    def test_rotation_and_scope(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'events.jsonl'
            with gzip.open(path.with_name('events-1.jsonl.gz'), 'wt') as stream:
                stream.write(json.dumps(events(RUN, 'start')[0]) + '\n')
            path.write_text(''.join(json.dumps(e) + '\n' for e in
                                    events(RUN + 'other', 'start') + events(RUN, 'finding', 'verify')))
            self.assertEqual(list(problems(records(RUN, path), RUN, RUN)), [])


if __name__ == '__main__':
    unittest.main()
