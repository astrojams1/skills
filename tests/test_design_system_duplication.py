#!/usr/bin/env python3
"""design-system states each pattern once, and the migration prompt points to it instead of copying it.

1. No code line in skills/design-system/SKILL.md also sits in a code block of its references/ (SKILL.md summarizes,
   references/ implements).
2. No code block appears twice across skills/design-system.
3. skills/design-system-migration-prompt repeats none of design-system's colours, code lines or class strings.
4. Every design-system section the migration prompt names still exists under that name.
Run: python3 tests/test_design_system_duplication.py [ROOT]
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*$")
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b")
GENERIC_HEX = {"#FFFFFF", "#FFF", "#000000", "#000"}  # plain white and black: the prompt maps them as old values
CLASS_ATTR = re.compile(r"class(?:Name)?=\"([^\"]+)\"")
CODE_SPAN = re.compile(r"`([^`\n]+)`")
MIN_LINE = 20  # shorter code lines (`}`, `</div>`) repeat naturally

# Sections the migration prompt names, per design-system file. Keep this in step with the prompt.
CITED = {
    "SKILL.md": ["Core principles", "Anti-patterns", "Apply to an existing project", "Contribute new patterns",
                 "Checklist", "Typography"],
    "references/components.md": ["Sliders (Range Inputs)", "Floating Action Buttons", "Toggle Groups",
                                 "SVG / Canvas Measurement Annotations"],
    "references/layout.md": ["Sidebar Application Layout", "Header-Based Layout"],
}
# "steps 1 to 3 (fonts, color palette, Tailwind config)", "steps 4 to 6 (Icons, Typography, Components)", "step 7".
STEPS = {1: "fonts", 2: "color palette", 3: "Tailwind", 4: "Icons", 5: "Typography", 6: "Components", 7: "Layout"}


def code_blocks(text: str):
    """Yield (first line number, [stripped non-blank lines]) for each fenced block."""
    block, start, fence = None, 0, ""
    for number, line in enumerate(text.splitlines(), 1):
        m = FENCE.match(line)
        if block is None and m:
            block, start, fence = [], number, m.group(1)
        elif block is not None and set(line.strip()) == {fence[0]} and len(line.strip()) >= len(fence):
            yield start, block
            block = None
        elif block is not None and line.strip():
            block.append(" ".join(line.split()))


def headings(text: str):
    found, fenced = [], False
    for line in text.splitlines():
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced and HEADING.match(line):
            found.append(HEADING.match(line).group(1))
    return found


def class_strings(text: str):
    """Class lists (3+ classes) in class attributes and inline code, whitespace-normalized."""
    found = {" ".join(v.split()) for v in CLASS_ATTR.findall(text)}
    found |= {" ".join(v.split()) for v in CODE_SPAN.findall(text)}
    return {s for s in found if len(s.split()) >= 3}


def problems(root: Path):
    ds = root / "skills" / "design-system"
    prompt_path = root / "skills" / "design-system-migration-prompt" / "SKILL.md"
    files = {p.relative_to(ds).as_posix(): p.read_text(encoding="utf-8") for p in [ds / "SKILL.md", *sorted((ds / "references").glob("*.md"))]}
    found = []

    ref_lines = {}
    for name, text in files.items():
        if name != "SKILL.md":
            for start, block in code_blocks(text):
                for line in block:
                    ref_lines.setdefault(line, f"{name}:{start}")
    for start, block in code_blocks(files["SKILL.md"]):
        for line in block:
            if len(line.replace(" ", "")) >= MIN_LINE and line in ref_lines:
                found.append(f"design-system/SKILL.md:{start}: code line also in {ref_lines[line]}; keep it in references/ "
                             f"and point to it: {line[:80]}")

    seen = {}
    for name, text in files.items():
        for start, block in code_blocks(text):
            if len(block) < 2:
                continue
            key = "\n".join(block)
            if key in seen:
                found.append(f"design-system/{name}:{start}: same code block as {seen[key]}; keep one and point to it")
            else:
                seen[key] = f"design-system/{name}:{start}"

    prompt = prompt_path.read_text(encoding="utf-8")
    ds_text = "\n".join(files.values())
    ds_hex = {h.upper() for h in HEX.findall(ds_text)} - GENERIC_HEX
    for h in sorted({h.upper() for h in HEX.findall(prompt)} & ds_hex):
        found.append(f"design-system-migration-prompt/SKILL.md: repeats design-system colour {h}; name the token instead")
    ds_classes = class_strings(ds_text)
    for s in sorted(class_strings(prompt)):
        if any(s in c for c in ds_classes):
            found.append(f"design-system-migration-prompt/SKILL.md: repeats design-system class string `{s}`; "
                         "name the design-system section instead")
    all_ds_lines = {line for text in files.values() for _, block in code_blocks(text) for line in block}
    for start, block in code_blocks(prompt):
        for line in block:
            if len(line.replace(" ", "")) >= MIN_LINE and line in all_ds_lines:
                found.append(f"design-system-migration-prompt/SKILL.md:{start}: code line copied from design-system: {line[:80]}")

    for name, sections in CITED.items():
        heads = headings(files.get(name, ""))
        for section in sections:
            if section not in prompt:
                found.append(f"tests/test_design_system_duplication.py: CITED lists '{section}' but the migration prompt "
                             "no longer names it; update CITED")
            if not any(section in h for h in heads):
                found.append(f"design-system/{name}: no heading '{section}', which the migration prompt cites by name; "
                             "restore the heading or update the prompt")
        if f"design-system/{name}" not in prompt and f"`{name}`" not in prompt and name != "SKILL.md":
            found.append(f"design-system-migration-prompt/SKILL.md: no longer lists design-system/{name}")
    step_heads = {int(m.group(1)): m.group(2) for h in headings(files["SKILL.md"]) if (m := re.match(r"(\d+)\.\s+(.*)", h))}
    for number, word in STEPS.items():
        if word.lower() not in step_heads.get(number, "").lower():
            found.append(f"design-system/SKILL.md: step {number} heading should name '{word}' (the migration prompt "
                         f"cites steps by number); found '{step_heads.get(number)}'")
    return found


def main() -> int:
    found = problems(ROOT)
    for problem in found:
        print(f"FAIL: {problem}")
    if found:
        return 1
    print("design-system states each pattern once; the migration prompt points to it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
