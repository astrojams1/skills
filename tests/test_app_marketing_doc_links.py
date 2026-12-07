#!/usr/bin/env python3
"""Links and pointers into the app skills' instructions still land.

Covers skills/app-marketing, app-release, app-shorts and marketing-research (ledgers excepted):
1. every relative markdown link in their .md files names a file that exists, and a #anchor names a heading in it;
2. every pointer of the form `<skill>/<file>.md`, "Heading" anywhere in the repository names a heading there;
3. every section app-shorts' `shorts.mjs rules` reads (assets/rule-sources.json) is a heading in its file;
4. the files and headings that scheduled tasks' stored prompts open (kept outside this repository) still exist.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ("app-marketing", "app-release", "app-shorts", "marketing-research")
# Stored routine and Mac task prompts live outside the repository, so they are listed here.
STORED_PROMPTS = [
    ("skills/app-marketing/SKILL.md", "A run"),
    ("skills/app-marketing/references/mac-pass.md", "Start the Mac task"),
    ("skills/app-marketing/references/mac-pass.md", "Other Mac jobs this task carries"),
    ("skills/app-marketing/references/hacker-news.md", "Start the Show HN task"),
    ("skills/app-release/references/daily-review-run.md", "Start the daily task"),
    ("skills/marketing-research/SKILL.md", "A run"),
]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
POINTER = re.compile(
    r"(?:skills/)?(" + "|".join(SKILLS) + r")/((?:references/)?[\w.-]+\.md)`?,?\s+[\"“]([^\"”]+)[\"”]")
# Inside the four skills a pointer may name a file relative to its skill: (references/x.md, "Heading").
LOCAL_POINTER = re.compile(r"((?:references/)[\w.-]+\.md|SKILL\.md)(?:#[\w-]+)?`?\)?,?\s*[\"“]([^\"”\n]{2,80})[\"”]")
LOCAL_POINTER_IN = re.compile(r"[\"“]([^\"”\n]{2,80})[\"”] in `?((?:references/)[\w.-]+\.md|SKILL\.md)")
SKIP = {".git", "node_modules", "ledger", ".claude", ".agents", "__pycache__"}


def headings(path: Path):
    """Heading texts of a markdown file, outside code fences."""
    out, fence = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        elif not fence and (m := re.match(r"#{1,6}\s+(.*?)\s*#*\s*$", line)):
            out.append(re.sub(r"[*_`]", "", m.group(1)).strip())
    return out


def slug(text: str) -> str:
    """GitHub's anchor for a heading."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text).strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def anchors(path: Path):
    seen, out = {}, set()
    for h in headings(path):
        s = slug(h)
        n = seen.get(s, 0)
        out.add(s if n == 0 else f"{s}-{n}")
        seen[s] = n + 1
    return out


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[*_`]", "", text)).strip().lower()


def bold_leads(path: Path):
    """Bold leads of list items and paragraphs ("- **Market every live product.**"), which pointers also name."""
    return re.findall(r"^\s*(?:[-*]|\d+\.)?\s*\*\*(.+?)\*\*", path.read_text(encoding="utf-8"), re.M)


def has_heading(path: Path, name: str, exact: bool = False) -> bool:
    """A heading with exactly this text, or (unless exact) a bold lead that starts with it."""
    want = norm(name).rstrip(".")
    # "The script gate" names "## The script gate (before any footage)"; "Find the app" names "## Find the app: ..."
    if any(want in (norm(h).rstrip("."), re.split(r":| \(", norm(h))[0].strip()) for h in headings(path)):
        return True
    return not exact and any(re.match(re.escape(want) + r"\b", norm(b)) for b in bold_leads(path))


def agent_docs(root: Path):
    for skill in SKILLS:
        for path in sorted((root / "skills" / skill).rglob("*.md")):
            if not SKIP & set(path.relative_to(root).parts):
                yield path


def link_problems(root: Path):
    problems = []
    for path in agent_docs(root):
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        for target in LINK.findall(text):
            if re.match(r"[a-z]+:", target) or target.startswith("/"):
                continue
            file_part, _, anchor = target.partition("#")
            dest = (path.parent / file_part).resolve() if file_part else path
            rel = path.relative_to(root)
            if not dest.exists():
                problems.append(f"{rel}: link to {target}: no such file")
            elif anchor and dest.suffix == ".md" and anchor.lower() not in anchors(dest):
                problems.append(f"{rel}: link to {target}: no heading with that anchor in {dest.name}")
    return problems


def pointer_problems(root: Path):
    problems = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if not path.is_file() or SKIP & set(rel.parts) or path.suffix not in {".md", ".mjs", ".js", ".py", ".json"}:
            continue
        for skill, file, heading in POINTER.findall(path.read_text(encoding="utf-8", errors="ignore")):
            target = root / "skills" / skill / file
            if not target.exists():
                problems.append(f"{rel}: points at {skill}/{file}, which does not exist")
            elif not has_heading(target, heading):
                problems.append(f'{rel}: points at {skill}/{file}, "{heading}", which has no such heading')
    for skill in SKILLS:
        for path in sorted((root / "skills" / skill).rglob("*")):
            rel = path.relative_to(root)
            if not path.is_file() or SKIP & set(rel.parts) or path.suffix not in {".md", ".mjs", ".js"}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            found = LOCAL_POINTER.findall(text) + [(f, h) for h, f in LOCAL_POINTER_IN.findall(text)]
            for file, heading in found:
                # the file is relative to its own skill; a pointer may also name another of these skills' files
                targets = [root / "skills" / skill / file] + [root / "skills" / s / file for s in SKILLS if s != skill]
                if not any(t.exists() and has_heading(t, heading) for t in targets):
                    problems.append(f'{rel}: points at {file}, "{heading}", and no such heading exists')
    for file, heading in STORED_PROMPTS:
        target = root / file
        if not target.exists() or not has_heading(target, heading, exact=True):
            problems.append(f'a stored task prompt opens {file}, "{heading}"; keep that file and heading')
    return problems


def rule_source_problems(root: Path):
    problems = []
    base = root / "skills" / "app-shorts"
    sources = json.loads((base / "assets" / "rule-sources.json").read_text(encoding="utf-8"))
    entries = list(sources.get("always", [])) + [e for v in sources.get("apps", {}).values() for e in v]
    for entry in entries:
        if "repo" in entry or entry["file"].startswith("/") or "section" not in entry:
            continue
        target = (base / entry["file"]).resolve()
        if not target.exists() or not has_heading(target, entry["section"], exact=True):
            problems.append(f'app-shorts/assets/rule-sources.json: shorts.mjs rules reads {entry["file"]}, '
                            f'"{entry["section"]}"; keep that heading')
    return problems


def main(root: Path = ROOT):
    problems = link_problems(root) + pointer_problems(root) + rule_source_problems(root)
    for p in problems:
        print("FAIL:", p)
    if problems:
        print("Fix the link or pointer, or restore the heading it names. Check every reader before renaming a heading.")
        return 1
    print(f"OK: links and pointers into {', '.join(SKILLS)} all land")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT))
