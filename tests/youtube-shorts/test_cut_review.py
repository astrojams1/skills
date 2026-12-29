import importlib.util
import json
import unittest
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

script = Path(__file__).resolve().parents[2] / 'skills/youtube-shorts/scripts/cut-review.py'
spec = importlib.util.spec_from_file_location('cut_review', script)
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


def plan():
    bounds = [0, 96, 204, 324, 432]
    return dict(fps=24, frames=432, width=1080, height=1920, audio=True,
                shots=[dict(id=str(i), start=a, end=b) for i, (a, b) in enumerate(zip(bounds, bounds[1:]))])


class CutReview(unittest.TestCase):
    def test_boundary_samples(self):
        rate, rows = review.layout(dict(plan(), inspect=[0, 210, 431]))
        self.assertEqual(rate, 24)
        self.assertEqual([r[1] for r in rows[:6]], [[95, 96], [203, 204], [323, 324],
                                                   [0, 1], [209, 210, 211], [430, 431]])
        self.assertEqual(rows[-1][1], [324, 377, 431])

    def test_invalid_plans(self):
        for change in [dict(start=95), dict(start=97), dict(id='0'), dict(end=96), dict(end=204.0)]:
            p = plan()
            p['shots'][1].update(change)
            with self.assertRaises(ValueError):
                review.layout(p)
        for change in [dict(frames=433), dict(fps=0), dict(audio='yes'), dict(inspect=[432]), dict(shots=[])]:
            with self.assertRaises(ValueError):
                review.layout(dict(plan(), **change))

    def test_rate_and_rounding(self):
        exact = review.check_times([7, 1008, 2009], Fraction(1, 30000), Fraction(30000, 1001), 3)
        self.assertEqual(exact['max_offset_frames'], 0)
        small = review.check_times([0, 512, 1014], Fraction(1, 15360), Fraction(30), 3)
        self.assertEqual(small, dict(max_offset_frames=10/512, at_frame=2))
        for ticks in [[0, 2], [0, 2, 2], [0, 2, 3], [0, 2, 5], [0, 2, 6]]:
            with self.assertRaises(ValueError):
                review.check_times(ticks, Fraction(1, 48), Fraction(24), 3)

    def test_tracks(self):
        video = dict(codec_type='video', width=1080, height=1920, time_base='1/24', duration='18')
        audio = dict(codec_type='audio')
        frames = json.dumps(dict(frames=[dict(best_effort_timestamp=i) for i in range(432)]))
        for tracks in [[audio], [video], [dict(video, width=1920), audio], [dict(video, duration='17'), audio]]:
            with patch.object(review, 'run', side_effect=[json.dumps(dict(streams=tracks)), frames]):
                with self.assertRaises(ValueError):
                    review.inspect('sample', plan(), Fraction(24))

    def test_html(self):
        page = review.page([('<A>', [0, 0, 0])], {0: 'a'}, Fraction(24), '<file>', 'abc',
                           dict(max_offset_frames=0, at_frame=0))
        self.assertIn('Largest timing offset: 0 frames at frame 0', page)
        self.assertIn('&lt;A&gt;', page)
        self.assertIn('&lt;file&gt;', page)
        self.assertEqual(page.count('alt="Frame 0"'), 1)


if __name__ == '__main__':
    unittest.main()
