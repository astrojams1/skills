"""Inventory registrations without exporting prompts. Check each run against the activity log."""
import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

PRIVATE = Path('/Volumes/ssd/projects/skills')
SUPPORT = Path.home() / 'Library/Application Support'
CODEX = Path('/Volumes/ssd/.codex/automations')
LEDGER = SUPPORT / 'AgentActivityLedger/events.jsonl'


def mac(base, issues):
    tables = []
    for folder in ('claude-code-sessions', 'scheduled-task-grants'):
        found = {}
        for p in sorted((base / folder).glob('*/*/scheduled-tasks.json'), key=lambda p: p.stat().st_mtime):
            for task in json.loads(p.read_text())['scheduledTasks']:
                found[task['id']] = task
        tables.append(found)
    tasks, grants = tables
    if not tasks:
        issues.append('Mac inventory unavailable')
    if grants:
        for key in tasks.keys() | grants.keys():
            if any(tasks.get(key, {}).get(k) != grants.get(key, {}).get(k)
                   for k in ('enabled', 'cronExpression', 'fireAt', 'filePath', 'cwd')):
                issues.append('Check grant mirror for ' + key)
    for key, t in tasks.items():
        path = Path(t.get('filePath') or '').expanduser()
        cron = t.get('cronExpression')
        when = t.get('fireAt')
        if isinstance(when, (int, float)):
            when = datetime.fromtimestamp(when/1000, timezone.utc).isoformat()
        state = ('active' if cron or when else 'no schedule') if t.get('enabled') else 'disabled'
        if state == 'active' and (not path.is_file() or
                                  (t.get('cwd') is not None and not (t['cwd'] and Path(t['cwd']).expanduser().is_dir()))):
            issues.append('Missing launch path for ' + key)
        yield dict(key='mac-'+key, name=key, source='Mac', state=state, schedule=cron or when or '',
                   once=bool(when and not cron), job=key if key == 'app-marketing-mac' else None,
                   prompt_sha=hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None)


def inventory():
    import tomllib
    issues, records, codex = [], [], []
    try:
        result = subprocess.run([sys.executable, str(PRIVATE / 'scheduled-skill-audit/bin/cloud.py')],
                                check=True, capture_output=True, timeout=150, text=True)
        cloud = json.loads(result.stdout)
        if not cloud:
            raise ValueError()
        records.extend(cloud)
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        issues.append('Cloud inventory unavailable. Check read access. ' + type(e).__name__)
    try:
        records.extend(mac(SUPPORT / 'Claude', issues))
        jobs = {x['id'] for x in json.loads((PRIVATE / 'marketing-orchestration/catalog.json').read_text())['jobs']}
        counts = Counter(r['job'] for r in records if r.get('job') and r['state'] == 'active')
        for job in sorted(jobs | counts.keys()):
            if job not in jobs or counts[job] != 1:
                issues.append('Reconcile marketing registration ' + job)
    except (OSError, ValueError, KeyError) as e:
        issues.append('Mac or marketing inventory incomplete. ' + type(e).__name__)
    for path in sorted(CODEX.glob('*/automation.toml')):
        try:
            data = tomllib.loads(path.read_text())
            codex.append({k: data.get(k) for k in ('name', 'status', 'rrule', 'model', 'execution_environment')})
        except (OSError, ValueError):
            issues.append('Unreadable automation ' + path.parent.name)
    if not codex:
        issues.append('Codex inventory unavailable')
    known = {r['name'] for r in records if r['source'] == 'Mac'}
    orphans = sorted(p.parent.name for p in (Path.home()/'.claude/scheduled-tasks').glob('*/SKILL.md')
                     if p.parent.name not in known)
    return dict(at=datetime.now(timezone.utc).isoformat(), records=records, codex=codex,
                prompt_files_only=orphans, issues=issues)


def verify(snapshot, notes, ledger):
    issues = list(snapshot['issues'])
    entries = [r for r in snapshot['records'] if r['state'] == 'active']
    active = {r['key']: r for r in entries}
    if not active or len(entries) != len(active):
        issues.append('Empty or duplicate active inventory')
    ids = {rid for n in notes for rid in n.get('runs', [])}
    events = defaultdict(list)
    for line in ledger:
        if not line.strip():
            continue
        event = json.loads(line)
        if event.get('run_id') in ids and event.get('agent') == 'codex':
            events[event['run_id']].append(event['event'])
    seen = set()
    for n in notes:
        key = n['key']
        if key not in active or key in seen:
            issues.append(key + ' unexpected or duplicate')
            continue
        seen.add(key)
        fields = ['role', 'result', 'next', 'evidence', 'runs']
        if active[key].get('job') or n.get('marketing'):
            fields += ['metric', 'replay', 'finding', 'test_override']
            if n.get('mode') == 'no-op':
                issues.append(key + ' gate alone is insufficient')
        if n.get('mode') not in ('live', 'replay', 'no-op', 'blocked'):
            issues.append(key + ' missing execution mode')
        if n.get('changed'):
            fields += ['after']
            if len(set(n.get('runs', []))) < 2:
                issues.append(key + ' needs a fresh run')
        for field in fields:
            if not n.get(field) or not str(n[field]).strip():
                issues.append(key + ' missing ' + field)
        for rid in n.get('runs', []):
            trail = events[rid]
            if (not trail or trail[0] != 'start' or trail[-1] != 'end' or trail.count('start') != 1
                    or trail.count('end') != 1 or 'verify' not in trail):
                issues.append(key + ' incomplete Codex ledger ' + rid)
    issues.extend(k + ' missing' for k in sorted(active.keys()-seen))
    return dict(active=len(active), covered=len(seen), issues=issues,
                blocked=[n['key'] for n in notes if n.get('mode') == 'blocked'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    cmd = parser.add_subparsers(dest='cmd', required=True)
    cmd.add_parser('inventory')
    verify_cmd = cmd.add_parser('verify')
    verify_cmd.add_argument('snapshot', type=Path)
    verify_cmd.add_argument('notes', type=Path)
    args = parser.parse_args()
    if args.cmd == 'inventory':
        report = inventory()
    else:
        with LEDGER.open() as stream:
            report = verify(json.loads(args.snapshot.read_text()), json.loads(args.notes.read_text()), stream)
    print(json.dumps(report, indent=2))
    sys.exit(int(bool(report['issues'])))
