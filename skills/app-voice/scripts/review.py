#!/usr/bin/env python3
"""Check short spoken lines in groups without sending expected text. Cache by audio hash."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import re
import unicodedata

from recognize import check


def words(text):
    return re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold())


def compare(expected, heard):
    tokens, owners = [], []
    for name, text in expected.items():
        part = words(text)
        tokens.extend(part)
        owners.extend([name] * len(part))
    actual = words(heard)
    flags = []
    for kind, a, b, c, d in difflib.SequenceMatcher(None, tokens, actual, autojunk=False).get_opcodes():
        if kind == "equal":
            continue
        # For extra speech between two clips either one may be responsible.
        ids = owners[a:b] if a != b else owners[max(0, a-1):a+1]
        flags.append(dict(listen=list(dict.fromkeys(ids)) or list(expected),
                          expected=tokens[a:b], heard=actual[c:d]))
    return flags


def review(paths, lines, cache, key, model, language):
    hashes = {p.stem: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    stamp = json.dumps([model, language, list(hashes.items())]).encode()
    entry = cache / (hashlib.sha256(stamp).hexdigest() + ".json")
    if entry.exists():
        data = json.loads(entry.read_text())
    else:
        data = check(paths, key, model, language)
        if data["clips"] != hashes:
            raise ValueError("clips changed during review")
        entry.write_text(json.dumps(data, ensure_ascii=False))
    expected = {p.stem: lines[p.stem] for p in paths}
    return dict(**data, differences=compare(expected, data["heard"]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lines", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--key-file", required=True, type=Path)
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--ext", default="m4a")
    p.add_argument("--model", default="gpt-transcribe")
    p.add_argument("--language", default="en")
    p.add_argument("--group", type=int, default=8, help="use 1 for long lines or for a second opinion")
    args = p.parse_args()
    lines = json.loads(args.lines.read_text())
    if not isinstance(lines, dict) or not lines or args.group < 1 or not args.ext.isalnum():
        p.error("use a script object, a positive group size and an extension without a dot")
    paths = []
    for name, text in lines.items():
        if not name or Path(name).name != name or not isinstance(text, str) or not words(text):
            p.error(f"invalid ID or no words in {name!r}")
        path = args.folder / (name + "." + args.ext)
        if not path.is_file():
            p.error(f"missing clip {name}")
        paths.append(path)
    args.cache.mkdir(parents=True, exist_ok=True)
    key = args.key_file.read_text().strip()
    reports = [review(paths[i:i+args.group], lines, args.cache, key, args.model, args.language)
               for i in range(0, len(paths), args.group)]
    args.report.write_text(json.dumps(reports, ensure_ascii=False, indent=2) + "\n")
    flagged = {name for r in reports for diff in r["differences"] for name in diff["listen"]}
    print(len(paths), "clips,", len(flagged), "for listening")
    if flagged:
        print(" ".join(sorted(flagged)))


if __name__ == "__main__":
    main()
