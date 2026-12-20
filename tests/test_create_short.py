import importlib.util
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('create_short', ROOT / 'skills/app-marketing/scripts/create-short.py')
create_short = importlib.util.module_from_spec(spec)
spec.loader.exec_module(create_short)

class MakerHandoff(unittest.TestCase):
    def test_resume_checks_pictures_before_reusing_caption_results(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(create_short, 'ROOT', Path(tmp)), \
                patch('sys.argv', ['create-short.py', 'app', 'episode', '--profiles', tmp]), \
                patch.object(create_short, 'check', return_value='hash'), \
                patch.object(create_short.subprocess, 'run') as maker, \
                patch.object(create_short, 'confirm_captions', return_value={'readings': 4, 'minimum': 5}) as vision:
            folder = Path(tmp) / 'app' / 'episode'
            folder.mkdir(parents=True)
            receipt = folder / 'candidate.json'
            data = dict(model=create_short.MODEL, sha256='hash', captions={'readings': 3, 'minimum': 6})
            receipt.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, 'board.png'):
                create_short.main()
            (folder / 'board.png').write_bytes(b'art')
            with patch.object(create_short.subprocess, 'check_output',
                              return_value=json.dumps({'streams': [dict(codec_name='png',width=32,height=16)]})):
                with self.assertRaisesRegex(ValueError, 'rough.mp4'):
                    create_short.main()
            self.addCleanup(patch.stopall)
            pictures = {'board.png': 'art', 'rough.mp4': 'draft'}
            dev = patch.object(create_short, 'development', return_value=pictures).start()
            voice = patch.object(create_short, 'confirm_voice').start()
            create_short.main()
            self.assertEqual(json.loads(receipt.read_text())['development'], pictures)
            create_short.main()
            voice.side_effect = SystemExit('Listen again')
            with self.assertRaisesRegex(SystemExit, 'Listen again'):
                create_short.main()
            voice.side_effect = None
            dev.return_value = dict(pictures, **{'rough.mp4': 'changed'})
            with self.assertRaisesRegex(SystemExit, 'changed'):
                create_short.main()
            dev.return_value = pictures
            vision.assert_not_called()
            data['captions']['minimum'] = 4.48
            receipt.write_text(json.dumps(data))
            create_short.main()
            vision.assert_called_once_with(folder, 'hash')
            self.assertEqual(json.loads(receipt.read_text())['captions']['minimum'], 5)
            maker.assert_not_called()

    def test_journal_words_are_not_subtitles(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / 'captions.srt').write_text(
                '1\n00:00:00,000 --> 00:00:01,000\nOne book.\n\n'
                '2\n00:00:01,000 --> 00:00:02,000\nYour pick.\n')
            def row(at, text, y, size, contrast):
                return dict(at=at, text=text, box=[100, y, 400, y+size], ratio=contrast)
            clear = row(0, 'One book', 310, 79, 12)
            tiny = row(0, 'One book', 980, 49, 4)
            second = row(1, 'Your pick', 308, 80, 15)
            actual, _ = create_short.caption_readings(d, [tiny, second, clear])
            self.assertEqual(actual, [clear, second])
            with self.assertRaisesRegex(ValueError, 'Low contrast'):
                create_short.caption_readings(d, [dict(clear, ratio=3), second, dict(tiny, ratio=15)])
            with self.assertRaisesRegex(ValueError, 'too small'):
                create_short.caption_readings(d, [dict(clear, box=[10,321,400,370]), second])
            with self.assertRaisesRegex(ValueError, 'no text'):
                create_short.caption_readings(d, [dict(clear, at=1), second])

    def test_contrast_rule_covers_captions_not_game_art(self):
        lines = [['long', 'flight', 'no', 'wi', 'fi'], ['app', 'store']]
        good = [dict(text=t, ratio=17, at=0) for t in ('Long', 'flight.', 'No', 'App', 'Store')]
        art = dict(text='OBBBEERER', ratio=3.1, at=4)
        self.assertIsNone(create_short.caption_problem(good + [art], lines))
        self.assertIn('Store 4.4', create_short.caption_problem(good + [dict(text='Store', ratio=4.4, at=6)], lines))
        # Without a caption file every word counts, as before.
        self.assertIn('OBBBEERER', create_short.caption_problem(good + [art], []))

    def test_unread_caption_fails(self):
        seen = [dict(text='Long flight', ratio=17, at=0), dict(text='xqzz', ratio=2, at=5)]
        self.assertIn('app store', create_short.caption_problem(seen, [['long', 'flight'], ['app', 'store']]))
        self.assertIn('no text', create_short.caption_problem([], [['long']]))

    def test_shrunken_caption_fails(self):
        def word(text, height, at=0):
            return dict(text=text, at=at, ratio=12, box=[100, 300, 300, 300 + height])
        lines = [['speech', 'practice', 'on', 'iphone'], ['yes']]
        small = [word(t, 53, 2) for t in ('Speech', 'practice', 'on', 'iPhone')] + [word('Yes', 150, 8)]
        self.assertIn('speech practice on iphone is 53 px', create_short.small_caption(small, lines))
        # A line that grows into place counts at its full size, and the app's own small text is not a caption.
        grown = small + [word(t, 80, 3) for t in ('Speech', 'practice', 'on', 'iPhone')] + [word('Settings', 20, 3)]
        self.assertIsNone(create_short.small_caption(grown, lines))
        self.assertIsNone(create_short.small_caption(small, []))


if __name__ == '__main__':
    unittest.main()
