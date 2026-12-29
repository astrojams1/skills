"""Private cross-engine repair history. Never start a job or change a registration."""
import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import audit
import receipts

ROOT = audit.PRIVATE/'scheduled-skill-audit'


def connect(path):
    db = sqlite3.connect(path, timeout=30)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS observations(
          id INTEGER PRIMARY KEY, task TEXT, at TEXT, result TEXT, alert INTEGER,
          UNIQUE(task,at,result));
        CREATE INDEX IF NOT EXISTS by_task ON observations(task,id);
        CREATE TABLE IF NOT EXISTS reviews(
          id INTEGER PRIMARY KEY, task TEXT, at TEXT, through INTEGER, status TEXT,
          proof TEXT, followup TEXT);
        CREATE INDEX IF NOT EXISTS by_review ON reviews(task,id);
        CREATE TABLE IF NOT EXISTS scans(at TEXT PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS registered(task TEXT PRIMARY KEY);
    """)
    return db


def add(db, rows, since):
    for key, at, result, alert in rows:
        stamp = audit.timestamp(at).astimezone(timezone.utc)
        if stamp >= since:
            db.execute('INSERT OR IGNORE INTO observations(task,at,result,alert) VALUES(?,?,?,?)',
                       (key, stamp.isoformat(), result, int(alert)))


def state(db, key):
    last = db.execute('SELECT * FROM reviews WHERE task=? ORDER BY id DESC LIMIT 1', (key,)).fetchone()
    current = dict(last) if last else dict(task=key, status='unreviewed', through=0)
    pending = db.execute('SELECT * FROM observations WHERE task=? AND id>? ORDER BY id',
                         (key, current['through'])).fetchall()
    alerts = [r for r in pending if r['alert']]
    if alerts:
        current.update(status='open', signals=sorted({r['result'] for r in alerts}), last_alert=alerts[-1]['at'])
    elif current['status'] in ('watching', 'blocked') and any(
            r['at'] > current['at'] and not r['result'].startswith('ledger-') and r['result'] not in (
                'heartbeat-start', 'started', 'cloud-running', 'cloud-pending', 'cloud-in_progress',
                'thread-running', 'thread-in_progress', 'thread-queued') for r in pending):
        # Surface follow-ups after the owning job runs. Never infer success from its exit.
        current.update(status='check-outcome' if current['status'] == 'watching' else 'check-dependency')
    if pending:
        current.update(through=pending[-1]['id'], new=len(pending))
    return current


def review(db, key, through, status, proof, followup, now):
    if not proof.is_file() or not proof.stat().st_size or not followup.strip():
        raise ValueError('Supply a nonempty proof file and next check')
    current = state(db, key)
    if status == 'verified' and current['status'] != 'check-outcome':
        raise ValueError('First record the fix, then inspect a later real run')
    if current['status'] in ('watching', 'check-outcome') and status == 'clear':
        raise ValueError('Check the live outcome before closing a fix')
    if current['through'] != through:
        raise ValueError('New evidence arrived. Read it first.')
    db.execute('INSERT INTO reviews(task,at,through,status,proof,followup) VALUES(?,?,?,?,?,?)',
               (key, now, through, status, str(proof.resolve()), followup))


def reconcile(db, rows, at):
    """A one-off can leave the schedule before either weekly review."""
    previous = db.execute('SELECT max(at) FROM scans').fetchone()[0]
    if previous and audit.timestamp(at) <= audit.timestamp(previous):
        return
    earlier = {r[0] for r in db.execute('SELECT task FROM registered')}
    current = {r['key'] for r in rows}
    for key in earlier - current:
        add(db, [(key, at, 'left-schedule', True)], audit.timestamp(at))
    db.execute('DELETE FROM registered')
    db.executemany('INSERT INTO registered VALUES(?)', [(k,) for k in current])
    db.execute('INSERT INTO scans VALUES(?)', (at,))


def cloud_window(db):
    """The first lost read and the last good scan bound the history to inspect."""
    def last(result):
        return db.execute('SELECT max(at) FROM observations WHERE task=? AND result=?',
                          ('codex-hourly-recovery', result)).fetchone()[0]

    lost = last('cloud-signed-out')
    if not lost:
        return None
    since = db.execute('SELECT max(at) FROM scans WHERE at<?', (lost,)).fetchone()[0]
    restored = last('cloud-read-restored')
    return dict(since=since, lost=lost, restored=restored if restored and restored > lost else None)


def cloud_access(db, snapshot, issues):
    """Wake the hourly owner once on loss and once on a complete read after it."""
    at = audit.timestamp(snapshot['at']).astimezone(timezone.utc)
    window = cloud_window(db)
    prior = db.execute('SELECT max(at) FROM scans').fetchone()[0]
    if prior and at <= audit.timestamp(prior):
        return
    if window and at <= audit.timestamp(window['restored'] or window['lost']):
        return
    waiting = window and not window['restored']
    if audit.SIGNED_OUT in snapshot['issues'] and not waiting:
        signal = 'cloud-signed-out'
    elif waiting and not issues and any(r['source'] == 'Cloud' for r in audit.active(snapshot['records'])):
        signal = 'cloud-read-restored'
    else:
        return
    add(db, [('codex-hourly-recovery', at.isoformat(), signal, True)], at)


def schedule_alerts(db, snapshot):
    """Keep a bad deployment open even when every scheduled run succeeded."""
    at = audit.timestamp(snapshot['at'])
    for key, part in snapshot.get('schedule_alerts', {}).items():
        current = state(db, key)
        if current.get('at') and at <= audit.timestamp(current['at']):
            continue
        signal = 'schedule-target-' + part
        if signal not in current.get('signals', []):
            add(db, [(key, snapshot['at'], signal, True)], at)


def collect(db, snapshot):
    rows = audit.tasks(snapshot)
    previous = db.execute('SELECT max(at) FROM scans').fetchone()[0]
    # Overlap late writes and retry incomplete scans. The unique observation key absorbs repeats.
    since = (audit.timestamp(previous) - timedelta(days=1) if previous
             else audit.timestamp(snapshot['at']) - timedelta(days=7))
    issues = list(snapshot['issues'])
    for source, observations in [('Cloud', receipts.cloud(snapshot)),
                                 ('Mac', receipts.mac(since, audit.timestamp(snapshot['at']), rows)),
                                 ('Codex', receipts.codex(since)), ('workers', receipts.workers()),
                                 ('browser', receipts.browser()),
                                 ('prior reviews', receipts.unresolved(since)), ('ledger', receipts.ledger(rows, since, check_browser=True))]:
        try:
            add(db, observations, since)
        except (ValueError, OSError, TypeError, AttributeError, KeyError, sqlite3.Error) as exc:
            issues.append('Incomplete '+source+' receipts '+type(exc).__name__)
    if not rows or len(rows) != len({r['key'] for r in rows}):
        issues.append('Empty or duplicate registration list')
    cloud_access(db, snapshot, issues)
    if not previous or audit.timestamp(snapshot['at']) > audit.timestamp(previous):
        schedule_alerts(db, snapshot)
    if not issues:
        reconcile(db, rows, snapshot['at'])
    return issues


def report(db, snapshot, brief=False, after=None):
    active = {r['key']: r for r in audit.tasks(snapshot)}
    keys = set(active)
    keys.update(row[0] for row in db.execute('SELECT DISTINCT task FROM observations WHERE alert=1'))
    keys.update(row[0] for row in db.execute('SELECT DISTINCT task FROM reviews'))
    out, missing = [], []
    for key in sorted(keys):
        item = state(db, key)
        if key == 'codex-hourly-recovery' and any(s in ('cloud-signed-out', 'cloud-read-restored')
                                                  for s in item.get('signals', [])):
            item['cloud_window'] = cloud_window(db)
        if after and key in active:
            fresh = item.get('at') and audit.timestamp(item['at']) >= after.get(key, after[None])
            if not fresh or item['status'] in ('open', 'check-outcome', 'check-dependency') or not Path(item['proof']).is_file():
                missing.append(key)
        if brief and item['status'] not in ('open', 'check-outcome', 'check-dependency'):
            continue
        if key not in active and item['status'] in ('clear', 'verified'):
            continue
        out.append(dict(item, active=key in active, name=active.get(key, {}).get('name')))
    return dict(active=len(active), items=out, missing=missing)


def check_reviews(db, before, snapshot, issues):
    issues.extend(before['issues'])
    initial = {r['key']: r for r in audit.tasks(before)}
    final = {r['key']: r for r in audit.tasks(snapshot)}
    if not final or len(final) != len(audit.tasks(snapshot)):
        issues.append('Empty or duplicate work list')
    if audit.timestamp(before['at']) > audit.timestamp(snapshot['at']):
        issues.append('Snapshots out of order')
    after = {None: audit.timestamp(before['at'])}
    for k, row in final.items():
        if k not in initial or audit.definition_changed(initial[k], row):
            after[k] = audit.timestamp(snapshot['at'])
    issues.extend('Reconcile departure '+k for k in initial.keys()-final.keys())
    return report(db, snapshot, after=after)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('--database', type=Path, default=ROOT/'repairs.sqlite')
    cmd = parser.add_subparsers(dest='cmd', required=True)
    scan = cmd.add_parser('scan')
    scan.add_argument('--snapshot', type=Path)
    scan.add_argument('--brief', action='store_true')
    check = cmd.add_parser('check')
    check.add_argument('snapshot', type=Path)
    check.add_argument('--before', type=Path, required=True)
    note = cmd.add_parser('record')
    note.add_argument('task')
    note.add_argument('through', type=int)
    note.add_argument('status', choices=['watching', 'blocked', 'verified', 'clear', 'open'])
    note.add_argument('proof', type=Path)
    note.add_argument('followup')
    args = parser.parse_args()
    with connect(args.database) as db:
        if args.cmd == 'record':
            db.execute('BEGIN IMMEDIATE')
            review(db, args.task, args.through, args.status, args.proof, args.followup,
                   datetime.now(timezone.utc).isoformat())
            return 0
        snapshot = json.loads(args.snapshot.read_text()) if args.snapshot else audit.inventory(registrations_only=True)
        issues = collect(db, snapshot)
        if args.cmd == 'check':
            before = json.loads(args.before.read_text())
            try:
                jobs = json.loads((args.before.parent / 'jobs.json').read_text())
                issues.extend(audit.work_review.problems(audit.tasks(snapshot), jobs, args.before.parent, before))
            except (ValueError, TypeError, KeyError, OSError):
                issues.append('Unreadable weekly work reviews')
            result = check_reviews(db, before, snapshot, issues)
        else:
            result = report(db, snapshot, brief=args.brief)
        print(json.dumps(dict(result, issues=issues), indent=2))
        return int(bool(issues or result['missing']))


if __name__ == '__main__':
    sys.exit(main())
