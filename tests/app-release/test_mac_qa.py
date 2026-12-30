"""Simulated checks only. Never start an emulator or run a release during the tests."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/app-release/scripts"))
import mac_qa as qa

ID = "ABCDEF01-0000-4000-8000-000000000001"
SESSION = ["--device", ID.lower(), "--set", "qa", "--run", "example", "--", "check", "one arg"]


class MacQA(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pool = Path(tmp.name)
        (self.pool / "leases").mkdir()
        self.lease = self.pool / "leases" / (ID + ".lock")
        self.lock = self.pool / "heavy.lock"
        self.start_lock = self.lock.with_name("simulator-start.lock")
        self.state = "Shutdown"
        self.calls = []
        self.mock(qa, "POOL", self.pool)
        self.mock(qa, "LOCK", self.lock)
        self.mock(Path, "is_mount", return_value=True)
        self.mock(qa.time, "sleep")
        self.log = self.mock(sys, "stderr", io.StringIO())
        self.mock(qa, "start_reason", return_value=None)
        self.mock(qa, "swapouts", return_value=0)
        self.mock(qa, "load_reason", return_value=None)
        self.mount = self.mock(subprocess, "run")
        self.mock(qa, "simctl", side_effect=self.simctl)
        self.command = self.mock(qa, "execute", return_value=0)

    def mock(self, obj, name, *args, **kwargs):
        wrapper = patch.object(obj, name, *args, **kwargs)
        self.addCleanup(wrapper.stop)
        return wrapper.start()

    def simctl(self, device_set, op, *args, **kwargs):
        self.assertEqual(device_set, "qa")
        self.mount.assert_called_once()
        self.assertRaises(qa.Busy, self.take, self.lock)
        self.assertRaises(qa.Busy, self.take, self.lease)
        if op == "list":
            return json.dumps({"devices": {"ios": [{"udid": ID, "isAvailable": True, "state": self.state}]}})
        self.assertEqual(args, (ID,))
        claim = json.loads(self.lease.with_suffix(".json").read_text())
        self.assertEqual(claim["pid"], os.getpid())
        self.assertTrue(claim["active"])
        self.calls.append(op)
        if op in ("boot", "bootstatus"):
            self.assertRaises(qa.Busy, self.take, self.start_lock)
        if op == "boot":
            self.state = "Booted"
        if op == "shutdown":
            self.state = "Shutdown"
        if op == "bootstatus" and getattr(self, "stall", False):
            raise subprocess.TimeoutExpired("bootstatus", 300)

    @staticmethod
    def take(path):
        with qa.exclusive(path):
            pass

    def test_one_lock_through_shutdown_and_exit_status(self):
        self.command.return_value = 65
        self.assertEqual(qa.main(SESSION), 65)
        self.command.assert_called_once_with(["check", "one arg"])
        claim = json.loads(self.lease.with_suffix(".json").read_text())
        events = [json.loads(line) for line in self.log.getvalue().splitlines()]
        self.assertEqual([e["macQA"] for e in events], ["reserved", "restored"])
        self.assertEqual(events[0]["at"], claim["at"])
        self.assertEqual(events[-1]["state"], "Shutdown")
        self.assertFalse(claim["active"])
        self.assertEqual(claim["finalState"], "Shutdown")
        self.assertEqual(self.calls, ["boot", "bootstatus", "shutdown"])
        self.take(self.lock)
        self.take(self.lease)

    def test_lost_lease_never_shuts_down_new_owner(self):
        path = self.lease.with_suffix(".json")
        other = json.dumps({"owner": "other", "active": True})
        self.command.side_effect = lambda args: path.write_text(other)
        self.assertRaisesRegex(RuntimeError, "lease changed", qa.main, SESSION)
        self.assertEqual(path.read_text(), other)
        self.assertNotIn("shutdown", self.calls)

    def test_no_device_for_build(self):
        self.assertEqual(qa.main(["--", "build"]), 0)
        self.mount.assert_not_called()
        self.command.assert_called_once_with(["build"])

    def test_no_work_when_lock_taken(self):
        for target in [self.lock, self.lease]:
            with qa.exclusive(target):
                self.assertRaises(qa.Busy, qa.main, SESSION)
        self.command.assert_not_called()
        self.assertEqual(self.calls, [])

    def test_live_json_claim_and_previous_boot_are_untouched(self):
        meta = self.lease.with_suffix(".json")
        meta.write_text(json.dumps({"active": True, "pid": os.getpid()}))
        self.assertRaises(qa.Busy, qa.main, SESSION)
        meta.unlink()
        self.mount.reset_mock()
        self.state = "Booted"
        self.assertRaises(qa.Busy, qa.main, SESSION)
        self.assertEqual(self.calls, [])
        self.command.assert_not_called()

    def test_boot_stall_restores_without_running(self):
        self.stall = True
        self.assertRaises(subprocess.TimeoutExpired, qa.main, SESSION)
        self.assertEqual(self.calls, ["boot", "bootstatus", "shutdown"])
        self.take(self.start_lock)
        self.command.assert_not_called()

    def test_interrupted_test_restores(self):
        self.command.side_effect = SystemExit(143)
        self.assertRaises(SystemExit, qa.main, SESSION)
        self.assertEqual(self.state, "Shutdown")
        self.assertEqual(qa.load_reason.call_count, 2)
        self.take(self.lock)

    def test_busy_before_boot_remains_retryable(self):
        qa.start_reason.return_value = "pressure"
        with patch.object(qa.time, "monotonic", side_effect=[0, 121]):
            self.assertRaises(qa.Busy, qa.main, SESSION)
        self.assertEqual(self.calls, [])
        self.command.assert_not_called()

    def test_burst_and_swap_between_idle_samples_delay_boot(self):
        qa.start_reason.side_effect = [None, "pressure", None, None, None, None, None]
        qa.swapouts.side_effect = [7, 7, 9, 9, 9]
        self.assertEqual(qa.main(SESSION), 0)
        self.assertEqual(qa.start_reason.call_count, 7)
        self.assertEqual(self.calls.count("boot"), 1)
        self.assertIn("active swap between samples", self.log.getvalue())

    def test_worker_arriving_during_reservation_prevents_boot(self):
        qa.start_reason.side_effect = [None, None, "CI job in progress"]
        self.assertRaisesRegex(qa.Busy, "CI job", qa.main, SESSION)
        self.assertEqual(self.calls, [])
        self.assertFalse(json.loads(self.lease.with_suffix(".json").read_text())["active"])
        self.take(self.start_lock)
        self.command.assert_not_called()

    def test_ci_waits_through_startup_only(self):
        def sample(**kwargs):
            if self.command.called:
                self.take(self.start_lock)
            else:
                self.assertRaises(qa.Busy, self.take, self.start_lock)
        qa.load_reason.side_effect = sample
        self.command.side_effect = lambda args: self.take(self.start_lock)
        qa.main(SESSION)
        self.assertEqual(qa.load_reason.call_count, 4)
        self.command.assert_called_once()

    def test_idle_cpu_when_simulator_disappears_is_a_failure(self):
        def stopped(**kwargs):
            self.state = "Shutdown"
        qa.load_reason.side_effect = stopped
        self.assertRaisesRegex(RuntimeError, "left Booted state", qa.main, SESSION)
        self.assertEqual(self.calls, ["boot", "bootstatus"])
        self.assertFalse(json.loads(self.lease.with_suffix(".json").read_text())["active"])
        self.command.assert_not_called()

    def test_saturated_boot_cannot_feed_retry_loop(self):
        qa.load_reason.return_value = "CPU idle 0%"
        with patch.object(qa.time, "monotonic", side_effect=[0, 0, 0, 301]):
            self.assertRaisesRegex(RuntimeError, "did not settle", qa.main, SESSION)
        self.assertEqual(self.calls, ["boot", "bootstatus", "shutdown"])
        self.assertFalse(json.loads(self.lease.with_suffix(".json").read_text())["active"])
        self.command.assert_not_called()

    def test_single_quiet_sample_during_boot_does_not_start_tests(self):
        qa.load_reason.side_effect = [None, "active swap", None, None, None, None]
        def check_samples(args):
            self.assertEqual(qa.load_reason.call_count, 4)
            return 0
        self.command.side_effect = check_samples
        self.assertEqual(qa.main(SESSION), 0)
        self.command.assert_called_once()

    def test_shutdown_waits_for_quiet_after_a_burst(self):
        qa.load_reason.side_effect = [None, None, "active swap", None, "CPU idle 1%", None, None]
        self.assertEqual(qa.main(SESSION), 0)
        self.assertEqual(qa.load_reason.call_count, 7)
        self.assertIn('"phase": "shutdown"', self.log.getvalue())
        self.assertEqual(self.calls, ["boot", "bootstatus", "shutdown"])

    def test_direct_session_and_existing_wait_wrapper_keep_preflight(self):
        ready = qa.wait_ready

        def wrapped(probe, *, after_boot=False):
            return ready(probe, after_boot=after_boot)

        with patch.object(qa, "wait_ready", wrapped), qa.exclusive(qa.LOCK):
            qa.wait_ready(qa.start_reason)
            with qa.simulator("qa", ID, "direct"):
                self.assertEqual(qa.start_reason.call_count, 4)
                qa.start_reason.assert_called_with(before_boot=True)
        self.assertEqual(self.calls, ["boot", "bootstatus", "shutdown"])

    def test_shutdown_under_sustained_load_preserves_result(self):
        qa.load_reason.side_effect = [None, None, "active swap"]
        self.command.return_value = 65
        with patch.object(qa.time, "monotonic", side_effect=[0, 0, 0, 0, 0, 31]):
            self.assertEqual(qa.main(SESSION), 65)
        self.assertIn("shutdown_busy", self.log.getvalue())
        self.assertEqual(self.state, "Shutdown")
        self.assertFalse(json.loads(self.lease.with_suffix(".json").read_text())["active"])

    def test_failed_shutdown_sample_still_restores(self):
        qa.load_reason.side_effect = [None, None, OSError("load unavailable")]
        self.assertEqual(qa.main(SESSION), 0)
        self.assertIn("shutdown_load_unavailable", self.log.getvalue())
        self.assertEqual(self.state, "Shutdown")

    def test_no_ssd_means_no_build(self):
        with patch.object(Path, "is_mount", return_value=False):
            self.assertRaises(RuntimeError, qa.main, ["--", "build"])
        self.command.assert_not_called()


class Load(unittest.TestCase):
    def test_start_blocks_under_pressure_or_cpu_saturation(self):
        for value in ["2", "4", "unknown"]:
            with patch.object(qa, "read", return_value=value):
                self.assertIn("pressure", qa.load_reason())
        with patch.object(qa, "read", side_effect=["1", "Swapouts: 5.", "45 55 0 14 20 34", "Swapouts: 5."]):
            self.assertIn("CPU", qa.load_reason())

    def test_booted_phone_needs_headroom_and_no_active_swap(self):
        for swap, busy in [(5, False), (6, True)]:
            with patch.object(qa, "read", side_effect=["2", "Swapouts: 5.", "10 10 80 3 4 5", f"Swapouts: {swap}."]):
                self.assertEqual(bool(qa.load_reason(booted=True)), busy)
        with patch.object(qa, "read", return_value="4"):
            self.assertIn("pressure", qa.load_reason(booted=True))

    def test_one_other_ci_worker_blocks_a_device_boot(self):
        with patch.object(qa, "read", return_value="/ci/Runner.Worker"), \
                patch.object(qa, "load_reason", return_value=None), patch.dict(os.environ, {}, clear=True):
            self.assertIn("CI job", qa.start_reason(before_boot=True))
            self.assertIsNone(qa.start_reason())
            os.environ["GITHUB_ACTIONS"] = "true"
            self.assertIsNone(qa.start_reason(before_boot=True))
            qa.read.return_value = "Runner.Worker\nRunner.Worker"
            self.assertIn("CI job", qa.start_reason(before_boot=True))

    def test_other_jobs_block_start_and_idle_listeners_do_not(self):
        for job in ["launchd_sim", "/bin/xcodebuild", "xctest", "Runner.Worker\nRunner.Worker"]:
            with patch.object(qa, "read", return_value=job):
                self.assertTrue(qa.start_reason())
        with patch.object(qa, "read", return_value="Runner.Listener\nRunner.Listener"), \
                patch.object(qa, "load_reason", return_value=None):
            self.assertIsNone(qa.start_reason())


if __name__ == "__main__":
    unittest.main()
