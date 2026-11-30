import copy
import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import marketing_gate as gate
import marketing_due as due


class Fairness(unittest.TestCase):
    def setUp(self):
        self.now = dt.datetime(2026, 11, 30, 15, 30, tzinfo=gate.UTC)
        self.state = gate.empty()
        self.op("upgrade", "--to", "3")

    def op(self, *args, token="owner"):
        cmd = gate.parse_args(["--repo", ".", "--group", "test", *args])
        return gate.transition(self.state, cmd, self.now, token)

    def claim(self, job="mac", slot="2026-11-27.0530", engine="claude", token="owner"):
        return self.op("claim", "--job", job, "--slot", slot, "--engine", engine, token=token)

    def test_contested_lease_and_repeated_heartbeat(self):
        self.claim()
        first = self.op("checkpoint", "--token", "owner", "--note", "maker working")
        self.now += dt.timedelta(minutes=20)
        snapshot = copy.deepcopy(self.state)
        self.assertEqual(self.op("checkpoint", "--token", "owner", "--note", "maker working")["expires"], first["expires"])
        self.assertEqual(snapshot, self.state)
        blocked = self.claim("cloud", "07.10")
        self.assertEqual((blocked["status"], blocked["next"]), ("waiting", "cloud/07.10"))
        snapshot = copy.deepcopy(self.state)
        self.assertEqual(self.claim("cloud", "07.10"), blocked)
        self.assertEqual(snapshot, self.state)
        self.now += dt.timedelta(minutes=40)
        self.assertEqual(self.op("checkpoint", "--token", "owner", "--note", "draft saved")["expires"], first["expires"])
        self.now = dt.datetime.fromisoformat(first["expires"])
        self.assertEqual(self.claim()["status"], "waiting")
        self.assertEqual(self.claim("cloud", "07.10", "codex", "next")["status"], "acquired")
        self.assertEqual(self.state["deferred"]["mac/2026-11-27.0530"]["checkpoint"], "draft saved")
        self.assertEqual(self.op("checkpoint", "--token", "owner", "--note", "late")["status"], "lost")

    def test_one_shot_waiter_does_not_block_future_native_invocation(self):
        self.claim()
        self.claim("cloud", "old")
        self.op("yield", "--token", "owner", "--note", "PR-42")
        self.assertEqual(self.claim("another", "today")["status"], "waiting")
        self.now += gate.TURN_WINDOW
        self.assertEqual(self.claim("another", "today")["status"], "acquired")
        self.assertIn("cloud/old", self.state["waiting"])
        self.assertTrue(self.state["active"]["handoff_by"])

    def test_unscoped_pending_requires_reconciliation_and_keeps_waiter(self):
        self.claim()
        self.op("begin", "--token", "owner", "--effect", "original", "--note", "registry")
        self.claim("cloud", "today")
        self.now += gate.LEASE
        self.assertEqual(self.claim("cloud", "today")["status"], "resume-first")
        self.assertEqual(self.claim(token="new")["pending"], {"original": "registry"})
        self.op("resolve", "--token", "new", "--effect", "original", "--note", "receipt")
        self.op("yield", "--token", "new", "--note", "PR")
        self.assertEqual(self.claim("cloud", "today")["status"], "acquired")

    def test_upgrade_requires_explicit_idle_transition_and_never_downgrades(self):
        self.state = gate.empty()
        self.op("upgrade")
        self.claim()
        self.assertEqual(self.op("upgrade", "--to", "3")["status"], "busy")
        self.assertEqual(self.claim("cloud", "today")["status"], "resume-first")
        self.op("yield", "--token", "owner", "--note", "files")
        self.assertEqual(self.op("upgrade", "--to", "3")["version"], 3)
        self.assertEqual(self.op("upgrade")["version"], 3)
        self.assertEqual(self.op("status")["active"]["checkpoint"], "files")

    def test_occupied_turn_signal_does_not_claim_and_recovers_original_slot(self):
        def job(name, hour):
            return {"id": name, "repo": "/fixture", "group": "app", "timezone": "UTC",
                    "from": "2026-11-30T00:00:00+00:00", "prompt": "work",
                    "schedule": [{"at": hour, "days": list(range(7)), "pass": "full"}]}
        jobs = [job("mac", "05:30"), job("cloud", "07:10")]
        self.claim("mac", "2026-11-30.0530")
        def call(job, *args):
            return self.op(*args, token="dispatcher")
        self.assertFalse(due.signal_occupied(jobs, {"app"}, self.now, call=call))
        self.assertEqual(self.state["active"]["job"], "mac")
        self.assertEqual(self.state["waiting"], ["cloud/2026-11-30.0710"])
        self.now += gate.LEASE
        result = due.dispatch(jobs, self.now, call=call)
        self.assertEqual((result["job"], result["slot"]), ("cloud", "2026-11-30.0710"))

    def test_overdue_retry_ages_and_last_job_yields_to_sibling(self):
        jobs = [{"id": name} for name in ("mac", "cloud")]
        def item(index, slot, minutes):
            return jobs[index], {"job": jobs[index]["id"], "slot": slot,
                                 "scheduled_at": (self.now - dt.timedelta(minutes=minutes)).isoformat()}
        fresh = [item(0, "old", 1440), item(1, "new", 20)]
        retry = item(1, "retry", 2000)
        self.state.update(last_job="mac", deferred={"cloud/retry": {
            "retry_at": (self.now - dt.timedelta(minutes=30)).isoformat()}})
        self.assertEqual(due.order_candidates(fresh, [retry], self.state, self.now)[0], retry)

    def test_backlogged_mac_preserves_actual_next_cloud_slot_across_early_release(self):
        self.now = dt.datetime(2026, 11, 30, 13, 30, tzinfo=gate.UTC)
        jobs = [{"id": name, "repo": "/fixture", "group": "app", "timezone": "America/Los_Angeles",
                 "from": "2026-11-27T00:00:00+00:00", "prompt": "work",
                 "schedule": [{"at": clock, "days": list(range(7)), "pass": "full"}]}
                for name, clock in [("mac", "05:30"), ("cloud", "07:10")]]
        jobs[0]["yield_to"] = ["cloud"]
        when = due.regular_deadline(jobs[0], jobs, self.now)
        target, = due.regular_reservations(jobs[0], jobs, self.now)
        self.assertEqual((when.hour, when.minute, target), (15, 10, "cloud/2026-11-30.0710"))
        self.assertIsNone(due.regular_deadline(jobs[1], jobs, self.now))
        mac = self.op("claim", "--engine", "claude", "--job", "mac", "--slot", "2026-11-27.0530",
                      "--lease-until", when.isoformat(), "--next-slot", target)
        self.assertEqual(mac["lease_until"], when.isoformat())
        self.op("done", "--token", "owner", "--note", "recovered old slot")
        self.now = when - dt.timedelta(minutes=5)
        self.assertEqual(self.claim("mac", "other")["expires"], when.isoformat())
        self.claim("cloud", "old-cloud")  # The live calendar gets its own startup opportunity.
        self.now = when
        self.assertEqual(self.claim("mac", "other")["status"], "waiting")
        self.assertEqual(self.claim("cloud", "old-cloud")["status"], "waiting")
        self.assertEqual(self.claim("cloud", "2026-11-30.0710", "codex")["status"], "waiting")
        self.assertEqual(self.claim("cloud", "2026-11-30.0710")["status"], "acquired")

    def test_absent_native_calendar_releases_at_grace_end(self):
        clock = self.now + dt.timedelta(minutes=20)
        self.op("claim", "--engine", "codex", "--job", "mac", "--slot", "old",
                "--lease-until", clock.isoformat(), "--next-slot", "cloud/2026-11-30.0710")
        self.now = clock + gate.TURN_WINDOW
        self.assertEqual(self.claim("cloud", "2026-11-30.0710", "codex")["status"], "acquired")


if __name__ == "__main__":
    unittest.main()
