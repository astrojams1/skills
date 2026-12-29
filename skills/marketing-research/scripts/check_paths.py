"""Match this week's public checks to the current private growth goals, without copying the plan."""
import argparse
import json
import re
import sys
from pathlib import Path


def problems(text, goals=None):
    section = re.search(r"^## Customer paths[ \t]*$(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not section:
        return ["missing Customer paths"]
    seen, errors = set(), []
    for line in section[1].splitlines():
        if not line.startswith("|"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if cols[0] == "Goal" or re.fullmatch(r"[-: ]+", cols[0]):
            continue
        key = cols[0].strip("`")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", key):
            errors.append("expected a goal ID")
            continue
        if key in seen:
            errors.append("duplicate customer path for " + key)
        seen.add(key)
        if len(cols) < 4 or any(c.lower() in {"", "-", "tbd", "n/a"} for c in cols[1:4]):
            errors.append(key + " needs a checked step, choice and next measure")
        elif not re.search(r"\[[^]]+\]\(https://[^ )]+\)", cols[1]):
            errors.append(key + " needs a link to the evidence")
        if len(cols) != 5 or not re.fullmatch(r"(Try|Learn|Pass)\b.{1,5}\w.+", cols[4]) or len(cols[4].split()) < 5:
            errors.append(key + " needs a peer exchange decision (Try, Learn or Pass) and a reason")
    if not seen:
        errors.append("no customer paths")
    if goals is not None:
        wanted = {p["id"] for p in goals["projects"]}
        if not wanted:
            errors.append("empty plan")
        if wanted - seen:
            errors.append("missing active goals: " + ", ".join(sorted(wanted - seen)))
        if seen - wanted:
            errors.append("check goals outside the plan: " + ", ".join(sorted(seen - wanted)))
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("goals", type=argparse.FileType("r"), help="private okrs.json, or - for stdin")
    parser.add_argument("--brief", type=Path, default=Path(__file__).resolve().parents[1] / "ledger/briefs/latest.md")
    args = parser.parse_args()
    plan = json.load(args.goals)
    errors = problems(args.brief.read_text(), plan)
    if errors:
        sys.exit("\n".join(errors))
    print(f"All {len(plan['projects'])} goals have an evidence link, choice, next measure and peer decision.")
