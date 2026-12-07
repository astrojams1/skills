#!/usr/bin/env python3
"""Every relative link in agent-facing markdown points at a file (and heading) that exists.

Agent-facing markdown: AGENTS.md, docs/*.md, tasks/lessons.md, and every .md under skills/<name>/ outside ledger/ and
assets/ (templates in assets/ resolve their links where they are copied).
Run: python3 tests/test_links.py [ROOT]
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
LINK = re.compile(r"(?<!!)\[[^\]\n]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")


def agent_markdown(root: Path):
    files = [root / "AGENTS.md", root / "tasks" / "lessons.md"]
    files += sorted((root / "docs").glob("*.md"))
    files += sorted(p for p in (root / "skills").glob("*/**/*.md") if not {"ledger", "assets"} & set(p.relative_to(root).parts))
    return [f for f in files if f.is_file()]


def prose_lines(text: str):
    fenced = False
    for number, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            yield number, re.sub(r"`[^`\n]*`", "", line)


def slug(heading: str) -> str:
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = re.sub(r"[`*_]", "", text).strip().lower()
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", text))


def anchors(path: Path) -> set:
    seen, out = {}, set()
    for _, line in prose_lines(path.read_text(encoding="utf-8")):
        m = HEADING.match(line)
        if m:
            base = slug(m.group(1))
            count = seen.get(base, 0)
            seen[base] = count + 1
            out.add(base if count == 0 else f"{base}-{count}")
    return out


def problems(root: Path):
    found = []
    for path in agent_markdown(root):
        for number, line in prose_lines(path.read_text(encoding="utf-8")):
            for target in LINK.findall(line):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("/"):
                    continue  # URLs, mailto: and machine paths are not repository links
                file_part, _, anchor = target.partition("#")
                dest = (path.parent / file_part).resolve() if file_part else path
                where = f"{path.relative_to(root)}:{number}"
                if not dest.exists():
                    found.append(f"{where}: {target} -> no such file")
                elif anchor and dest.suffix == ".md" and dest.is_file() and anchor.lower() not in anchors(dest):
                    found.append(f"{where}: {target} -> no heading #{anchor} in {dest.name}")
    return found


def main() -> int:
    bad = problems(ROOT)
    if bad:
        print("FAIL: dangling links in agent-facing markdown. Point each at a file and heading that exist, or drop it:")
        print("\n".join(f"  {b}" for b in bad))
        return 1
    print(f"ok: every relative link in {len(agent_markdown(ROOT))} agent-facing markdown files resolves")
    return 0


if __name__ == "__main__":
    sys.exit(main())
