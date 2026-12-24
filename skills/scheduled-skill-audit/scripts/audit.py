"""Inventory registrations without exporting prompts. Check each run against the activity log."""
import argparse
import gzip
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import work_review
import schedule_targets
import code_red
from schedule_rules import fable_sessions, hints, mac_model, model_issues
from runners import automations, workers
from discovery import SALES, changes, digest, skills

PRIVATE = Path('/Volumes/ssd/projects/skills')
SUPPORT = Path.home() / 'Library/Application Support'
CODEX = Path('/Volumes/ssd/.codex/automations')
LEDGER = SUPPORT / 'AgentActivityLedger/events.jsonl'


SIGNED_OUT = 'Cloud inventory unavailable. Claude CLI is signed out.'
BASELINE = PRIVATE / 'scheduled-skill-audit/reports/latest.json'
CODE = Path('/Volumes/ssd/code')


def active(rows):
    return [r for r in rows if r['state'] == 'active' or
            (r['state'] == 'no schedule' and r.get('webhooks'))]


def tasks(snapshot):
    """One work list for both engines, including pre-migration snapshots."""
    rows = active(snapshot['records'])
    for r in snapshot.get('codex', []):
        if r['status'] == 'ACTIVE':
            rows.append(dict(r, key='codex-'+r['key'], state='active', source=r.get('source', 'Codex')))
    return rows


def marketing(row):
    return bool(row.get('job') or row.get('sales') or SALES.search(row.get('name', '')))


def mac(base, issues):
    tables = []
    for folder in ('claude-code-sessions', 'scheduled-task-grants'):
        found = {}
        for p in sorted((base / folder).rglob('scheduled-tasks.json'), key=lambda p: p.stat().st_mtime):
            for task in json.loads(p.read_text())['scheduledTasks']:
                found[task['id']] = task
        tables.append(found)
    tasks, grants = tables
    if not tasks:
        issues.append('Mac inventory unavailable')
    if grants:
        for key in tasks.keys() | grants.keys():
            if any(tasks.get(key, {}).get(k) != grants.get(key, {}).get(k)
                   for k in ('enabled', 'cronExpression', 'fireAt', 'filePath', 'cwd', 'model')):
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
        text = path.read_text() if path.is_file() else ''
        pin = mac_model(text)
        yield dict(key='mac-'+key, name=key, source='Mac', state=state, schedule=cron or when or '',
                   once=bool(when and not cron), job=None, last_dispatch=t.get('lastRunAt'),
                   sales=bool(SALES.search(text)), review=hints(text),
                   model=t.get('model') or pin, other_models=[pin] if pin else [],
                   cwd_sha=digest((t.get('cwd') or '').encode()),
                   prompt_sha=digest(path.read_bytes()) if path.is_file() else None)


def check_schedules(records, catalog, online, issues, refresh):
    try:
        rules = schedule_targets.load(CODE/'growth-okrs', issues, refresh)
        alerts = schedule_targets.compare(rules, catalog, records, PRIVATE/'marketing-orchestration', online)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError):
        issues.append('Growth schedules unavailable. Check the plan and private deployment records.')
        return {}
    issues.extend('Reconcile schedule target ' + key + ' ' + part for key, part in sorted(alerts.items())
                  if part not in ('missing-start', 'unexpected-start'))
    return alerts


def inventory(refresh=False, registrations_only=False):
    issues, records, codex = [], [], []
    try:
        result = subprocess.run([sys.executable, str(PRIVATE / 'scheduled-skill-audit/bin/cloud.py')],
                                check=True, capture_output=True, timeout=150, text=True)
        cloud = json.loads(result.stdout)
        if not cloud:
            raise ValueError()
        records.extend(cloud)
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        # The private reader reserves EX_NOPERM for a signed-out Claude CLI.
        if isinstance(e, subprocess.CalledProcessError) and e.returncode == os.EX_NOPERM:
            issues.append(SIGNED_OUT)
        else:
            issues.append('Cloud inventory unavailable. Check read access. ' + type(e).__name__)
    cloud_read = bool(records)
    catalog = []
    catalog_read = False
    try:
        records.extend(mac(SUPPORT / 'Claude', issues))
        catalog = json.loads((PRIVATE / 'marketing-orchestration/catalog.json').read_text())['jobs']
        catalog_read = True
        jobs = {x['id'] for x in catalog}
        local = {x['id'] for x in catalog if not x.get('trigger_id')}
        for row in records:
            if row['source'] == 'Mac' and row['name'] in local:
                row['job'] = row['name']
        counts = Counter(r['job'] for r in active(records) if r.get('job'))
        expected = jobs if cloud_read else local
        for job in sorted(expected | counts.keys()):
            if job not in jobs or counts[job] != 1:
                issues.append('Reconcile marketing registration ' + job)
    except (OSError, ValueError, KeyError) as e:
        issues.append('Mac or marketing inventory incomplete. ' + type(e).__name__)
    try:
        codex.extend(automations(CODEX.parent, issues))
    except (OSError, ValueError, sqlite3.Error) as exc:
        issues.append('Codex registry unavailable ' + type(exc).__name__)
    if not codex:
        issues.append('Codex inventory unavailable')
    try:
        codex.extend(workers(PRIVATE/'marketing-orchestration', CODEX.parent,
                             Path.home()/'Library/LaunchAgents', catalog))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        issues.append('Worker inventory incomplete ' + type(exc).__name__)
    issues.extend(model_issues(records, codex))
    # Full refresh already fetches the default branches during skill discovery.
    def compare(refresh_plan):
        alerts = check_schedules(records, catalog, cloud_read, issues, refresh_plan) if catalog_read else {}
        for key, route in code_red.routes(records, Path.home(), CODE.parent):
            issues.append('Restore code-red ' + route + ' for ' + key)
            alerts.setdefault(key, 'code-red-' + route)
        return alerts

    if registrations_only:
        alerts = compare(True)
        return dict(at=datetime.now(timezone.utc).isoformat(), records=records, codex=codex, issues=issues,
                    schedule_alerts=alerts)
    known = {r['name'] for r in records if r['source'] == 'Mac'}
    orphans = sorted(p.parent.name for p in (Path.home()/'.claude/scheduled-tasks').glob('*/SKILL.md')
                     if p.parent.name not in known)
    try:
        files = skills(Path.home(), CODE, issues, refresh)
    except OSError:
        files = []
        issues.append('Skills inventory unavailable')
    alerts = compare(not refresh)
    for group in (records, codex, files):
        if len({r['key'] for r in group}) != len(group):
            issues.append('Duplicate inventory key')
    summary = dict(paths=len(files), names=len({r['name'] for r in files}),
                   distinct_texts=len({r.get(k) for r in files for k in ('sha','default_sha') if r.get(k)}),
                   links=sum(len(r['aliases']) for r in files))
    return dict(at=datetime.now(timezone.utc).isoformat(), records=records, codex=codex,
                schedule_alerts=alerts, skill_counts=summary,
                prompt_files_only=orphans, skills=files, issues=issues)


def template(snapshot):
    return [dict(key=r['key'], name=r['name'], source=r.get('source'), marketing=marketing(r), role='', mode='', result='',
                 evidence=[], runs=[], changed=False, next='', work_review={}) for r in tasks(snapshot)]


def timestamp(text):
    value = datetime.fromisoformat(text.replace('Z', '+00:00'))
    if not value.tzinfo:
        raise ValueError('Use a timezone')
    return value


def definition_changed(before, after):
    fields = ('schedule', 'rrule', 'kind', 'cwd_sha', 'execution_environment',
              'prompt_sha', 'webhooks', 'model', 'other_models')
    return any(before.get(f) != after.get(f) for f in fields)


def verify(snapshot, notes, ledger, before, *, folder=None):
    issues = list(snapshot['issues'])
    issues.extend(before['issues'])
    since = timestamp(before['at'])
    if since > timestamp(snapshot['at']):
        issues.append('Snapshots out of order')
    initial = {r['key']: r for r in tasks(before)}
    entries = tasks(snapshot)
    if folder is not None:
        issues.extend(work_review.problems(entries, notes, folder, before))
    current = {r['key']: r for r in entries}
    for key in sorted(initial.keys()-current):
        issues.append(key + ' left the active set during testing. Reconcile and restart the scan.')
    if not current or len(entries) != len(current):
        issues.append('Empty or duplicate active inventory')
    ids = Counter(rid for n in notes for rid in n.get('runs', []))
    if any(count > 1 for count in ids.values()):
        issues.append('Reused run ID')
    events = defaultdict(list)
    for line in ledger:
        if not line.strip():
            continue
        event = json.loads(line)
        if event.get('run_id') in ids and event.get('agent') == 'codex':
            events[event['run_id']].append(event)
    seen = set()
    for n in notes:
        key = n['key']
        if key not in current or key in seen:
            issues.append(key + ' unexpected or duplicate')
            continue
        seen.add(key)
        fields = ['role', 'result', 'next', 'evidence', 'runs']
        if marketing(current[key]) or n.get('marketing'):
            fields += ['metric', 'replay', 'finding', 'test_override']
            if n.get('mode') == 'no-op':
                issues.append(key + ' gate alone is insufficient')
        if key in ('mac-app-marketing-mac', 'codex-fallback-app-marketing-mac'):
            fields.append('browser_review')
        if n.get('mode') not in ('live', 'replay', 'no-op', 'blocked'):
            issues.append(key + ' missing execution mode')
        if key in initial and not n.get('changed') and definition_changed(initial[key], current[key]):
            issues.append(key + ' definition changed during testing. Rerun the new version.')
        if type(n.get('changed')) is not bool:
            issues.append(key + ' missing change decision')
        if n.get('changed'):
            fields += ['after']
            if len(set(n.get('runs', []))) < 2:
                issues.append(key + ' needs a fresh run')
        for field in fields:
            if not n.get(field) or not str(n[field]).strip():
                issues.append(key + ' missing ' + field)
        last = since
        for rid in n.get('runs', []):
            rows = events[rid]
            trail = [e['event'] for e in rows]
            if (not trail or trail[0] != 'start' or trail[-1] != 'end' or trail.count('start') != 1
                    or trail.count('end') != 1 or 'verify' not in trail or 'action' not in trail
                    or trail.index('action') > len(trail) - 1 - trail[::-1].index('verify')):
                issues.append(key + ' incomplete Codex ledger ' + rid)
                continue
            times = [timestamp(e['ts']) for e in rows]
            if times[0] < last or times != sorted(times) or times[-1] > datetime.now(timezone.utc):
                issues.append(key + ' stale or out-of-order run ' + rid)
            last = times[-1]
            if any(key not in e.get('targets', []) for e in rows):
                issues.append(key + ' wrong ledger target ' + rid)
            if rid == n['runs'][-1] and n.get('mode') != 'blocked':
                checks = [e['status'] for e in rows if e['event'] == 'verify']
                if rows[-1].get('status') != 'ok' or checks[-1] != 'ok':
                    issues.append(key + ' unsuccessful last run ' + rid)
    issues.extend(k + ' missing' for k in sorted(current.keys()-seen))
    return dict(active=len(current), covered=len(seen), issues=issues,
                blocked=[n['key'] for n in notes if n.get('mode') == 'blocked'])


def events(since):
    for path in [*sorted(LEDGER.parent.glob('events-*.jsonl.gz')), LEDGER]:
        if path == LEDGER or path.stat().st_mtime >= since.timestamp():
            with (gzip.open(path, 'rt') if path != LEDGER else path.open()) as stream:
                yield from stream


def remember(snapshot):
    if BASELINE.exists() and timestamp(json.loads(BASELINE.read_text())['at']) > timestamp(snapshot['at']):
        raise ValueError('A newer scan already exists')
    with tempfile.NamedTemporaryFile(mode='w', dir=BASELINE.parent, delete=False) as out:
        json.dump({k: v for k, v in snapshot.items() if k != 'changes'}, out)
    os.replace(out.name, BASELINE)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    cmd = parser.add_subparsers(dest='cmd', required=True)
    scan = cmd.add_parser('inventory')
    scan.add_argument('--previous', type=Path)
    scan.add_argument('--refresh', action='store_true')
    cmd.add_parser('template').add_argument('snapshot', type=Path)
    check = cmd.add_parser('verify')
    check.add_argument('snapshot', type=Path)
    check.add_argument('notes', type=Path)
    check.add_argument('--before', type=Path, required=True)
    check.add_argument('--remember', action='store_true')
    args = parser.parse_args()
    if args.cmd == 'inventory':
        report = inventory(args.refresh)
        old = args.previous or BASELINE
        previous = json.loads(old.read_text()) if args.previous or old.exists() else {}
        if previous.get('at'):
            try:
                base = SUPPORT / 'Claude/claude-code-sessions'
                report['fable_sessions'] = list(fable_sessions(base, timestamp(previous['at'])))
            except (OSError, ValueError, KeyError, TypeError) as e:
                report['issues'].append('Check Mac session history ' + type(e).__name__)
        report['changes'] = changes(previous, report)
    elif args.cmd == 'template':
        print(json.dumps(template(json.loads(args.snapshot.read_text())), indent=2))
        sys.exit(0)
    else:
        before = json.loads(args.before.read_text())
        snapshot = json.loads(args.snapshot.read_text())
        report = verify(snapshot, json.loads(args.notes.read_text()), events(timestamp(before['at'])), before, folder=args.notes.parent)
        if args.remember and not report['issues']:
            import repairs
            os.umask(0o077)
            with repairs.connect(repairs.ROOT/'repairs.sqlite') as db:
                report['issues'].extend(repairs.collect(db, snapshot))
                review = repairs.check_reviews(db, before, snapshot, report['issues'])
                report['issues'].extend(k+' missing repair review' for k in review['missing'])
            if not report['issues']:
                remember(snapshot)
    print(json.dumps(report, indent=2))
    sys.exit(int(bool(report['issues'])))
