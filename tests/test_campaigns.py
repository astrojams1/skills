"""Run the same private handoff that each business uses. No network or customer data."""
import copy
import importlib.util
import json
from datetime import date
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/marketing-research/scripts/brief.py"
spec = importlib.util.spec_from_file_location("brief", SCRIPT)
brief = importlib.util.module_from_spec(spec)
spec.loader.exec_module(brief)
TODAY = date(2026, 12, 19)


class Handoff(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / ".campaigns").mkdir()
        (self.root / "notes.md").write_text("Test evidence")
        self.file = self.root / ".campaigns/example.json"
        self.c = dict(id="sample", theme="setup", audience="owners", message="Try a sample",
                      proof="notes.md#tool", gap="No example", next_step="Try it",
                      okr="okr:vegas/demo", lift="+1 real yes", register="notes.md#trial",
                      baseline="No signups", bar="One new signup", measure="Unique signups",
                      state="proposed", review="2026-12-19",
                      channels=[dict(channel=ch, owner=ch, angle=angle, state="planned", measure="clicks")
                                for ch, angle in [("site", "Show a sample"), ("email", "Ask what is hard")]])
        self.row = dict(schema="v1", business="vegas", scope="example",
                        sources=[dict(name="inbox", checked="2026-12-19", ref="notes.md", status="read")],
                        signals=[], campaigns=[self.c])
        self.plan = self.root / "OKR.md"
        self.plan.write_text("| " + chr(96) + "okr:vegas/demo" + chr(96) + " Test | live |")

    def read(self):
        self.file.write_text(json.dumps(self.row))
        return brief.report(self.root, TODAY)[0]

    def signal(self, slug, kind):
        return dict(id=slug, theme="setup", date="2026-12-18", ref="notes.md#" + slug,
                    count=1, source="inbox", kind=kind, finding="A question about getting started")

    def test_book_campaign_has_its_own_goal_without_an_app_profile(self):
        self.row.update(business="books")
        self.c["okr"] = "okr:books/first-essay"
        self.plan.write_text("| `okr:books/first-essay` Test | live |")
        result = self.read()
        self.assertEqual(result["metric"], "paid copies a week")
        self.assertEqual(result["campaigns"][0]["holds"], [])

    def test_evidence(self):
        signals = self.row["signals"]
        for kind, expected in [("past","hypothesis"), ("indirect","hypothesis"), ("supports","single"),
                               ("supports","recurring"), ("challenges","conflicting")]:
            signals.append(self.signal("s-" + str(len(signals)), kind))
            self.assertEqual(self.read()["campaigns"][0]["support"], expected)
        self.assertTrue(self.read()["campaigns"][0]["due"])
        signals.append(dict(signals[0], id="copy"))
        with self.assertRaises(ValueError):
            self.read()

    def test_unknown_is_not_zero_or_a_second_send(self):
        self.row["sources"][0]["status"] = "unknown"
        self.c["channels"][0].update(state="unknown", reason="Check receipt")
        self.assertEqual(self.read()["tasks"][:2], ["refresh inbox", "sample: reconcile site before retry"])
        self.assertEqual(self.read(), self.read())

    def test_no_contact_fields_and_local_sources_only(self):
        initial = copy.deepcopy(self.row)
        for value in [dict(body="unsafe"), dict(message="abc@example.com"), dict(proof="../private"),
                      dict(okr="okr:other/demo"), dict(register="missing.md"), dict(lift="later")]:
            self.row = copy.deepcopy(initial)
            self.row["campaigns"][0].update(value)
            with self.assertRaises(ValueError):
                self.read()

    def test_channels(self):
        original = self.c["channels"]
        for change in [dict(channel="reddit"), dict(channel="linkedin-post"), dict(channel="site"),
                       dict(angle=original[0]["angle"]), dict(state="live"), dict(state="held")]:
            self.c["channels"] = [original[0], dict(original[1], **change)]
            with self.assertRaises(ValueError):
                self.read()
        self.c["channels"] = original[:1]
        with self.assertRaises(ValueError):
            self.read()

    def test_first_read_and_verdict(self):
        self.c.update(state="running", started="2026-12-11")
        self.c["channels"][0].update(state="live", receipt="notes.md#first")
        with self.assertRaises(ValueError):
            self.read()
        self.c["started"] = "2026-12-12"
        self.assertIn("sample: measure now", self.read()["tasks"])
        self.c.update(state="retired", result="No conversions", decided="2026-12-19")
        with self.assertRaises(ValueError):
            self.read()
        self.c.update(result_ref="notes.md#verdict")
        self.assertFalse(self.read()["campaigns"][0]["due"])

    def test_app_and_effort_eligibility(self):
        self.row["business"] = "apps"
        self.c["okr"] = "okr:apps/demo"
        folder = self.root / "marketing/apps"
        folder.mkdir(parents=True)
        p = folder / "example.json"
        p.write_text(json.dumps(dict(id="example", stage="unfinished")))
        with self.assertRaises(ValueError):
            self.read()
        p.write_text(json.dumps(dict(id="example", stage="live", appStoreId="123", stopped={"site": True})))
        self.plan.write_text("| " + chr(96) + "okr:apps/demo" + chr(96) + " Example | killed |")
        self.assertEqual(len(self.read()["campaigns"][0]["holds"]), 2)
        (folder / "another.json").write_text(json.dumps(dict(id="another", stage="live")))
        with self.assertRaises(ValueError):
            self.read()

    def test_private_copy_drift(self):
        folder = self.root / ".campaigns"
        (folder / "brief.py").write_bytes(SCRIPT.read_bytes())
        (folder / "README.md").write_bytes((SCRIPT.parents[1] / "references/campaigns.md").read_bytes())
        brief.check_copies(self.root)
        (folder / "README.md").write_text("older guide")
        with self.assertRaises(ValueError):
            brief.check_copies(self.root)

    def test_slot_and_monthly_lift(self):
        self.c.update(lift="+$150/month in the plan", register="notes.md#2026-12-19.1240")
        self.assertEqual(self.read()["scope"], "example")
        self.c.update(message="Call 555-123-4567")
        with self.assertRaises(ValueError):
            self.read()

    def test_private_owner_view(self):
        self.read()
        raw = subprocess.check_output([sys.executable, str(SCRIPT), "--repo", str(self.root),
                                      "--on", TODAY.isoformat(), "--owner", "site", "--scope", "example"])
        arms = json.loads(raw)[0]["campaigns"][0]["channels"]
        self.assertEqual([a["channel"] for a in arms], ["site"])


if __name__ == "__main__":
    unittest.main()
