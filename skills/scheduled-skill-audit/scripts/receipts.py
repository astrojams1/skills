"""Read metadata only. A launch, archived thread or completed turn is not proof of an outcome."""
import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from audit import CODE, CODEX, PRIVATE, SUPPORT, events, timestamp
from runners import database, key_for


def utc(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat()


def cloud(snapshot):
    for row in snapshot['records']:
        if row['source'] != 'Cloud' or not row.get('last'):
            continue
        result = row['last'].removeprefix('ROUTINE_RUN_STATUS_').lower()
        alert = result not in ('succeeded', 'running', 'pending', 'in_progress')
        yield row['key'], row['last_at'], 'cloud-'+result, alert


def mac(since, now):
    for path in (SUPPORT/'Claude/claude-code-sessions').glob('*/*/local_*.json'):
        if path.stat().st_mtime < since.timestamp():
            continue
        item = json.loads(path.read_bytes())
        if not item.get('scheduledTaskId'):
            continue
        key = 'mac-'+item['scheduledTaskId']
        when = utc(item['createdAt']/1000)
        if item.get('interruptedAwaitingPerson'):
            yield key, when, 'interrupted', True
        elif item.get('completedTurns'):
            yield key, when, 'turn-recorded', False
        else:
            # After an hourly check with no finished turn, inspect the live session before any action.
            if now - timestamp(when) >= timedelta(hours=1):
                yield key, when, 'check-unfinished-turn', True


def codex(since):
    with database(CODEX.parent/'sqlite/codex.db') as db:
        for ident, stamp in db.execute("select id,last_run_at from automations where kind='heartbeat' and last_run_at is not null"):
            yield 'codex-'+key_for(ident), utc(stamp/1000), 'heartbeat-start', False
        for ident, stamp, status in db.execute(
                'select automation_id,created_at,status from automation_runs where updated_at>=?',
                (since.timestamp()*1000,)):
            yield ('codex-'+key_for(ident), utc(stamp/1000), 'thread-'+status.lower(),
                   status not in ('ARCHIVED', 'PENDING_REVIEW', 'RUNNING', 'IN_PROGRESS', 'COMPLETED', 'QUEUED'))


def workers():
    folder = PRIVATE/'marketing-orchestration/worker-runtime'
    with (folder/'hourly-recovery.jsonl').open() as stream:
        for line in stream:
            item = json.loads(line)
            yield 'codex-hourly-recovery', item['started_at'], item['status'], item['status'] != 'completed'
    for item in json.loads((folder/'scheduler.json').read_bytes())['recent']:
        status = item['status']
        job = item.get('job') or ''
        if not job:
            key = 'codex-hourly-recovery'
        elif job.startswith('supplement.') or status.startswith('surplus-'):
            key = 'codex-supplement-'+job.removeprefix('supplement.')
        else:
            key = 'codex-fallback-'+job
        result = '-'.join([status] + [item[k] for k in ('stage', 'cause') if item.get(k)])
        yield key, utc(item['at']), result, status not in (
            'started', 'completed', 'superseded', 'parked', 'yielded', 'deferred')


def browser(path=CODE/'app-sites/marketing/ledger.jsonl'):
    """Use local proof between weekly reads of the default branch. Keep URL and content private."""
    with path.open() as stream:
        rows = [json.loads(line) for line in stream if line.strip()]
    corrected = {(r.get('run_id'), r['corrects']) for r in rows if r.get('corrects')}
    for r in rows:
        if r.get('runner') != 'mac' or (r.get('run_id'), r.get('ts')) in corrected:
            continue
        counts = r.get('browser')
        if (isinstance(counts, dict) and counts.get('waste')) or r.get('problem') == 'browser-reopens' and r.get('event') == 'finding':
            key = 'codex-fallback-app-marketing-mac' if r.get('agent') == 'codex' else 'mac-app-marketing-mac'
            yield key, r['ts'], 'browser-waste', True


def prior_reviews(since):
    for path in (PRIVATE/'scheduled-skill-audit/reports').rglob('notes.json'):
        if path.stat().st_mtime >= since.timestamp():
            yield path, json.loads(path.read_bytes())


def unresolved(since):
    for path, notes in prior_reviews(since):
        for r in notes:
            if r.get('mode') == 'blocked':
                yield r['key'], utc(path.stat().st_mtime), 'audit-blocked', True


def ledger(tasks, since):
    tests = {rid for _, notes in prior_reviews(since) for n in notes for rid in n.get('runs', [])}
    names = defaultdict(set)
    for row in tasks:
        for target in (row['key'], row['name']):
            names[target].add(row['key'])
    for line in events(since):
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get('event') == 'start' and r.get('operation') == 'isolated-replay':
            tests.add(r['run_id'])
        if r.get('run_id') in tests or r.get('event') not in ('end', 'finding') or not r.get('run_id'):
            continue
        targets = {k for t in r.get('targets') or [] if isinstance(t, str) and len(names.get(t, ())) == 1
                   for k in names[t]}
        if not targets:
            continue
        waste = any((r.get(k) or {}).get('waste', 0) for k in ('browser', 'metrics_after')
                    if isinstance(r.get(k), dict))
        for key in targets:
            status = 'waste' if waste else r.get('status')
            yield key, r['ts'], 'ledger-'+str(status), status in ('waste', 'failed', 'partial', 'deferred')
