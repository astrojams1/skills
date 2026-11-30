"""Version 5: one lease per job, any engine, newest occurrence wins, actions fenced per object."""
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
import marketing_mcp as mcp

ZONE = "America/Los_Angeles"


def at(day, hour, minute=0):
    return due.instant(f"2026-11-{day:02}T{hour:02}:{minute:02}:00-08:00")


class Fixture:
    """An in-memory version 5 group with Claude as primary for every scheduled job."""

    def __init__(self, jobs=("inbox", "patreon", "field"), primary="claude", grace=15):
        self.state = gate.empty()
        self.state["version"] = 3
        self.now = at(30, 6)
        words = ["upgrade", "--to", "5", "--primary", primary, "--grace-minutes", str(grace)]
        for job in jobs:
            words += ["--job", job]
        assert self.op(*words)["status"] == "ready"

    def op(self, *words, token="t"):
        args = gate.parse_args(["--repo", "/nonexistent", "--group", "streets", *words])
        return gate.transition(self.state, args, self.now, token)

    def claim(self, job, slot, engine, token=None, *extra):
        return self.op("claim", "--job", job, "--slot", slot, "--engine", engine, *extra, token=token or engine)

    def tok(self, name, *words):
        return self.op(*words[:1], "--token", name, *words[1:])


class IndependentJobs(unittest.TestCase):
    def test_a_long_patreon_run_never_blocks_the_inbox(self):
        # Nov 30: the 09:20 Patreon pass held the whole group until 10:24 and the inbox waited.
        f = Fixture()
        f.now = at(30, 9, 36)
        self.assertEqual(f.claim("patreon", "2026-11-30.0920", "codex")["status"], "acquired")
        f.now = at(30, 10, 0)
        got = f.claim("inbox", "2026-11-30.1000", "claude")
        self.assertEqual(got["status"], "acquired")
        self.assertEqual(set(f.state["leases"]), {"patreon", "inbox"})

    def test_two_engines_never_hold_the_same_job(self):
        f = Fixture()
        f.now = at(30, 13, 1)
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "claude")["status"], "acquired")
        f.now = at(30, 13, 20)
        busy = f.claim("inbox", "2026-11-30.1300", "codex")
        self.assertEqual((busy["status"], busy["engine"]), ("busy", "claude"))
        busy = f.claim("inbox", "2026-11-30.1300", "gemini")
        self.assertEqual(busy["status"], "busy")

    def test_simultaneous_writers_through_git_compare_and_swap(self):
        with tempfile.TemporaryDirectory() as tmp:
            remote, work = Path(tmp) / "remote.git", Path(tmp) / "work"
            subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
            subprocess.run(["git", "clone", "-q", str(remote), str(work)], check=True, capture_output=True)
            base = [sys.executable, str(BIN / "marketing_gate.py"), "--repo", str(work), "--group", "g"]
            run = lambda *a: json.loads(subprocess.run(base + list(a), capture_output=True, text=True).stdout)
            self.assertEqual(run("init")["status"], "ready")
            self.assertEqual(run("upgrade", "--to", "5")["status"], "ready")
            procs = [subprocess.Popen(base + ["claim", "--job", "inbox", "--slot", "2026-11-30.1300",
                                              "--engine", engine], stdout=subprocess.PIPE, text=True)
                     for engine in ("claude", "codex", "gemini", "claude")]
            replies = [json.loads(p.communicate()[0]) for p in procs]
            self.assertEqual([r["status"] for r in replies].count("acquired"), 1, replies)
            status = run("status")
            self.assertEqual(status["version"], 5)
            self.assertEqual(list(status["leases"]), ["inbox"])
            self.assertNotIn("owner", status["leases"]["inbox"])


class PrimaryEngine(unittest.TestCase):
    def test_primary_gets_first_access_then_any_engine(self):
        f = Fixture()
        for minute in (0, 5, 14):
            f.now = at(30, 13, minute)
            refused = f.claim("inbox", "2026-11-30.1300", "codex")
            self.assertEqual((refused["status"], refused["primary"]), ("not-yet", "claude"))
        self.assertEqual(f.state["leases"], {})
        f.now = at(30, 13, 15)
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "gemini")["status"], "acquired")

    def test_delayed_primary_finds_the_fallback_and_steps_aside(self):
        f = Fixture()
        f.now = at(30, 13, 16)
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "codex")["status"], "acquired")
        f.now = at(30, 13, 20)
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "claude")["status"], "busy")
        f.tok("codex", "done", "--note", "receipt")
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "claude")["status"], "done")

    def test_primary_that_stops_early_can_be_relieved_at_once(self):
        f = Fixture()
        f.now = at(30, 13, 1)
        f.claim("inbox", "2026-11-30.1300", "claude")
        f.now = at(30, 13, 4)
        f.tok("claude", "yield", "--note", "out of credits; next: read thread 3")
        got = f.claim("inbox", "2026-11-30.1300", "codex")
        self.assertEqual((got["status"], got["checkpoint"], got["attempt"]), ("acquired", "out of credits; next: read thread 3", 2))

    def test_absent_owner_crash_is_recovered_after_one_short_lease(self):
        f = Fixture()
        f.now = at(30, 13, 1)
        f.claim("inbox", "2026-11-30.1300", "claude")
        f.now = at(30, 13, 45)
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "codex")["status"], "busy")
        f.now = at(30, 13, 47)
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "codex")["status"], "acquired")
        f.now = at(30, 13, 48)
        self.assertEqual(f.tok("claude", "checkpoint", "--note", "late heartbeat")["status"], "lost")

    def test_no_policy_means_anyone_immediately_and_policy_is_configurable(self):
        f = Fixture(jobs=())
        f.now = at(30, 13, 0)
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "gemini")["status"], "acquired")
        f.op("configure", "--job", "field", "--primary", "codex", "--grace-minutes", "10")
        f.now = at(30, 10, 31)
        self.assertEqual(f.claim("field", "2026-11-30.1030", "claude")["status"], "not-yet")
        self.assertEqual(f.claim("field", "2026-11-30.1030", "codex")["status"], "acquired")
        f.op("configure", "--job", "field", "--primary", "none")
        self.assertNotIn("policy", f.state)


class Assignment(unittest.TestCase):
    def test_assigned_occurrence_is_never_fallback_and_other_occurrences_stay_shared(self):
        f = Fixture()
        f.op("assign", "--job", "inbox", "--slot", "2026-11-30.1300", "--engine", "claude",
             "--note", "James 2026-11-30: I want Claude to have it")
        for hour, minute in ((13, 16), (13, 40), (15, 59)):
            f.now = at(30, hour, minute)
            refused = f.claim("inbox", "2026-11-30.1300", "codex")
            self.assertEqual((refused["status"], refused["engine"]), ("assigned", "claude"))
        f.now = at(30, 16, 16)
        self.assertEqual(f.claim("inbox", "2026-11-30.1600", "codex")["status"], "acquired")
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "claude")["status"], "superseded")


class Backlog(unittest.TestCase):
    def test_stale_occurrences_cannot_run_after_a_newer_one(self):
        f = Fixture()
        f.now = at(30, 10, 1)
        f.claim("inbox", "2026-11-30.1000", "claude")
        f.tok("claude", "done", "--note", "receipt")
        for slot in ("2026-11-27.0700", "2026-11-28.0700", "2026-11-30.0700"):
            got = f.claim("inbox", slot, "codex")
            self.assertEqual((got["status"], got["by"]), ("superseded", "2026-11-30.1000"))

    def test_newest_occurrence_replaces_an_idle_older_one_and_inherits_its_notes(self):
        f = Fixture()
        f.now = at(28, 7, 20)
        f.claim("inbox", "2026-11-28.0700", "codex")
        f.tok("codex", "checkpoint", "--note", "threads 1-4 answered; next thread 5")
        f.tok("codex", "yield", "--note", "quota; next thread 5")
        f.now = at(30, 13, 1)
        got = f.claim("inbox", "2026-11-30.1300", "claude")
        self.assertEqual(got["status"], "acquired")
        self.assertEqual(got["carryover"], [{"slot": "2026-11-28.0700", "checkpoint": "quota; next thread 5"}])
        self.assertTrue(f.state["finished"]["inbox/2026-11-28.0700"].startswith("superseded by 2026-11-30.1300"))
        self.assertEqual(f.claim("inbox", "2026-11-28.0700", "codex")["status"], "done")

    def test_a_live_older_run_is_asked_to_hand_over_within_fifteen_minutes(self):
        f = Fixture()
        f.now = at(30, 12, 50)
        f.claim("inbox", "2026-11-30.1000", "codex")  # a late fallback of the 10:00 run
        f.now = at(30, 13, 1)
        busy = f.claim("inbox", "2026-11-30.1300", "claude")
        self.assertEqual((busy["status"], busy["retry_at"]), ("busy", at(30, 13, 16).isoformat()))
        reply = f.tok("codex", "checkpoint", "--note", "thread 2 answered")
        self.assertEqual(reply["expires"], at(30, 13, 16).isoformat())
        f.tok("codex", "yield", "--note", "handed to 13:00; thread 3 next")
        got = f.claim("inbox", "2026-11-30.1300", "claude")
        self.assertEqual(got["status"], "acquired")
        self.assertEqual(got["carryover"][0]["checkpoint"], "handed to 13:00; thread 3 next")

    def test_an_owner_that_ignores_the_handoff_is_fenced(self):
        f = Fixture()
        f.now = at(30, 12, 50)
        f.claim("inbox", "2026-11-30.1000", "codex")
        f.now = at(30, 13, 1)
        f.claim("inbox", "2026-11-30.1300", "claude")
        f.now = at(30, 13, 17)
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "claude")["status"], "acquired")
        self.assertEqual(f.tok("codex", "checkpoint", "--note", "still going")["status"], "lost")

    def test_events_are_separate_lanes(self):
        f = Fixture(jobs=("cloud",))
        f.now = at(30, 13, 11)
        f.claim("cloud", "2026-11-30.1310", "claude")
        self.assertEqual(f.claim("cloud", "issue.301.1764536000", "codex", "issue")["status"], "acquired")

    def test_yield_with_retry_time_keeps_the_occurrence_for_later(self):
        f = Fixture()
        f.now = at(30, 13, 1)
        f.claim("inbox", "2026-11-30.1300", "claude")
        self.assertEqual(f.tok("claude", "yield", "--note", "provider down", "--retry-minutes", "30")["status"], "yielded")
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "codex")["status"], "deferred")
        f.now = at(30, 13, 32)
        self.assertEqual(f.claim("inbox", "2026-11-30.1300", "codex")["status"], "acquired")


class OutwardActions(unittest.TestCase):
    def setUp(self):
        self.f = Fixture(jobs=())
        self.f.now = at(30, 13, 0)
        self.f.claim("inbox", "2026-11-30.1300", "claude")
        self.f.claim("patreon", "2026-11-30.1320", "codex")

    def test_same_object_is_fenced_across_jobs_and_engines(self):
        f = self.f
        self.assertEqual(f.tok("claude", "begin", "--effect", "reply.thread-a", "--scope", "gmail.thread-a",
                               "--note", "n")["status"], "started")
        held = f.tok("codex", "begin", "--effect", "patreon.thread-a", "--scope", "gmail.thread-a", "--note", "n")
        self.assertEqual(held["status"], "effect-held")
        self.assertEqual(f.tok("codex", "begin", "--effect", "post.1", "--scope", "patreon.post-1",
                               "--note", "n")["status"], "started")

    def test_an_uncertain_action_holds_only_its_object(self):
        f = self.f
        f.tok("claude", "begin", "--effect", "submit.lob", "--scope", "directory.base31.org.lob-game", "--note", "n")
        f.tok("claude", "yield", "--note", "submission timed out; check provider")
        f.now = at(30, 16, 1)
        got = f.claim("inbox", "2026-11-30.1600", "claude", "next")
        self.assertEqual(got["reconcile"], ["submit.lob"])
        self.assertFalse(got["held"]["submit.lob"]["in_progress"])
        # The job may keep working on other objects and finish its occurrence; the hold stays.
        self.assertEqual(f.tok("next", "begin", "--effect", "submit.lob.again", "--scope",
                               "directory.base31.org.lob-game", "--note", "n")["status"], "effect-held")
        self.assertEqual(f.tok("next", "begin", "--effect", "reply.thread-b", "--scope", "gmail.thread-b",
                               "--note", "n")["status"], "started")
        f.tok("next", "resolve", "--effect", "reply.thread-b", "--note", "sent id 9")
        self.assertEqual(f.tok("next", "done", "--note", "receipt")["status"], "done")
        self.assertIn("submit.lob", f.state["effects"])
        f.now = at(30, 19, 1)
        self.assertEqual(f.claim("inbox", "2026-11-30.1900", "codex", "later")["reconcile"], ["submit.lob"])

    def test_reconcile_then_continue(self):
        f = self.f
        f.tok("claude", "begin", "--effect", "submit.lob", "--scope", "directory.base31.org.lob-game", "--note", "n")
        f.tok("claude", "yield", "--note", "timeout")
        f.now = at(30, 16, 1)
        f.claim("inbox", "2026-11-30.1600", "claude", "next")
        self.assertEqual(f.tok("next", "resolve", "--effect", "submit.lob", "--note", "provider receipt 77")["status"],
                         "resolved")
        self.assertEqual(f.tok("next", "begin", "--effect", "reply.thread-b", "--scope", "gmail.thread-b",
                               "--note", "n")["status"], "started")
        self.assertEqual(f.tok("next", "done", "--note", "x")["status"], "reconcile")
        f.tok("next", "resolve", "--effect", "reply.thread-b", "--note", "sent id 9")
        self.assertEqual(f.tok("next", "done", "--note", "x")["status"], "done")
        self.assertEqual(f.claim("inbox", "2026-11-30.1600", "codex")["status"], "done")

    def test_another_job_cannot_settle_an_action_it_did_not_start(self):
        f = self.f
        f.tok("claude", "begin", "--effect", "reply.thread-a", "--scope", "gmail.thread-a", "--note", "n")
        self.assertEqual(f.tok("codex", "resolve", "--effect", "reply.thread-a", "--note", "x")["status"],
                         "unknown-effect")

    def test_a_live_owner_keeps_its_action_while_a_resumer_waits(self):
        f = self.f
        f.tok("claude", "begin", "--effect", "reply.thread-a", "--scope", "gmail.thread-a", "--note", "n")
        f.now = at(30, 13, 50)  # the lease expired without a yield
        got = f.claim("inbox", "2026-11-30.1300", "codex", "resumer")
        self.assertEqual((got["status"], got["reconcile"]), ("acquired", ["reply.thread-a"]))
        self.assertEqual(f.tok("resumer", "retry", "--effect", "reply.thread-a",
                               "--note", "provider shows no send")["status"], "cleared-for-retry")

    def test_receipts_are_never_repeated(self):
        f = self.f
        f.tok("claude", "begin", "--effect", "reply.thread-a", "--scope", "gmail.thread-a", "--note", "n")
        f.tok("claude", "resolve", "--effect", "reply.thread-a", "--note", "sent")
        self.assertEqual(f.tok("codex", "begin", "--effect", "reply.thread-a", "--scope", "gmail.thread-a",
                               "--note", "n")["status"], "already-resolved")

    def test_unscoped_batch_requires_an_empty_group_and_fences_its_own_job_only(self):
        f = self.f
        self.assertEqual(f.tok("claude", "begin", "--effect", "batch.1", "--note", "n")["status"], "started")
        self.assertEqual(f.tok("codex", "begin", "--effect", "post.2", "--scope", "patreon.post-2",
                               "--note", "n")["status"], "effect-held")
        f.tok("claude", "yield", "--note", "batch outcome unknown")
        self.assertEqual(f.tok("codex", "begin", "--effect", "post.2", "--scope", "patreon.post-2",
                               "--note", "n")["status"], "started")
        f.now = at(30, 16, 1)
        f.claim("inbox", "2026-11-30.1600", "claude", "next")
        self.assertEqual(f.tok("next", "done", "--note", "x")["status"], "reconcile")


class Migration(unittest.TestCase):
    def legacy(self):
        """The Nov 30 Clean Streets shape: an expired stale inbox lease, backlog and a held submission."""
        state = gate.empty()
        state.update(version=4, active={
            "job": "inbox", "slot": "2026-11-28.0700", "engine": "codex", "owner": "x", "expires": None,
            "checkpoint": "merged run 0399", "attempt": 1, "pending": {}})
        state["deferred"] = {
            "inbox/2026-11-27.1600": {"checkpoint": "older", "attempt": 2,
                                      "retry_at": "2026-11-30T20:00:00+00:00"},
            "field/2026-11-28.1830": {"checkpoint": "", "attempt": 1, "retry_at": "2026-12-01T00:00:00+00:00",
                                      "pending": {"submit.lob": "timeout"},
                                      "pending_scopes": {"submit.lob": {"scope": "directory.base31.org.lob-game",
                                                                        "evidence": "form timeout"}}},
        }
        state["waiting"] = ["patreon/2026-11-27.1320"]
        state["turn_until"] = "2026-11-30T22:51:46+00:00"
        state["protected_calendar"] = {"job": "inbox"}
        state["assigned"] = {"inbox/2026-11-30.1300": {"engine": "claude", "note": "James"}}
        state["finished"] = {"inbox/2026-11-30.0700": "receipt"}
        state["receipts"] = {"reply.x": "sent"}
        return state

    def upgrade(self, state, now, *extra):
        args = gate.parse_args(["--repo", "/x", "--group", "g", "upgrade", "--to", "5", *extra])
        return gate.transition(state, args, now, "t")

    def test_upgrade_preserves_work_and_drops_the_queue(self):
        state = self.legacy()
        reply = self.upgrade(state, at(30, 13, 5), "--job", "inbox", "--job", "field")
        self.assertEqual(reply["status"], "ready")
        self.assertEqual(state["version"], 5)
        for key in gate.LEGACY_KEYS:
            self.assertNotIn(key, state)
        self.assertEqual(state["leases"]["inbox"]["slot"], "2026-11-28.0700")
        self.assertEqual(state["leases"]["inbox"]["carryover"], [{"slot": "2026-11-27.1600", "checkpoint": "older"}])
        self.assertIn("inbox/2026-11-27.1600", state["finished"])
        self.assertEqual(state["effects"]["submit.lob"]["scopes"], ["directory.base31.org.lob-game"])
        self.assertEqual(state["effects"]["submit.lob"]["note"], "form timeout")
        self.assertEqual(state["receipts"], {"reply.x": "sent"})
        self.assertIn("inbox/2026-11-30.1300", state["assigned"])
        self.assertEqual(state["policy"]["inbox"], {"primary": "claude", "grace_minutes": 15, "timezone": ZONE})

    def test_upgrade_waits_for_a_live_owner(self):
        state = self.legacy()
        state["active"]["expires"] = at(30, 14).isoformat()
        self.assertEqual(self.upgrade(state, at(30, 13, 5))["status"], "busy")
        self.assertEqual(state["version"], 4)

    def test_after_upgrade_the_current_inbox_runs_beside_old_field_work(self):
        state = self.legacy()
        self.upgrade(state, at(30, 13, 5), "--job", "inbox")
        args = gate.parse_args(["--repo", "/x", "--group", "g", "claim", "--job", "inbox",
                                "--slot", "2026-11-30.1300", "--engine", "claude"])
        got = gate.transition(state, args, at(30, 13, 6), "c")
        self.assertEqual(got["status"], "acquired")
        self.assertEqual(got["carryover"][-1], {"slot": "2026-11-28.0700", "checkpoint": "merged run 0399"})
        self.assertIn("field", state["leases"])
        self.assertNotIn("inbox", got["reconcile"])

    def test_old_helpers_refuse_version_five_instead_of_misreading_it(self):
        # Version 4 code accepted (1, 2, 3, 4); this release must keep refusing anything newer than 5.
        with tempfile.TemporaryDirectory() as tmp:
            remote, work = Path(tmp) / "r.git", Path(tmp) / "w"
            subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
            subprocess.run(["git", "clone", "-q", str(remote), str(work)], check=True, capture_output=True)
            store = gate.GitState(str(work), "g")
            future = gate.empty()
            future["version"] = 6
            self.assertTrue(store.publish("", future))
            with self.assertRaises(RuntimeError):
                store.read(store.head())


class CloudTransport(unittest.TestCase):
    def test_prepare_and_confirm_a_version_five_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            remote, work = Path(tmp) / "r.git", Path(tmp) / "w"
            subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
            subprocess.run(["git", "clone", "-q", str(remote), str(work)], check=True, capture_output=True)
            base = ["--repo", str(work), "--group", "g"]
            gate.run(gate.parse_args(base + ["init"]))
            gate.run(gate.parse_args(base + ["upgrade", "--to", "5"]))
            proposal = mcp.prepare(gate.parse_args(base + ["claim", "--job", "inbox", "--slot",
                                                           "2026-11-30.1300", "--engine", "claude"]))
            self.assertEqual(proposal["status"], "awaiting-commit")
            receipt = json.loads(Path(proposal["receipt"]).read_text())
            self.assertTrue(receipt["expires"])
            store = gate.GitState(str(work), "g")
            head = store.head()
            state = store.read(head)
            new = json.loads(proposal["update"]["content"])
            self.assertTrue(store.publish(head, {**state, **{k: v for k, v in new.items() if k != "archive"}}))
            self.assertEqual(mcp.confirm(proposal["receipt"])["status"], "acquired")
            Path(proposal["receipt"]).unlink()


def catalog_jobs():
    daily = list(range(7))
    spec = (("inbox", ("07:00", "10:00", "13:00", "16:00")), ("patreon", ("09:20", "10:20", "11:20", "12:20")))
    return [{"id": name, "repo": "/nonexistent", "group": "streets", "timezone": ZONE,
             "from": "2026-11-20T00:00:00Z", "prompt": "brief " + name,
             "schedule": [{"at": clock, "days": daily, "pass": "full"} for clock in clocks]}
            for name, clocks in spec]


class Dispatcher(unittest.TestCase):
    def setUp(self):
        self.f = Fixture(jobs=("inbox", "patreon"))
        self.jobs = catalog_jobs()

    def dispatch(self, engine="codex", exclude=(), token=None):
        call = lambda job, *args: self.f.op(*args, token=token or engine)
        return due.dispatch(self.jobs, self.f.now, call=call, engine=engine, exclude=exclude,
                            issues=lambda job: [])

    def test_nov30_replay_absent_claude_gets_current_inbox_covered_not_backlog(self):
        f = self.f
        f.now = at(30, 9, 36)
        got = self.dispatch()  # Claude never started 07:00, so the fallback covers it first.
        self.assertEqual((got["job"], got["slot"]), ("inbox", "2026-11-30.0700"))
        got = self.dispatch(exclude={"streets|inbox"}, token="codex-2")
        self.assertEqual((got["job"], got["slot"], got["lane"]), ("patreon", "2026-11-30.0920", "patreon"))
        f.now = at(30, 9, 50)
        f.op("done", "--note", "inbox receipt", "--token", "codex")
        f.now = at(30, 10, 5)  # Claude's 10:00 start is inside its 15 minutes; Patreon is still running.
        self.assertEqual(self.dispatch(exclude={"streets|patreon"})["status"], "idle")
        f.now = at(30, 10, 16)
        got = self.dispatch(exclude={"streets|patreon"}, token="codex-3")
        self.assertEqual((got["job"], got["slot"], got["missed"]), ("inbox", "2026-11-30.1000", []))
        self.assertNotIn("inbox/2026-11-27", json.dumps(f.state))

    def test_newest_occurrence_lists_what_it_replaces(self):
        f = self.f
        f.now = at(30, 13, 16)
        got = self.dispatch(exclude={"streets|patreon"})
        self.assertEqual((got["job"], got["slot"]), ("inbox", "2026-11-30.1300"))
        self.assertEqual([m["slot"] for m in got["missed"]],
                         ["2026-11-29.1300", "2026-11-29.1600", "2026-11-30.0700", "2026-11-30.1000"])

    def test_any_engine_name_and_live_lanes_are_skipped(self):
        f = self.f
        f.now = at(30, 13, 1)
        f.claim("inbox", "2026-11-30.1300", "claude")
        f.now = at(30, 13, 21)
        got = self.dispatch(engine="gemini")
        self.assertEqual((got["job"], got["gate"]["engine"]), ("patreon", "gemini"))
        self.assertEqual(self.dispatch(engine="gemini", token="g2")["status"], "idle")

    def test_assigned_occurrence_is_skipped_quietly(self):
        f = self.f
        f.op("assign", "--job", "inbox", "--slot", "2026-11-30.1300", "--engine", "claude", "--note", "James")
        f.now = at(30, 13, 31)
        f.claim("patreon", "2026-11-30.1220", "claude")
        got = self.dispatch()
        self.assertEqual((got["status"], got["warnings"]), ("idle", []))

    def test_worker_finish_reads_version_five_lanes(self):
        import marketing_worker as worker
        f = self.f
        f.now = at(30, 13, 21)
        claim = self.dispatch()
        call = lambda job, *args: f.op(*args, token=claim["gate"]["token"])
        self.assertEqual(worker.occupancy(claim), "streets|patreon")
        self.assertEqual(worker.finish(claim, call=call), "yielded")
        self.assertIsNone(f.state["leases"]["patreon"]["expires"])
        again = self.dispatch(token="second")
        f.op("done", "--note", "receipt", "--token", "second")
        self.assertEqual(worker.finish(again, call=lambda job, *args: f.op(*args, token="x")), "completed")


class TokenFile(unittest.TestCase):
    """Nov 30 15:20: a run printed its claim through a redacting filter and lost the token."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        remote, self.work = self.dir / "r.git", self.dir / "w"
        subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
        subprocess.run(["git", "clone", "-q", str(remote), str(self.work)], check=True, capture_output=True)
        self.base = ["--repo", str(self.work), "--group", "g"]
        gate.run(gate.parse_args(self.base + ["init"]))
        gate.run(gate.parse_args(self.base + ["upgrade", "--to", "5"]))
        self.token = self.dir / "private" / "token"
        self.token.parent.mkdir()

    def gate(self, *words):
        return gate.run(gate.parse_args(self.base + list(words)))

    def claim(self):
        return self.gate("claim", "--job", "patreon", "--slot", "2026-11-30.1520", "--engine", "claude",
                         "--token-file", str(self.token))

    def test_token_never_printed_and_a_repeated_claim_returns_the_same_lease(self):
        first = self.claim()
        self.assertEqual(first["status"], "acquired")
        self.assertNotIn("token", first)
        self.assertEqual(oct(self.token.stat().st_mode & 0o777), "0o600")
        again = self.claim()
        self.assertEqual((again["status"], again["attempt"]), ("acquired", 1))
        self.assertEqual(self.gate("claim", "--job", "patreon", "--slot", "2026-11-30.1520",
                                   "--engine", "codex")["status"], "busy")
        self.assertEqual(self.gate("checkpoint", "--token-file", str(self.token), "--note", "step 1")["status"], "ok")
        self.assertEqual(self.gate("done", "--token-file", str(self.token), "--note", "receipt")["status"], "done")

    def test_cloud_prepare_saves_the_token_and_omits_it_from_the_receipt(self):
        args = gate.parse_args(self.base + ["claim", "--job", "patreon", "--slot", "2026-11-30.1520",
                                            "--engine", "claude", "--token-file", str(self.token)])
        proposal = mcp.prepare(args)
        receipt = Path(proposal["receipt"])
        self.addCleanup(receipt.unlink)
        self.assertTrue(self.token.exists())
        self.assertNotIn(self.token.read_text().strip(), receipt.read_text())
        self.assertNotIn(self.token.read_text().strip(), json.dumps(proposal))


if __name__ == "__main__":
    unittest.main()
