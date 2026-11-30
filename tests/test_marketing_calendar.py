import copy
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

BIN = Path(__file__).resolve().parents[1] / "bin"
sys.path.insert(0, str(BIN))
import marketing_gate as gate
import marketing_due as due
import marketing_mcp as mcp


class ScheduledTurns(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "work"
        self.catalog = self.root / "catalog.json"
        self.group = "streets"
        self.jobs = [
            {"id": name, "repo": str(self.repo), "group": self.group, "timezone": "America/Los_Angeles",
             "from": "2026-11-27T00:00:00Z", "prompt": "must stay private",
             "schedule": [{"at": at, "days": list(range(7)), "pass": "full"} for at in clocks]}
            for name, clocks in (("inbox", ("07:00", "10:00", "13:00", "16:00")), ("peer", ("09:20",)))
        ]
        self.catalog.write_text(json.dumps({"jobs": self.jobs}))
        self.state = gate.empty()
        self.state["version"] = 3
        self.prefix = ["--repo", str(self.repo), "--group", self.group]
        self.now = due.instant("2026-11-30T09:21:00-08:00")
        self.protect = ("protect-calendar", "--catalog", str(self.catalog), "--job", "inbox")

    def op(self, *words, token="first"):
        return gate.transition(self.state, gate.parse_args([*self.prefix, *words]), self.now, token)

    def claim(self, name, slot, engine="claude", token="first"):
        return self.op("claim", "--job", name, "--slot", slot, "--engine", engine, token=token)

    def clock(self, hour, minute=0):
        self.now = due.instant(f"2026-11-30T{hour:02}:{minute:02}:00-08:00")

    def test_all_competitors_and_old_inbox_use_next_actual_clock(self):
        for job, slot, engine in [("peer", "2026-11-30.0920", "claude"), ("peer", "2026-11-27.0920", "codex"),
                                  ("inbox", "2026-11-27.1300", "claude"), ("supplement.peer", "surplus.1", "codex")]:
            with self.subTest(job=job, engine=engine):
                self.state = gate.empty()
                self.state["version"] = 3
                self.clock(9, 21)
                self.op(*self.protect)
                acquired = self.claim(job, slot, engine)
                boundary = due.instant("2026-11-30T10:00:00-08:00").isoformat()
                self.assertEqual((acquired["status"], acquired["expires"], acquired["handoff_by"]),
                                 ("acquired", boundary, boundary))
                self.clock(9, 55)
                self.assertEqual(self.op("checkpoint", "--token", "first", "--note", "source-1")["expires"], boundary)
                self.state["waiting"] = ["inbox/2026-11-27.1600"]
                self.state["turn_until"] = due.instant("2026-11-30T10:15:00-08:00").isoformat()
                self.clock(10)
                self.assertEqual(self.claim(job, slot, engine)["status"], "waiting")
                self.assertEqual(self.claim("inbox", "2026-11-27.1600")["status"], "waiting")
                self.assertEqual(self.claim("inbox", "2026-11-30.1000", "codex")["status"], "waiting")
                self.assertEqual(self.claim("inbox", "2026-11-30.1000", token="new")["status"], "acquired")
                self.assertEqual(self.op("done", "--token", "first", "--note", "stale")["status"], "lost")
                if not job.startswith("supplement."):
                    self.assertEqual(self.state["deferred"][job + "/" + slot]["checkpoint"], "source-1")

    def test_absent_native_gets_codex_fallback_and_no_one_blocks_indefinitely(self):
        self.op(*self.protect)
        self.state.update(waiting=["inbox/2026-11-27.1600"], turn_until=(self.now + dt.timedelta(hours=3)).isoformat())
        self.clock(10, 15)
        before = copy.deepcopy(self.state)
        self.assertEqual(self.claim("peer", "2026-11-27.0920")["next"], "inbox/2026-11-30.1000")
        def call(job, *args):
            return self.op(*args, token="fallback")
        run = due.dispatch(self.jobs, self.now, call=call)
        self.assertEqual((run["job"], run["slot"]), ("inbox", "2026-11-30.1000"))
        self.op("yield", "--token", "fallback", "--note", "provider unavailable")
        self.assertEqual(self.op("status")["protected_window"]["engines"], ["claude"])
        self.assertFalse(self.state["finished"])
        self.state = before
        self.clock(10, 30)
        self.assertEqual(self.claim("inbox", "2026-11-27.1600")["status"], "acquired")
        self.assertNotIn("inbox/2026-11-30.1000", self.state["finished"])

    def test_native_quota_yield_keeps_exact_slot_for_codex_once(self):
        self.op(*self.protect)
        self.clock(10, 1)
        self.claim("inbox", "2026-11-30.1000", token="native")
        self.claim("peer", "2026-11-27.0920")
        self.op("yield", "--token", "native", "--note", "quota; worktree-11")
        self.clock(10, 15)
        run = due.dispatch(self.jobs, self.now, call=lambda j, *args: self.op(*args, token="next"))
        self.assertEqual((run["job"], run["slot"], run["gate"]["checkpoint"]),
                         ("inbox", "2026-11-30.1000", "quota; worktree-11"))
        self.op("yield", "--token", "next", "--note", "provider unavailable")
        self.assertIsNone(self.op("status")["protected_window"])
        self.assertEqual(self.claim("peer", "2026-11-27.0920")["status"], "acquired")

    def test_overtaken_1000_occurrence_remains_eligible_after_1300(self):
        self.clock(12, 40)
        self.op(*self.protect)
        self.state.update(waiting=["inbox/2026-11-27.1600"], turn_until=(self.now + gate.TURN_WINDOW).isoformat())
        state = self.op("status")
        self.assertEqual(state["protected_window"]["key"], "inbox/2026-11-30.1000")
        self.clock(13)
        fresh, retries = due.regular_candidates(self.jobs, self.op("status"), self.now, lambda _: [], [], set())
        self.assertIn("2026-11-30.1000", [i["slot"] for _, i in fresh])
        self.assertEqual(self.op("status")["protected_window"]["key"], "inbox/2026-11-30.1300")
        self.assertEqual(retries, [])

    def test_pending_provider_action_and_live_legacy_lease_preserved(self):
        self.claim("peer", "2026-11-27.0920")
        self.op("begin", "--token", "first", "--effect", "outward", "--note", "unknown")
        original = copy.deepcopy(self.state)
        self.assertEqual(self.op(*self.protect)["status"], "busy")
        self.assertEqual(self.state, original)
        self.op("yield", "--token", "first", "--note", "verify provider")
        self.op(*self.protect)
        self.clock(10)
        self.assertEqual(self.claim("inbox", "2026-11-30.1000")["status"], "resume-first")
        recovered = self.claim("peer", "2026-11-27.0920", token="other")
        self.assertEqual(recovered["pending"], {"outward": "unknown"})
        self.assertEqual(recovered["checkpoint"], "verify provider")
        self.assertFalse(self.state["receipts"])
        self.assertEqual(self.op(*self.protect)["status"], "ready")

    def test_interim_reservation_preserves_earlier_promise(self):
        old = self.claim("peer", "2026-11-27.0920")
        cutoff = due.instant("2026-11-30T10:00:00-08:00").isoformat()
        args = ("reserve", "--job", "inbox", "--slot", "2026-11-30.1000", "--at", cutoff)
        self.assertEqual(self.op(*args)["status"], "reserved")
        self.assertEqual(self.state["active"]["expires"], old["expires"])
        self.assertEqual(self.state["active"]["handoff_by"], old["expires"])
        saved = copy.deepcopy(self.state)
        self.op(*args)
        self.assertEqual(saved, self.state)
        self.assertEqual(self.op("reserve", "--job", "inbox", "--slot", "2026-11-30.1300",
                                 "--at", "2026-11-30T13:00:00-08:00")["status"], "earlier-reservation")
        self.assertEqual(saved, self.state)

    def test_dst_activation_weekdays_and_monthdays(self):
        p = {"job": "inbox", "timezone": "America/Los_Angeles", "from": "2026-01-01T00:00:00+00:00",
             "schedule": [{"at": "02:30", "days": [6]}]}
        self.assertEqual(gate.calendar_occurrence(p, due.instant("2026-03-08T08:00:00Z"), True)[1],
                         "inbox/2026-03-15.0230")
        p["schedule"] = [{"at": "01:30", "monthdays": [1]}]
        self.assertEqual(gate.calendar_occurrence(p, due.instant("2026-11-01T10:00:00Z"), False)[0],
                         due.instant("2026-11-01T08:30:00Z"))
        p["from"] = "2026-12-01T00:00:00+00:00"
        self.assertIsNone(gate.calendar_occurrence(p, due.instant("2026-11-01T10:00:00Z"), False))

    def test_real_legacy_readers_reject_v4_and_shared_ledger_keeps_private_catalog_local(self):
        old_pin = "56e455cbe5190b959337afb8618f2397e640470e"
        for source in ("marketing_gate.py", "marketing_mcp.py"):
            revision = subprocess.run(["git", "-C", str(BIN), "show", old_pin + ":bin/" + source], capture_output=True)
            if revision.returncode:
                self.skipTest("previous v3 code unavailable in shallow checkout")
            (self.root / source).write_bytes(revision.stdout)
        origin = self.root / "origin.git"
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        subprocess.run(["git", "init", "--bare", "-q", str(origin)], check=True)
        subprocess.run(["git", "-C", str(self.repo), "remote", "add", "origin", str(origin)], check=True)
        store = gate.GitState(str(self.repo), self.group)
        self.assertTrue(store.publish("", self.state))
        cmd = [sys.executable, str(BIN / "marketing_gate.py"), *self.prefix, *self.protect]
        self.assertEqual(json.loads(subprocess.check_output(cmd))["version"], 4)
        head = store.head()
        self.assertNotIn("must stay private", json.dumps(store.read(head)))
        subprocess.check_output(cmd)
        self.assertEqual(store.head(), head)
        self.assertEqual(mcp.prepare(gate.parse_args([*self.prefix, "status"]))["version"], 4)
        with patch.object(gate, "utcnow", return_value=due.instant("2026-11-30T10:00:00-08:00")):
            blocked = mcp.prepare(gate.parse_args([*self.prefix, "claim", "--engine", "claude",
                                                  "--job", "inbox", "--slot", "2026-11-27.1300"]))
            self.assertEqual(blocked["next"], "inbox/2026-11-30.1000")
            proposal = mcp.prepare(gate.parse_args([*self.prefix, "claim", "--engine", "claude",
                                                    "--job", "inbox", "--slot", "2026-11-30.1000"]))
        self.addCleanup(Path(proposal["receipt"]).unlink, missing_ok=True)
        self.assertEqual(proposal["status"], "awaiting-commit")
        self.assertEqual(json.loads(proposal["update"]["content"])["active"]["slot"], "2026-11-30.1000")
        for script, pre in [("marketing_gate.py", []), ("marketing_mcp.py", ["prepare"])]:
            result = subprocess.run([sys.executable, str(self.root / script), *pre, *self.prefix, "claim",
                                     "--engine", "claude", "--job", "peer", "--slot", "late"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Unsupported coordinator state", result.stderr)
        self.assertEqual(store.head(), head)


if __name__ == "__main__":
    unittest.main()
