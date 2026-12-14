import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('create_short', ROOT / 'skills/app-marketing/scripts/create-short.py')
create_short = importlib.util.module_from_spec(spec)
spec.loader.exec_module(create_short)

GOOD = {'verdict': 'pass', 'serif': False, 'device': False, 'fonts': ['Inter'],
        'scores': {k: 8 for k in create_short.DESIGN_KEYS}}


class DesignGate(unittest.TestCase):
    def folder(self, review=None, raw=None):
        d = Path(tempfile.mkdtemp())
        if raw is not None:
            (d / 'design-review.json').write_text(raw)
        elif review is not None:
            (d / 'design-review.json').write_text(json.dumps(review))
        return d

    def test_passing_verdict(self):
        self.assertIsNone(create_short.design_problem(self.folder(GOOD)))

    def test_missing_file(self):
        self.assertIn('Missing', create_short.design_problem(self.folder()))

    def test_low_score(self):
        review = json.loads(json.dumps(GOOD)); review['scores']['motion'] = 7
        self.assertIn('motion', create_short.design_problem(self.folder(review)))

    def test_not_yet_or_serif(self):
        self.assertIsNotNone(create_short.design_problem(self.folder(dict(GOOD, verdict='not yet'))))
        self.assertIsNotNone(create_short.design_problem(self.folder(dict(GOOD, serif=True))))

    def test_device_frame_or_unanswered(self):
        self.assertIn('device', create_short.design_problem(self.folder(dict(GOOD, device=True))))
        review = dict(GOOD); del review['device']
        self.assertIn('device', create_short.design_problem(self.folder(review)))

    def test_unreadable(self):
        self.assertIn('Unreadable', create_short.design_problem(self.folder(raw='{')))


if __name__ == '__main__':
    unittest.main()
