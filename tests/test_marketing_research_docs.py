#!/usr/bin/env python3
"""marketing-research keeps its briefs the way its SKILL.md and references/brief.md say.

1. Each dated brief is `ledger/briefs/<Monday>.md`, titled with that week, and `latest.md` is the newest one.
2. Each brief reports sources, cases and kinds, with links to check the evidence.
3. Each brief hands every business in references/brief.md's table evidence-backed ideas tagged
   `research:<WEEK>#<practice id>` (step 7), and every tagged practice is in ledger/practices.md.
4. The brief shape's handoff headings are the businesses table; the briefs keep the heading step 3's `sed` reads.
5. The raw URL every business reads names latest.md, and links into this skill from elsewhere land.

Usage: python3 tests/test_marketing_research_docs.py [repository root]
"""
import datetime
import re
import sys
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAG = re.compile(r"research:(\d{4}-\d{2}-\d{2})#(P-\d{3})")
QUESTIONS = re.compile(r"^## Questions for next week[ \t]*$", re.M)
SKIP = {".git", "node_modules", "ledger", ".claude", ".agents", "__pycache__"}


def section(text, heading):
    """The body under a `## heading`, up to the next `## `."""
    m = re.search(rf"^## {re.escape(heading)}[ \t]*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def business(name):
    return name.split(" (")[0].strip().lower()


def businesses(brief_md):
    """Business names from the table under "## The businesses" in references/brief.md."""
    rows = re.findall(r"^\| ([^|]+?) \| `astrojams1/", section(brief_md, "The businesses") or "", re.M)
    return [business(r) for r in rows]


def handoffs(text):
    """{business: [idea bullets]} under "## Handoffs"."""
    out, current = {}, None
    for line in (section(text, "Handoffs") or "").splitlines():
        if line.startswith("### "):
            current = business(line[4:])
            out[current] = []
        elif current and line.startswith("- "):
            out[current].append(line)
    return out


def problems(root: Path):
    skill = root / "skills" / "marketing-research"
    briefs_dir = skill / "ledger" / "briefs"
    brief_md = (skill / "references" / "brief.md").read_text(encoding="utf-8")
    practices = set(re.findall(r"^\| (P-\d{3}) \|", (skill / "ledger" / "practices.md").read_text(encoding="utf-8"), re.M))
    names = businesses(brief_md)
    # A new project joins in its first brief. Earlier weeks retain their original roster.
    starts = {business(name): datetime.date.fromisoformat(week)
              for name, week in re.findall(r"^\| ([^|]+?) \(since (\d{4}-\d{2}-\d{2})\) \| `astrojams1/",
                                           section(brief_md, "The businesses") or "", re.M)}
    path_problems = runpy.run_path(str(skill / "scripts/check_paths.py"))["problems"]
    out = []
    if not names:
        out.append("references/brief.md: the businesses table lists no `astrojams1/<repo>` rows")

    shape = re.search(r"```markdown\n(.*?)```", brief_md, re.S)
    shape_heads = [business(h) for h in re.findall(r"^### (.+)$", section(shape.group(1), "Handoffs") or "", re.M)] if shape else []
    if shape_heads != names:
        out.append(f"references/brief.md: the shape's handoff headings {shape_heads} must match the businesses table {names}"
                   " (a new business gets both, the week it starts)")
    if not shape or not QUESTIONS.search(shape.group(1)):
        out.append('references/brief.md: the shape must keep "## Questions for next week" (step 3 reads it with sed)')

    dated = sorted(p for p in briefs_dir.glob("*.md") if p.name != "latest.md")
    if not dated:
        out.append("ledger/briefs: no dated brief")
    for path in dated:
        rel = path.relative_to(root)
        try:
            day = datetime.date.fromisoformat(path.stem)
        except ValueError:
            out.append(f"{rel}: a brief is named for the Monday of its week, YYYY-MM-DD.md")
            continue
        if day.weekday() != 0:
            out.append(f"{rel}: {path.stem} is a {day:%A}; a brief is dated the Monday of its week (Pacific)")
        text = path.read_text(encoding="utf-8")
        if text.splitlines()[0].strip() != f"# Marketing research brief, week of {path.stem}":
            out.append(f'{rel}: its first line must be "# Marketing research brief, week of {path.stem}"')
        head = " ".join(text.split("\n## ")[0].split())
        read_n = re.search(r"Sources (?:read|opened): (\d+)", head)
        cases = re.search(r"[Cc]ase studies with numbers: (\d+)", head)
        kinds = re.search(r"Kinds: ([^.]+)\.", head)
        n_kinds = len(re.split(r",\s*|\s+and\s+", kinds.group(1))) if kinds else 0
        if not (read_n and int(read_n.group(1)) > 0 and cases and n_kinds
                and kinds.group(1).strip() and re.search(r"\]\(https?://", text)):
            out.append(f"{rel}: report real reads, cases and source types, and link the evidence")
        if not QUESTIONS.search(text):
            out.append(f'{rel}: keep the heading "## Questions for next week" (step 3 reads it with sed)')
        if path.stem >= "2026-12-28":
            out.extend(f"{rel}: {msg}" for msg in path_problems(text))
        given = handoffs(text)
        for name in names:
            if name in starts and day < starts[name]:
                continue
            ideas = [line for line in given.get(name, []) if any(week == path.stem for week, _ in TAG.findall(line))]
            if not ideas:
                out.append(f"{rel}: {name} gets {len(ideas)} idea(s) tagged research:{path.stem}#P-NNN under Handoffs;"
                           " every business needs a supported handoff (A run, step 7)")
        for line in (section(text, "Handoffs") or "").splitlines():
            for week, _ in TAG.findall(line):
                if week != path.stem:
                    out.append(f"{rel}: a handoff is tagged research:{week}; this week's ideas carry research:{path.stem}")
        for _, pid in TAG.findall(text):
            if pid not in practices:
                out.append(f"{rel}: research tag names {pid}, which ledger/practices.md lacks")

    latest = briefs_dir / "latest.md"
    if dated and (not latest.exists() or latest.read_bytes() != dated[-1].read_bytes()):
        out.append(f"ledger/briefs/latest.md must be a copy of the newest brief, {dated[-1].name} (A run, step 6)")

    skill_md = (skill / "SKILL.md").read_text(encoding="utf-8")
    url = re.search(r"https://raw\.githubusercontent\.com/astrojams1/skills/main/(\S+?latest\.md)", skill_md)
    if not url or not (root / url.group(1)).exists():
        out.append("SKILL.md: the raw URL every business reads must name skills/marketing-research/ledger/briefs/latest.md")

    out += link_problems(root)
    return list(dict.fromkeys(out))


def slug(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text).strip().lower()
    return re.sub(r"[^\w\- ]", "", re.sub(r"[*_`]", "", text)).replace(" ", "-")


def link_problems(root: Path):
    """Links from anywhere in the repository into marketing-research land on a file and heading."""
    out = []
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root)
        if SKIP & set(rel.parts) or rel.parts[:2] == ("skills", "marketing-research"):
            continue
        for target, anchor in re.findall(r"\]\(([^)\s]*marketing-research/[^)\s#]+\.md)(?:#([\w-]+))?\)", path.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+:", target):
                continue
            dest = (path.parent / target).resolve()
            if not dest.exists():
                out.append(f"{rel}: link to {target}: no such file")
            elif anchor and "ledger" not in dest.parts:
                heads = {slug(h) for h in re.findall(r"^#{1,6}\s+(.*?)\s*$", dest.read_text(encoding="utf-8"), re.M)}
                if anchor not in heads:
                    out.append(f"{rel}: link to {target}#{anchor}: no such heading")
    return out


def main(root: Path = ROOT):
    found = problems(root)
    for p in found:
        print("FAIL:", p)
    if found:
        print("Fix the brief or the skill text it breaks; see skills/marketing-research/SKILL.md, A run.")
        return 1
    print("OK: marketing-research briefs, handoffs and links follow its SKILL.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT))
