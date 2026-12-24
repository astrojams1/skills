"""Keep line numbers, never the text of private prompts. A review hint needs human judgment."""
import json
import re
from datetime import datetime, timezone

FABLE = re.compile(r'(?<![a-z])fable(?:[-_. ]?5[-_. ]?2)?\b', re.I)
SELECTOR = re.compile(
    r'''(?:--(?:fallback-)?model|(?:anthropic_|claude_code_subagent_|fallback[-_]?)?model)\b'''
    r'''[\s"'\x60,:=]+(?:[\w.-]+/)?(?:claude[-_. ]?)?fable\b''', re.I)
GATES = {
    'setup': r'\bstop and report (?:setup|if a setup)|\bif (?:any|a) command fails, stop',
    'approval': r'\b(?:ask|wait for|check with) (?:the )?(?:owner|user|James)\b|'
                r'\b(?:manual|human|user|owner|explicit) (?:approval|permission|confirmation)\b',
    'limit': r'\b(?:no more than|at most|up to|only|stop after|at least|limit to) '
             r'(?:about )?(?:one|two|three|\d+)\b|\bdefer the rest\b',
    'caution': r'\b(?:out of caution|to be safe|err on the side|when in doubt|play it safe)\b',
}
GATES = {k: re.compile(v, re.I) for k, v in GATES.items()}


def hints(text):
    hits = {}
    for n, line in enumerate(text.splitlines(), 1):
        for k, pattern in GATES.items():
            if pattern.search(line):
                hits.setdefault(k, []).append(n)
        if SELECTOR.search(line) or re.match(
                r'^\s*(?:[-*]\s*)?(?:use|run (?:on|with)|fall back to)\s+(?:claude[- ]?)?fable\b', line, re.I):
            hits.setdefault('model', []).append(n)
    return hits


def mac_model(text):
    block = re.match(r'^---\n(.*?)\n---\n', text.replace('\r\n', '\n'), re.S)
    if not block:
        return ''
    match = re.search(r'^model: (.+)$', block[1], re.M)
    return match[1].strip('"').strip() if match else ''


def model_issues(records, codex):
    for row in records + codex:
        model = row.get('model') or ''
        configs = row.get('other_models') or []
        if (any(FABLE.search(str(v)) for v in [model] + configs) or
                row.get('review', {}).get('model')):
            yield 'Remove Fable selection from ' + row['name']
        if row.get('state') in ('active', 'no schedule') or row.get('status') == 'ACTIVE':
            if model.strip().lower() in ('', 'auto', 'inherit', 'default'):
                yield 'Pin scheduled model for ' + row['name']
            missing = row.get('source') == 'Cloud' and (len(configs) != 2 or not all(configs))
            if missing or any(m and m != model for m in configs):
                yield 'Reconcile model settings for ' + row['name']


def fable_sessions(base, since):
    """Only report scheduled sessions created after the comparison scan."""
    for path in base.glob('*/*/local_*.json'):
        if path.stat().st_mtime < since.timestamp():
            continue
        data = json.loads(path.read_bytes())
        job = data.get('scheduledTaskId')
        if job and FABLE.search(str(data.get('model'))):
            created = datetime.fromtimestamp(data['createdAt'] / 1000, timezone.utc)
            if created > since:
                yield dict(name=job, at=created.isoformat())
