#!/usr/bin/env python3
"""Check a private article review. See references/coverage.md for the format."""
import argparse
import json
from collections import Counter
from datetime import date
from pathlib import Path

TRIAL = ("proof", "owner", "handoff", "start", "baseline", "measure", "bar", "judge", "decision")
FIELDS = {
    "applied": ("proof",),
    "covered": ("proof",),
    "skip": ("reason",),
    "live": TRIAL,
    "scheduled": TRIAL,
    "open": ("reason", "owner", "next"),
}


def unique(pairs):
    names = set()
    for key, value in pairs:
        if not key.strip() or key.strip().casefold() in names:
            raise ValueError(f"empty or repeated key {key!r}")
        names.add(key.strip().casefold())
    return dict(pairs)


def check(review, expected=None):
    if not isinstance(review, dict) or not isinstance(review.get("items"), dict) or not review["items"]:
        raise ValueError("list the source items first")
    items, results = review["items"], review.get("results", {})
    if not isinstance(results, dict):
        raise ValueError("results must map names to verdicts")
    gaps, counts, used = [], Counter(), set()
    resolved = 0
    if expected is not None and len(items) != expected:
        gaps.append(f"source lists {expected} items, review lists {len(items)}")
    for item, places in items.items():
        prior_gaps = len(gaps)
        if not isinstance(places, dict) or not places:
            gaps.append(f"{item} needs a fit check")
            continue
        for place, key in places.items():
            where = f"{item} / {place}"
            key = key if isinstance(key, str) else ""
            result = results.get(key)
            if not isinstance(result, dict):
                gaps.append(f"{where} has no result")
                continue
            used.add(key)
            status = result.get("status")
            if not isinstance(status, str) or status not in FIELDS:
                gaps.append(f"{where} needs a verdict")
                continue
            missing = [k for k in FIELDS[status] if not isinstance(result.get(k), str) or not result[k].strip()]
            if missing:
                gaps.append(f"{where} lacks {', '.join(missing)}")
                continue
            if status in ("live", "scheduled"):
                try:
                    judge = date.fromisoformat(result["judge"])
                except ValueError:
                    gaps.append(f"{where} needs a verdict date (YYYY-MM-DD)")
                    continue
                try:
                    start = date.fromisoformat(result["start"])
                except ValueError:
                    start = None  # An event can trigger a trial.
                if start and start > judge:
                    gaps.append(f"{where} starts after its verdict")
                    continue
            counts[status] += 1
            if status == "open":
                gaps.append(f"{where} remains open: {result['next']}")
        if len(gaps) == prior_gaps:
            resolved += 1
    for name in sorted(results.keys() - used):
        gaps.append(f"unmatched result {name}")
    return resolved, counts, gaps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--expect", type=int, help="item count given by the source")
    args = parser.parse_args()
    try:
        review = json.loads(args.file.read_text(), object_pairs_hook=unique)
        resolved, counts, gaps = check(review, args.expect)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    total = max(len(review["items"]), args.expect or 0)
    print(f"{resolved}/{total} items fully accounted for. Verdicts by place:", dict(counts))
    for gap in gaps:
        print("-", gap)
    return int(bool(gaps))


if __name__ == "__main__":
    raise SystemExit(main())
