#!/usr/bin/env python3
"""Offline tests for take safety and speech processing. No account or network required."""
import base64
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

SCRIPTS = Path(__file__).resolve().parents[2] / "skills" / "app-voice" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import record

HAS_AUDIO = bool(importlib.util.find_spec("numpy") and shutil.which("ffmpeg"))
if HAS_AUDIO:
    import numpy as np
    import audit
    import master
    import review


class Takes(unittest.TestCase):
    def test_reject_runaway_take_before_saving_any_audio(self):
        request = dict(script="Ffff", instructions="Hold the sound", model="test", voice="sample")
        client = MagicMock()
        socket = client.connect.return_value.__enter__.return_value
        delta = json.dumps(dict(type="response.output_audio.delta", delta=base64.b64encode(bytes(24000)).decode()))
        ready = ['{"type":"session.created"}', '{"type":"session.updated"}']
        done = '{"type":"response.done","response":{"status":"completed"}}'
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules, {"websockets.sync.client": client}):
            folder = Path(tmp)
            socket.recv.side_effect = ready + [delta, delta, delta]
            with self.assertRaisesRegex(RuntimeError, "exceeds"):
                record.stage(folder, "f", request, "fake", max_seconds=1)
            self.assertEqual(list(folder.iterdir()), [])
            client.connect.return_value.__exit__.assert_called_once()
            socket.recv.side_effect = ready + [delta, delta, done]
            record.stage(folder, "f", request, "fake", max_seconds=1)
            self.assertEqual(record.stage(folder, "f", request, "fake", max_seconds=1), "unchanged")
            with self.assertRaisesRegex(ValueError, "exceeds"):
                record.stage(folder, "f", request, "fake", max_seconds=.9)

    def test_cached_take_uses_request_and_bytes(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(record, "record") as fake:
            folder = Path(tmp)
            request = dict(script="Bear.", instructions="Clear", model="test", voice="sample")
            fake.return_value = (bytes(48000), "There.", None)
            self.assertEqual(record.stage(folder, "bear", request, "fake"), "review transcript")
            self.assertEqual(record.stage(folder, "bear", request, "fake"), "unchanged")
            for field in request:
                with self.assertRaises(ValueError):
                    record.stage(folder, "bear", {**request, field: "changed"}, "fake")
            path = folder / "bear.wav"
            path.write_bytes(b"edited")
            with self.assertRaises(ValueError):
                record.stage(folder, "bear", request, "fake")
            self.assertEqual(path.read_bytes(), b"edited")
            self.assertEqual(fake.call_count, 1)

    def test_invalid_path_refused_before_key_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            lines = Path(tmp) / "lines.json"
            lines.write_text('{"../escape":"Line"}')
            r = subprocess.run([sys.executable, SCRIPTS / "record.py", lines, tmp,
                                "--key-file", lines.parent / "absent"], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("invalid or missing", r.stderr)


@unittest.skipUnless(HAS_AUDIO, "run with NumPy and FFmpeg for the signal tests")
class Audio(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.tmp = Path(self.temp.name)
        self.gap = np.zeros(30 * audit.FRAME)
        # Test frames with steady energy let us measure trim, gaps and sample alignment.
        self.frames = np.random.default_rng(5).normal(0, .07, 45 * audit.FRAME)

    def test_unusable_signal_and_late_start(self):
        for x in [np.zeros(2000), np.ones(2000) * .0003, np.full(1000, np.nan), np.array([])]:
            with self.assertRaises(ValueError):
                audit.stats(x)
        stats = audit.stats(np.r_[self.gap, self.frames, self.gap])
        self.assertIn("late-start", stats["listen"])
        self.assertEqual(stats["lead_ms"], 300)

    def test_copied_breath_with_a_loud_lead_in(self):
        breath = self.frames[:720] / 4
        middle = np.random.default_rng(11).normal(0, .02, 3001)
        x = np.r_[self.frames, self.gap, breath, middle, breath]
        self.assertIn("copied-audio", audit.stats(x)["listen"])
        self.assertNotIn("copied-audio", audit.stats(np.r_[self.gap, self.frames, self.gap])["listen"])

    def test_cue_needs_one_clear_gap(self):
        word = np.r_[self.frames, self.gap, self.frames * .5]
        for x in [self.frames, np.r_[word, self.gap, self.frames]]:
            with self.assertRaises(ValueError):
                master.cut_cue(x)
        result = master.trim(master.cut_cue(word))
        start = np.flatnonzero(result)[0]
        self.assertTrue(0 < start <= 6 * audit.FRAME)
        self.assertAlmostEqual(result[start], self.frames[0] * .5)

    def test_master_preserves_timing_and_level(self):
        x = np.r_[self.gap, self.frames, self.gap]
        for name in ["cut.m4a", "cut.wav"]:
            dest = self.tmp / name
            measured = master.master(x, dest)
            self.assertLessEqual(abs(measured["lufs"] + 19), .4)
            self.assertLessEqual(measured["peak"], -1.2)
            self.assertEqual(len(audit.decode(dest)), len(x))
            actual = audit.inspect(dest, -19)
            self.assertEqual(actual["lead_ms"], 300)
            self.assertEqual(actual["lufs"], measured["lufs"])
            self.assertNotIn("level", actual["listen"])
            self.assertIn("level", audit.inspect(dest, -14)["listen"])
        result = subprocess.run([sys.executable, SCRIPTS / "master.py", self.tmp / "cut.wav",
                                 self.tmp / "cut.m4a"], capture_output=True, text=True)
        self.assertIn("destination exists", result.stderr)
        self.assertNotEqual(result.returncode, 0)

    def test_differences_are_tied_to_clip_ids(self):
        expected = {"question": "Which one?", "label": "Bear."}
        self.assertEqual(review.compare(expected, "which one BEAR!"), [])
        self.assertEqual(review.compare(expected, "Which one? There.")[0]["listen"], ["label"])
        self.assertEqual(review.compare(expected, "Which one? Uh. Bear.")[0]["listen"],
                         ["question", "label"])

    def test_blind_review_rechecks_changed_audio_and_reuses_unchanged_audio(self):
        path = self.tmp / "label.wav"
        path.write_bytes(b"take1")
        def fake(paths, key, model, language):
            return {"heard": "bear", "clips": {p.stem: record.digest(p) for p in paths}}
        with patch.object(review, "check", side_effect=fake) as call:
            def run(script):
                return review.review([path], {"label": script}, self.tmp, "fake", "test", "en")
            self.assertFalse(run("Bear")["differences"])
            self.assertTrue(run("Chair")["differences"])
            self.assertEqual(call.call_count, 1)
            path.write_bytes(b"take2")
            run("Bear")
            self.assertEqual(call.call_count, 2)


if __name__ == "__main__":
    python = os.getenv("VOICE_PYTHON")
    if python and sys.executable != python:
        os.environ.pop("VOICE_PYTHON")
        os.execv(python, [python, __file__])
    unittest.main()
