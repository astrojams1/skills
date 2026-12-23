#!/usr/bin/env python3
"""Read the checkout's private campaign files. No network, credentials, writes or sends.
Canonical source: astrojams1/skills, skills/marketing-research/scripts/brief.py
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

METRICS = {
    "apps": "first-time downloads",
    "books": "paid copies a week",
    "pipsqueak": "active SLPs",
    "cleanstreets": "recurring USD/month",
    "vegas": "real yeses",
    "money-coaching": "completed applications from people who fit",
}
CLOSED = {"linkedin", "reddit"}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def fields(row, required, optional=""):
    need(isinstance(row, dict), "expected an object")
    keys = set(required.split())
    need(keys <= row.keys() <= keys.union(optional.split()), "check fields for " + required)
    for k, v in row.items():
        if isinstance(v, str):
            scrubbed = re.sub(r"\b\d{4}-\d\d-\d\d(?:\.\d{4})?\b", "", v)
            need(v.strip() and not re.search(r"@|https?://|(?:\d[ .()-]*){10}", scrubbed, re.I),
                 "remove blank text, contact data, URLs or long IDs from " + k)
        else:
            need(k in ("sources", "signals", "campaigns", "channels") and isinstance(v, list)
                 or k == "count" and type(v) is int and v > 0, "invalid value for " + k)


def unique(rows, field):
    ids = [r[field] for r in rows]
    need(all(SLUG.fullmatch(k) for k in ids) and len(ids) == len(set(ids)),
         "use distinct lowercase slugs for " + field)


def reference(root, value):
    path = (root / value.split("#", 1)[0]).resolve()
    need(root in path.parents and path.is_file(), "missing local source, proof or register")


def inspect(root, record, today, plan):
    fields(record, "schema business scope sources signals campaigns")
    need(record.get("schema") == "v1", "unknown schema")
    scope, business = record["scope"], record["business"]
    need(business in METRICS and SLUG.fullmatch(scope), "bad business or scope")
    profile = {}
    if business == "apps":
        profile = json.loads((root / "marketing/apps" / (scope + ".json")).read_text())
        need(profile["id"] == scope and profile["stage"] == "live", "app is outside live marketing")
    sources, signals = record["sources"], record["signals"]
    need(sources, "name the feedback sources")
    unique(sources, "name")
    checks, tasks = {}, []
    for s in sources:
        fields(s, "name checked status ref")
        reference(root, s["ref"])
        checked = date.fromisoformat(s["checked"])
        need(checked <= today and s["status"] in ("read", "unknown"), "invalid source check")
        checks[s["name"]] = checked
        if s["status"] == "unknown" or checked < today:
            tasks.append("refresh " + s["name"])
    unique(signals, "id")
    groups = defaultdict(Counter)
    notes = defaultdict(list)
    seen = set()
    for s in signals:
        fields(s, "id source date ref theme kind count finding")
        need(s["source"] in checks and date.fromisoformat(s["date"]) <= checks[s["source"]],
             "signal outside source coverage")
        reference(root, s["ref"])
        need(SLUG.fullmatch(s["theme"]) and s["kind"] in ("supports", "challenges", "past", "indirect"),
             "unknown theme or evidence type")
        key = (s["theme"], s["ref"].strip().casefold())
        need(key not in seen, "same evidence twice in one theme")
        seen.add(key)
        groups[s["theme"]][s["kind"]] += s["count"]
        notes[s["theme"]].append((s["id"], s["finding"]))
    campaigns = record["campaigns"]
    unique(campaigns, "id")
    results = []
    for c in campaigns:
        fields(c, "id theme audience message proof next_step gap okr lift register baseline measure bar "
               "state review channels", "started result result_ref decided")
        reference(root, c["proof"])
        reference(root, c["register"])
        need(SLUG.fullmatch(c["theme"]), "invalid campaign theme")
        state = c["state"]
        need(state in ("proposed", "running", "kept", "changed", "retired"), "invalid campaign state")
        closed = state in ("kept", "changed", "retired")
        review = date.fromisoformat(c["review"])
        if state != "proposed":
            start = date.fromisoformat(c["started"])
            need(start <= today and start <= review <= start + timedelta(days=7), "first read outside seven days")
        else:
            need("started" not in c, "a proposal has no launch date")
        if closed:
            reference(root, c["result_ref"])
            need(start <= date.fromisoformat(c["decided"]) <= today and c["result"], "missing verdict")
        else:
            need(not {"result", "result_ref", "decided"}.intersection(c), "open work has a final verdict")
        need(c["okr"].startswith(("okr:" + business + "/", "okr:new:" + business + "/"))
             and re.fullmatch(r"okr:(?:new:)?[a-z0-9-]+/[a-z0-9-]+", c["okr"]), "wrong effort")
        need(re.fullmatch(r"\+\$?\d+(?:\.\d+)?(?:/mo(?:nth)?)? .+", c["lift"]), "name the expected lift")
        holds = []
        if not closed and not c["okr"].startswith("okr:new:"):
            line = next((x for x in plan.splitlines() if x.startswith("| ") and
                         f"`{c['okr']}`" in x), "")
            if not line or re.search(r"\|\s*(killed|retired|paused)\b", line, re.I):
                holds.append("check inactive effort " + c["okr"])
        arms = c["channels"]
        unique(arms, "channel")
        need(len(arms) >= 2 and len({a["angle"].strip().casefold() for a in arms}) == len(arms),
             "give different channels distinct treatments")
        for arm in arms:
            fields(arm, "channel owner angle measure state", "receipt reason")
            channel, status = arm["channel"], arm["state"]
            need(not CLOSED.intersection(channel.split("-")), "closed channel")
            need(SLUG.fullmatch(arm["owner"]) and status in ("planned", "live", "held", "unknown", "stopped"),
                 "invalid channel owner or state")
            if status == "live":
                need(state != "proposed", "proposal cannot have a live asset")
                reference(root, arm["receipt"])
            if status in ("unknown", "held", "stopped"):
                need(arm.get("reason"), "record the reason or uncertain action")
            if not closed and status == "unknown":
                tasks.append(c["id"] + ": reconcile " + channel + " before retry")
            if not closed and status in ("planned", "live") and channel in (profile.get("stopped") or {}):
                holds.append("stopped channel " + channel)
        if state == "running":
            need(any(a["state"] == "live" for a in arms), "missing launch receipt")
        counts = groups.get(c["theme"], Counter())
        if counts["challenges"]:
            support = "conflicting" if counts["supports"] else "challenged"
        elif counts["supports"]:
            support = "recurring" if counts["supports"] > 1 else "single"
        else:
            support = "hypothesis"
        due = not closed and review <= today
        if not closed:
            tasks.extend(c["id"] + ": " + x for x in holds)
            if due:
                tasks.append(c["id"] + (": revisit proposal" if state == "proposed" else ": measure now"))
        results.append(dict(c, support=support, due=due, holds=holds))
    for theme in sorted(set(groups) - {c["theme"] for c in campaigns if c["state"] in ("proposed", "running")}):
        tasks.append("compare " + theme + " with current copy and prior verdicts")
    if not any(c["state"] in ("proposed", "running") for c in campaigns):
        tasks.append("weigh a new brief against past verdicts")
    metric = profile.get("goal") if business == "apps" and not profile.get("appStoreId") else METRICS[business]
    return dict(scope=scope, business=business, metric=metric, tasks=tasks,
                themes={k: dict(counts=dict(v), findings=notes[k]) for k, v in groups.items()}, campaigns=results)


def report(root, today):
    root = root.resolve()
    plan = (root / "OKR.md").read_text()
    files = sorted((root / ".campaigns").glob("*.json"))
    need(files, "no private briefs")
    rows = []
    for path in files:
        try:
            rec = json.loads(path.read_text())
            need(path.stem == rec["scope"], "wrong scope for file")
            rows.append(inspect(root, rec, today, plan))
        except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
            raise ValueError(path.name + ": " + str(error)) from error
    need(len({r["business"] for r in rows}) == 1, "mixed business files")
    unique([c for r in rows for c in r["campaigns"]], "id")
    if (root / "marketing/apps").is_dir():
        live = {p.stem for p in (root / "marketing/apps").glob("*.json")
                if json.loads(p.read_text())["stage"] == "live"}
        need(all(r["business"] == "apps" for r in rows) and live == {r["scope"] for r in rows},
             "match live profiles: " + ", ".join(sorted(live.symmetric_difference({r["scope"] for r in rows}))))
    return rows


def check_copies(root):
    here = Path(__file__).resolve().parent
    for canonical, name in [(here / "brief.py", "brief.py"),
                            (here.parent / "references" / "campaigns.md", "README.md")]:
        need(canonical.read_bytes() == (root / ".campaigns" / name).read_bytes(),
             "update .campaigns/" + name + " from the shared source")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--on", type=date.fromisoformat, default=datetime.now(ZoneInfo("America/Los_Angeles")).date())
    parser.add_argument("--check-copies", action="store_true", help="Run from the shared source to check private copies")
    parser.add_argument("--scope")
    parser.add_argument("--owner")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    try:
        if args.check_copies:
            check_copies(args.repo)
        rows = report(args.repo, args.on)
        if args.scope:
            rows = [r for r in rows if r["scope"] == args.scope]
            need(rows, "unknown scope")
        for row in rows:
            if args.owner:
                for c in row["campaigns"]:
                    c["channels"] = [a for a in c["channels"] if a["owner"] == args.owner]
                row["campaigns"] = [c for c in row["campaigns"] if c["channels"]]
            if args.summary:
                row["themes"] = {k:v["counts"] for k,v in row["themes"].items()}
                row["campaigns"] = [{k:c[k] for k in ("id", "state", "support", "review", "due", "holds")}
                                    for c in row["campaigns"]]
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
