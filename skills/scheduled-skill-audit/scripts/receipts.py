"""Read metadata only. A launch, archived thread or completed turn is not proof of an outcome."""
import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from audit import CODE, CODEX, PRIVATE, SUPPORT, events, timestamp
from runners import database, key_for
import browser_cleanup


def utc(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat()


def cloud(snapshot):
    for row in snapshot['records']:
        if row['source'] != 'Cloud' or not row.get('last'):
            continue
        result = row['last'].removeprefix('ROUTINE_RUN_STATUS_').lower()
        alert = result not in ('succeeded', 'running', 'pending', 'in_progress')
        yield row['key'], row['last_at'], 'cloud-'+result, alert


def mac(since, now, jobs=()):
    launches = defaultdict(list)
    for path in (SUPPORT/'Claude/claude-code-sessions').glob('*/*/local_*.json'):
        if path.stat().st_mtime < since.timestamp():
            continue
        item = json.loads(path.read_bytes())
        if not item.get('scheduledTaskId'):
            continue
        key = 'mac-'+item['scheduledTaskId']
        when = utc(item['createdAt']/1000)
        launches[key].append(timestamp(when))
        if item.get('interruptedAwaitingPerson'):
            yield key, when, 'interrupted', True
        elif item.get('completedTurns'):
            yield key, when, 'turn-recorded', False
        else:
            # After an hourly check with no finished turn, inspect the live session before any action.
            if now - timestamp(when) >= timedelta(hours=1):
                yield key, when, 'check-unfinished-turn', True


    # A dispatch stamp can exist even when no session was ever created.
    for job in jobs:
        if job.get('source') != 'Mac' or not job.get('last_dispatch'):
            continue
        dispatch = timestamp(job['last_dispatch'])
        if dispatch >= since and now - dispatch >= timedelta(hours=1) and not any(
                abs(when - dispatch) < timedelta(hours=1) for when in launches[job['key']]):
            yield job['key'], dispatch.isoformat(), 'dispatch-without-session', True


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
            # A completed turn can have an incomplete read. Older receipts omit these fields.
            scan = item.get('schedule_scan', 'ok')
            if scan != 'ok':
                result = scan if scan in ('partial', 'unavailable') else 'unknown'
                yield 'codex-hourly-recovery', item['started_at'], 'schedule-' + result, True
            followup = (item.get('followup') or '').partition(' ')[0]
            if 'followup' in item and followup not in ('current', 'pending'):
                result = followup if followup in ('partial', 'failed') else 'unknown'
                yield 'codex-hourly-recovery', item['started_at'], 'followup-' + result, True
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
        key = 'codex-fallback-app-marketing-mac' if r.get('agent') == 'codex' else 'mac-app-marketing-mac'
        waste = any(isinstance(r.get(k), dict) and r[k].get('waste') for k in ('browser','carried_browser'))
        if waste or r.get('problem') == 'browser-reopens' and r.get('event') == 'finding':
            yield key, r['ts'], 'browser-waste', True
        if r.get('native_review'):
            yield key, r['ts'], 'browser-evidence', True


def prior_reviews(since):
    for path in (PRIVATE/'scheduled-skill-audit/reports').rglob('notes.json'):
        if path.stat().st_mtime >= since.timestamp():
            yield path, json.loads(path.read_bytes())


def unresolved(since):
    for path, notes in prior_reviews(since):
        for r in notes:
            if r.get('mode') == 'blocked':
                yield r['key'], utc(path.stat().st_mtime), 'audit-blocked', True


# Jobs whose own runs log under the audit skill. Any other job named on an audit's end row was only reviewed by it.
AUDITORS = {'mac-weekly-skill-improvement', 'codex-hourly-recovery', 'Weekly scheduled skill audit',
            'Check Claude’s scheduled runs and verify repairs'}


def ledger(tasks, since, *, check_browser=False):
    checks = defaultdict(list)
    tests = {rid for _, notes in prior_reviews(since) for n in notes for rid in n.get('runs', [])}
    names = defaultdict(set)
    auditors = {row['key'] for row in tasks if AUDITORS & {row['key'], row['name']}}
    for row in tasks:
        for target in (row['key'], row['name']):
            names[target].add(row['key'])
    run_targets = defaultdict(set)
    for line in events(since):
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get('event') == 'start' and r.get('operation') == 'isolated-replay':
            tests.add(r['run_id'])
        rid = r.get('run_id')
        if not rid or rid in tests:
            continue
        # End and finding rows often omit the job identifier carried on start.
        matched = {k for t in r.get('targets') or [] if isinstance(t, str) and len(names.get(t, ())) == 1
                   for k in names[t]}
        if r.get('event') == 'start':
            run_targets[rid] = matched
        if r.get('event') in ('verify', 'end') and 'browser_cleanup' in r:
            for key in matched or run_targets.get(rid, set()):
                if browser_cleanup.valid(r['browser_cleanup']):
                    checks[key].append(timestamp(r['ts']))
                else:
                    yield key, r['ts'], 'browser-cleanup-review', True
        if r.get('event') not in ('end', 'finding'):
            continue
        targets = matched or run_targets.get(rid, set())
        if r.get('event') == 'end':
            run_targets.pop(rid, None)
            if r.get('skill') == 'scheduled-skill-audit':
                targets = targets & auditors  # a partial review is not a failed run of each job it read
        if not targets:
            continue
        waste = any((r.get(k) or {}).get('waste', 0) for k in ('browser', 'metrics_after')
                    if isinstance(r.get(k), dict))
        for key in targets:
            status = 'waste' if waste else r.get('status')
            finding = r['event'] == 'finding' and r.get('status') not in ('ok', 'skipped')
            yield key, r['ts'], 'ledger-'+str(status), finding or status in ('waste', 'failed', 'partial', 'deferred')

    if check_browser:
        yield from browser_cleanup.missing(browser_cleanup.sessions(since, SUPPORT, CODEX.parent), checks, since)
