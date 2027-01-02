#!/usr/bin/env python3
"""Read-only audit of the agent jobs scheduled on this Mac against docs/mac-schedule.md.

Lists every Claude Desktop scheduled task and Codex automation by local start time, then prints a
finding for each start outside the overnight window and for each pair of starts closer than the gap.
With samples, it also prints the hours of the past week when macOS reported memory pressure.
Exit 1 flags timing problems. Exit 2 flags missing launch paths. Changes nothing.

Run: python3 bin/mac_schedule_audit.py
"""
import argparse
import collections
import datetime
import glob
import json
import re
import sys
from pathlib import Path

HOME = Path.home()
CLAUDE_TASKS = HOME / "Library/Application Support/Claude/claude-code-sessions/*/*/scheduled-tasks.json"
CODEX_AUTOMATIONS = Path("/Volumes/ssd/.codex/automations")
SAMPLES = HOME / "Library/Application Support/CodexResourceMaintenance/samples"
WINDOW = (1, 6)  # starts from 01:00 up to (not including) 06:00, local time
GAP_MINUTES = 30
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
RRULE_DAYS = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}


def cron_field(text, low, high):
    values = set()
    for part in text.split(","):
        step = 1
        if "/" in part:
            part, step = part.split("/")
            step = int(step)
        if part == "*":
            start, end = low, high
        elif "-" in part:
            start, end = map(int, part.split("-"))
        else:
            start = end = int(part)
        values.update(range(start, end + 1, step))
    return values


def cron_starts(expr):
    """(weekday Mon=0, minute of day) for each weekly start of a 5-field cron (Sunday is 0 or 7). Ignores day of month."""
    minute, hour, _dom, _month, dow = expr.split()
    days = {(d - 1) % 7 for d in cron_field(dow, 0, 6)}
    return sorted((d, h * 60 + m) for d in days for h in cron_field(hour, 0, 23) for m in cron_field(minute, 0, 59))


def rrule_starts(rule):
    parts = dict(p.split("=", 1) for p in rule.split(";") if "=" in p)
    days = range(7) if parts.get("FREQ") == "DAILY" else [RRULE_DAYS[d] for d in parts.get("BYDAY", "").split(",") if d]
    hours = [int(h) for h in parts.get("BYHOUR", "0").split(",")]
    minutes = [int(m) for m in parts.get("BYMINUTE", "0").split(",")]
    if parts.get("FREQ") not in ("DAILY", "WEEKLY"):
        return []
    return sorted((d, h * 60 + m) for d in days for h in hours for m in minutes)


def claude_tasks(pattern=CLAUDE_TASKS):
    newest = {}
    for path in sorted(glob.glob(str(pattern)), key=lambda p: Path(p).stat().st_mtime):
        for task in json.loads(Path(path).read_text()).get("scheduledTasks", []):
            # A newer disabled record must replace a previously active one.
            newest[task["id"]] = task
    return [task for task in newest.values() if task.get("enabled")]


def launch_problems(tasks):
    """Check active registrations. A recorded dispatch time can also be a skip."""
    out = []
    for task in tasks:
        for key, label, check in (("cwd", "working directory", Path.is_dir),
                                  ("filePath", "task file", Path.is_file)):
            value = task.get(key)
            if value is not None and (not value or not check(Path(value).expanduser())):
                out.append(f"Missing {label} for claude:{task['id']}. Repair {key} in the task settings.")
    return out


def claude_jobs(pattern=CLAUDE_TASKS, *, tasks=None):
    rows = claude_tasks(pattern) if tasks is None else tasks
    return [("claude", t["id"], cron_starts(t["cronExpression"])) for t in rows if t.get("cronExpression")]


def dated_jobs(tasks, now):
    """One-off deadlines are shown separately. Never repeat them each week."""
    out = []
    for t in tasks:
        value = t.get("fireAt")
        if value is None or t.get("cronExpression"):
            continue
        if isinstance(value, (int, float)):
            when = datetime.datetime.fromtimestamp(value / 1000, datetime.timezone.utc)
        else:
            when = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
        if when >= now:
            out.append((when.astimezone(), "claude:" + t["id"]))
    return sorted(out)


def codex_jobs(root=CODEX_AUTOMATIONS, *, once=None):
    jobs = []
    for path in sorted(Path(root).glob("*/automation.toml")):
        text = path.read_text()
        status = re.search(r'(?m)^status = "(.*)"$', text)
        rule = re.search(r'(?m)^rrule = "(.*)"$', text)
        local = 'execution_environment = "local"' in text or "target_thread_id" in text
        if status and status.group(1) == "ACTIVE" and rule and local:
            starts = rrule_starts(rule.group(1))
            if "COUNT=1" in rule.group(1).split(";"):
                if once is not None:
                    once.append(("codex:" + path.parent.name, starts))
                continue
            jobs.append(("codex", path.parent.name, starts))
    return jobs


def all_day(jobs):
    """Active jobs with no weekly start, such as FREQ=MINUTELY. The timetable would omit them silently."""
    return [f"{engine}:{name}" for engine, name, starts in jobs if not starts]


def findings(jobs, window=WINDOW, gap=GAP_MINUTES):
    out = []
    starts = sorted((day, minute, f"{engine}:{name}") for engine, name, times in jobs for day, minute in times)
    for day, minute, job in starts:
        if not window[0] * 60 <= minute < window[1] * 60:
            out.append(f"outside window: {job} starts {DAYS[day]} {minute // 60:02d}:{minute % 60:02d}")
    for i, (d1, m1, a) in enumerate(starts):
        for d2, m2, b in starts[i + 1:]:
            if d1 != d2 or m2 - m1 >= gap:
                break
            if a != b:
                out.append(f"too close: {a} and {b} start {m2 - m1} min apart on {DAYS[d1]}")
    return out


def pressure_hours(samples=SAMPLES, days=7):
    """{(weekday, hour): (samples under pressure, samples)} for the past `days` days."""
    end = datetime.datetime.now().astimezone()
    since = end - datetime.timedelta(days=days)
    counts = collections.defaultdict(lambda: [0, 0])
    for path in sorted(Path(samples).glob("*.jsonl"))[-days - 1:]:
        for line in path.read_text().splitlines():
            try:
                sample = json.loads(line)
                when = datetime.datetime.fromisoformat(sample["local_time"])
            except (ValueError, KeyError):
                continue
            if since <= when <= end:
                cell = counts[(when.weekday(), when.hour)]
                cell[0] += sample.get("pressure") in ("warning", "critical")
                cell[1] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-pressure", action="store_true", help="Skip the memory-pressure summary")
    args = parser.parse_args()
    tasks = claude_tasks()
    once = []
    jobs = claude_jobs(tasks=tasks) + codex_jobs(once=once)
    for day in range(7):
        row = sorted((m, f"{e}:{n}") for e, n, times in jobs for d, m in times if d == day)
        print(f"{DAYS[day]}: " + ", ".join(f"{m // 60:02d}:{m % 60:02d} {job}" for m, job in row))
    for name in all_day(jobs):
        print("All day: " + name)
    for when, name in dated_jobs(tasks, datetime.datetime.now().astimezone()):
        note = " (outside overnight hours)" if not WINDOW[0] <= when.hour < WINDOW[1] else ""
        print(f"One-off: {when:%Y-%m-%d %H:%M} {name}{note}")
    for name, starts in once:
        options = ", ".join(f"{DAYS[d]} {m // 60:02d}:{m % 60:02d}" for d, m in starts)
        print(f"One-off: {name} ({options or 'check scheduler for deadline'})")
    if not args.no_pressure and SAMPLES.exists():
        busy = sorted(((p / n, d, h) for (d, h), (p, n) in pressure_hours().items() if n and p / n >= 0.5),
                      reverse=True)
        print("Hours under memory pressure half the time or more, past 7 days: "
              + (", ".join(f"{DAYS[d]} {h:02d}:00" for _, d, h in sorted(busy, key=lambda x: (x[1], x[2])))
                 or "none"))
    problems = findings(jobs)
    missing = launch_problems(tasks)
    for line in problems + missing:
        print(line)
    if missing:
        return 2
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
