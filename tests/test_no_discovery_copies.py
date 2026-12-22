#!/usr/bin/env python3
"""This repository keeps no discovery copies of its skills.

The agent text ablation (2026-12-07; median A 7.79, B 8.07, C 7.94) found that the tracked copies in .claude/skills/
and .agents/skills/ earned nothing: no eval run opened or invoked one, and every routine and Mac task reads
skills/<name>/ by path. `bin/manage.sh link` no longer writes them here; this test keeps them from coming back.
Consumer repositories still get copies from `manage.sh install`.
"""
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files", ".claude/skills", ".agents/skills"],
                             capture_output=True, text=True).stdout.split()
    if tracked:
        print("Discovery copies are tracked in the skills repo; remove them (git rm -r .claude/skills .agents/skills):")
        print("\n".join(f"  {t}" for t in tracked[:20]))
        return 1
    print("ok: no discovery copies in this repository")
    return 0


if __name__ == "__main__":
    sys.exit(main())
