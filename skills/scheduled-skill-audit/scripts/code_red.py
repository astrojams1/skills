"""Check hosted follow-up instructions and Mac entry points without reading user messages."""
import json
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / 'code-red'
HOOK = '/Volumes/ssd/code/skills/skills/code-red/scripts/prompt.py'


def hosted(prompt):
    return (SKILL / 'assets/hosted.txt').read_text().strip() in prompt


def routes(records, home, shared):
    """Keep enabled one-off runners in scope even when they have no clock."""
    for row in records:
        if row['source'] == 'Cloud' and row['state'] != 'disabled' and not row.get('code_red'):
            yield row['key'], 'hosted'
    try:
        rules = (shared/'AGENTS.md').read_text()
        if not all(x in rules for x in ('**Code red.**', 'code-red/SKILL.md', 'Solutions', 'follow-ups')):
            yield 'codex-hourly-recovery', 'shared-rules'
        for engine in ('.claude', '.codex'):
            path = home/engine/'skills/code-red'
            if not all((path/file).is_file() and (path/file).samefile(shared/'code/skills/skills/code-red'/file)
                       for file in ('SKILL.md', 'ledger/LEDGER.md')):
                yield 'codex-hourly-recovery', engine[1:]+'-install'
        if '/Users/astro/AGENTS.md' not in (home/'.codex/AGENTS.md').read_text():
            yield 'codex-hourly-recovery', 'codex-rules'
        settings = json.loads((home/'.claude/settings.json').read_bytes())
        hooks = settings.get('hooks', {}).get('UserPromptSubmit', [])
        if not ((shared/'code/skills/skills/code-red/scripts/prompt.py').is_file() and
                any(h.get('command') == 'python3 '+HOOK and h.get('type') == 'command'
                    for group in hooks for h in group.get('hooks', []))):
            yield 'codex-hourly-recovery', 'claude-hook'
    except (OSError, ValueError, TypeError, AttributeError):
        yield 'codex-hourly-recovery', 'unreadable'
