"""An occurrence the owner gave to one engine stays with it; every other slot keeps shared coverage."""
import copy
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BIN = Path(__file__).resolve().parents[1] / "bin"
sys.path.insert(0, str(BIN))
import marketing_gate as gate
import marketing_due as due

KEY = "inbox/2026-11-30.1300"


class AssignedOccurrence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "work"
        catalog = self.root / "catalog.json"
        self.jobs = [
            {"id": name, "repo": str(self.repo), "group": "streets", "timezone": "America/Los_Angeles",
             "from": "2026-11-27T00:00:00Z", "prompt": "private",
             "schedule": [{"at": at, "days": list(range(7)), "pass": "full"} for at in clocks]}
            for name, clocks in (("inbox", ("07:00", "10:00", "13:00", "16:00")), ("peer", ("09:20",)))
        ]
        catalog.write_text(json.dumps({"jobs": self.jobs}))
        self.prefix = ["--repo", str(self.repo), "--group", "streets"]
        self.state = gate.empty()
        self.state["version"] = 3
        self.clock(12, 40)
        self.op("protect-calendar", "--catalog", str(catalog), "--job", "inbox")
        # The incident shape: a stale Codex inbox lease capped at 13:00 and an older backlog queue.
        self.claim("inbox", "2026-11-28.0700", "codex", token="stale")
        self.state["waiting"] = ["peer/2026-11-27.1320"]
        self.state["turn_until"] = "2026-11-30T21:15:00+00:00"
        self.assertEqual(self.op("assign", "--job", "inbox", "--slot", "2026-11-30.1300", "--engine", "claude",
                                 "--note", "James 2026-11-30")["status"], "assigned")

    def op(self, *words, token="first"):
        return gate.transition(self.state, gate.parse_args([*self.prefix, *words]), self.now, token)

    def claim(self, job, slot, engine, token="first"):
        return self.op("claim", "--job", job, "--slot", slot, "--engine", engine, token=token)

    def clock(self, hour, minute=0):
        self.now = due.instant(f"2026-11-30T{hour:02}:{minute:02}:00-08:00")

    def codex_dispatch(self):
        return due.dispatch(self.jobs, self.now, call=lambda job, *args: self.op(*args, token="codex"))

    def test_assignment_does_not_interrupt_a_live_lease(self):
        self.assertEqual(self.state["active"]["engine"], "codex")
        self.assertEqual(self.state["active"]["expires"], "2026-11-30T21:00:00+00:00")

    def test_on_time_claude_preempts_stale_backlog(self):
        self.clock(13, 6)
        got = self.claim("inbox", "2026-11-30.1300", "claude", token="claude")
        self.assertEqual(got["status"], "acquired")
        self.assertIn("inbox/2026-11-28.0700", self.state["deferred"])
        self.op("done", "--token", "claude", "--note", "run receipt")
        self.assertNotIn("assigned", self.state)

    def test_delayed_or_absent_claude_is_never_replaced_by_codex(self):
        for hour, minute in ((13, 1), (13, 14), (13, 16), (13, 29), (13, 31), (15, 59), (17, 0), (23, 0)):
            with self.subTest(at=f"{hour}:{minute:02}"):
                self.clock(hour, minute)
                refused = self.claim("inbox", "2026-11-30.1300", "codex", token="x")
                self.assertEqual((refused["status"], refused["engine"]), ("assigned", "claude"))
                run = self.codex_dispatch()
                self.assertNotEqual((run.get("job"), run.get("slot")), ("inbox", "2026-11-30.1300"))
                self.assertFalse(any(w.get("error") for w in run.get("warnings", [])), run)
                if self.state["active"] and self.state["active"]["engine"] == "codex":
                    self.op("yield", "--token", "codex", "--note", "fixture")
        self.assertNotIn(KEY, self.state["finished"])
        self.assertNotIn(KEY, self.state.get("waiting", []))

    def test_codex_holds_the_group_back_until_the_whole_turn_closes(self):
        self.clock(13, 20)
        self.assertEqual(self.op("status")["protected_window"]["engines"], ["claude"])
        self.assertEqual(self.claim("peer", "2026-11-27.1320", "codex")["status"], "waiting")
        self.assertEqual(self.codex_dispatch()["status"], "idle")
        late = self.claim("inbox", "2026-11-30.1300", "claude", token="claude")
        self.assertEqual(late["status"], "acquired")

    def test_after_turn_closes_codex_keeps_ordinary_backlog_and_late_claude_still_can_claim(self):
        self.clock(13, 31)
        run = self.codex_dispatch()
        self.assertEqual(run["status"], "running")
        self.assertNotEqual(run["job"] + "/" + run["slot"], KEY)
        self.op("yield", "--token", "codex", "--note", "fixture")
        self.assertEqual(self.claim("inbox", "2026-11-30.1300", "claude", token="claude")["status"], "acquired")

    def test_unassigned_occurrences_keep_codex_fallback(self):
        self.clock(16, 16)
        self.state["active"]["expires"] = None
        run = self.codex_dispatch()
        self.assertEqual((run["job"], run["slot"]), ("inbox", "2026-11-30.1600"))

    def test_wait_never_queues_an_assigned_slot_for_the_other_engine(self):
        self.clock(12, 50)
        self.assertEqual(self.op("wait", "--job", "inbox", "--slot", "2026-11-30.1300",
                                 "--engine", "codex")["status"], "assigned")
        self.assertEqual(self.op("wait", "--job", "inbox", "--slot", "2026-11-30.1300")["status"], "assigned")
        self.assertNotIn(KEY, self.state["waiting"])

    def test_unresolved_provider_action(self):
        # A stale holder's own uncertain action is reconciled only by its slot, as before.
        self.op("begin", "--token", "stale", "--effect", "send-1", "--note", "unknown")
        self.clock(13, 6)
        self.assertEqual(self.claim("inbox", "2026-11-30.1300", "claude")["status"], "resume-first")
        self.assertEqual(self.claim("inbox", "2026-11-28.0700", "codex", token="r")["status"], "acquired")
        self.op("resolve", "--token", "r", "--effect", "send-1", "--note", "verified")
        self.op("yield", "--token", "r", "--note", "settled")
        self.assertEqual(self.claim("inbox", "2026-11-30.1300", "claude", token="c")["status"], "acquired")
        # Claude's own open action on the assigned slot is never settled by Codex; isolate frees the group.
        self.op("begin", "--token", "c", "--effect", "send-2", "--note", "unknown")
        self.clock(15, 0)
        self.assertEqual(self.claim("inbox", "2026-11-30.1300", "codex")["status"], "assigned")
        self.assertEqual(self.op("isolate", "--job", "inbox", "--slot", "2026-11-30.1300", "--effect", "send-2",
                                 "--scope", "thread-1", "--note", "await provider")["status"], "isolated")
        self.assertEqual(self.claim("peer", "2026-11-27.1320", "codex", token="p")["status"], "acquired")
        self.assertIn("send-2", self.op("status")["held"])

    def test_unassign_returns_ordinary_coverage(self):
        self.op("unassign", "--job", "inbox", "--slot", "2026-11-30.1300")
        self.assertNotIn("assigned", self.state)
        self.clock(13, 16)
        self.assertEqual(self.claim("inbox", "2026-11-30.1300", "codex")["status"], "acquired")

    def test_pinned_hosted_gate_preserves_the_assignment(self):
        pin = "4fdffead3d3823a28d9ba7829fb51ce45a718547"
        source = subprocess.run(["git", "-C", str(BIN), "show", pin + ":bin/marketing_gate.py"], capture_output=True)
        if source.returncode:
            self.skipTest("pinned release unavailable in shallow checkout")
        path = self.root / "pinned_gate.py"
        path.write_bytes(source.stdout)
        import importlib.util
        spec = importlib.util.spec_from_file_location("pinned_gate", path)
        pinned = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pinned)
        self.clock(13, 7)
        state = copy.deepcopy(self.state)
        args = pinned.parse_args([*self.prefix, "claim", "--job", "inbox", "--slot", "2026-11-30.1300",
                                  "--engine", "claude"])
        self.assertEqual(pinned.transition(state, args, self.now, "t")["status"], "acquired")
        self.assertEqual(state["assigned"], self.state["assigned"])


if __name__ == "__main__":
    unittest.main()
