"""Independent, private work register for the hourly and weekly reviewers. No job dispatch."""
import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import repairs

ROOT = repairs.ROOT
PT = ZoneInfo("America/Los_Angeles")
FINAL = {"delivered", "released", "resolved"}
OWNERS = {"inbox-processor": "cloud-c1bf5cebaab7718db378", "patreon-growth": "cloud-7b96380a8cb66498783f"}


def setup(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS intake(id INTEGER PRIMARY KEY, task TEXT, ref TEXT, at TEXT,
      receipt TEXT, UNIQUE(task,ref));
    CREATE TABLE IF NOT EXISTS parts(seq INTEGER PRIMARY KEY, at TEXT, name TEXT, body TEXT, proof TEXT);
    CREATE INDEX IF NOT EXISTS by_name ON parts(name,seq);
    CREATE TABLE IF NOT EXISTS source_state(name TEXT PRIMARY KEY, body TEXT);
    CREATE TABLE IF NOT EXISTS tracking(start TEXT);
    """)


def capture(db, task, ref, at):
    db.execute("INSERT OR IGNORE INTO intake(task,ref,at) VALUES(?,?,?)", (task, ref, at))


def collect(db, now, watch):
    # Start with outstanding prior decisions and the last day, then cover every new receipt.
    start = db.execute("SELECT start FROM tracking").fetchone()
    if not start:
        db.execute("INSERT INTO tracking VALUES(?)", ((now - timedelta(days=1)).isoformat(),))
    for r in db.execute("""SELECT * FROM observations WHERE at >= (SELECT start FROM tracking)
                          AND task != 'codex-hourly-recovery' AND
                          (alert OR result NOT IN ('started','cloud-running','cloud-pending','cloud-in_progress',
                          'thread-in_progress','thread-running','thread-queued'))"""):
        capture(db, r['task'], 'run:'+str(r['id']), r['at'])
    for r in db.execute("""SELECT * FROM reviews WHERE id IN (SELECT max(id) FROM reviews GROUP BY task)
                          AND status IN ('blocked','open','watching')"""):
        capture(db, r['task'], 'repair:'+str(r['id']), r['at'])
    if watch.exists() or not (watch.parent/'finished.json').exists():
        with watch.open() as f:
            latest = {}
            for line in f:
                v = json.loads(line)
                for ref in v['refs']:
                    latest[v['task'], ref] = v
            for (key, ref), v in latest.items():
                if v['status'] in ('open', 'watching', 'blocked'):
                    capture(db, key, 'watch:'+ref, v['at'])


def source(repo):
    def git(*args):
        return subprocess.run(['git', '-C', str(repo), *args], check=True, timeout=35,
                              capture_output=True, text=True).stdout
    git('fetch', '-q', 'origin', 'master')
    return json.loads(git('show', 'origin/master:.claude/skills/threads.json'))


def sync(db, data, now):
    # Observe the owning registry separately from success claims. Never discard a vanished item.
    current = {}
    for thread in data['threads'] + data.get('closed', []):
        if not thread.get('items'):
            raise ValueError('missing parts for '+thread['thread'])
        for part in thread['items']:
            key = 'cs/'+thread['thread']+'/'+part['id']
            if key in current:
                raise ValueError('duplicate part '+key)
            current[key] = part
    previous = dict(db.execute("SELECT name,body FROM source_state"))
    for key, part in current.items():
        body = json.dumps(part, sort_keys=True)
        if previous.get(key) == body:
            continue
        # An actual change needs an independent read, including a claimed delivery.
        task = OWNERS[part['owner']]
        capture(db, task, key+'@'+hashlib.sha256(body.encode()).hexdigest()[:16], now.isoformat())
        db.execute("INSERT OR REPLACE INTO source_state VALUES(?,?)", (key, body))
    return sorted(previous.keys()-current.keys())


def latest(db):
    return {r['name']: r for r in db.execute("SELECT * FROM parts WHERE seq IN (SELECT max(seq) FROM parts GROUP BY name)")}


def moment(value):
    when = datetime.fromisoformat(value)
    if not when.tzinfo:
        raise ValueError('give a time with zone')
    return when


def proof_ok(path):
    p = Path(path)
    return p.is_absolute() and p.is_file() and p.stat().st_size > 0


def required(d, names):
    for name in names.split():
        if not isinstance(d.get(name), str) or not d[name].strip():
            raise ValueError('missing '+name)


def batch(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:20]


def pending(db, task):
    return [r[0] for r in db.execute("SELECT ref FROM intake WHERE task=? AND receipt IS NULL ORDER BY id", (task,))]


def record(db, entry, now):
    required(entry, 'task proof outcome')
    task, proof = entry['task'], entry['proof']
    if not proof_ok(proof) or not isinstance(entry.get('items'), list):
        raise ValueError('supply a nonempty proof file and explicit items list')
    refs = pending(db, task)
    if entry.get('batch') and (not refs or batch(refs) != entry['batch']):
        raise ValueError('new evidence, read the batch again')
    if not entry.get('batch') and not entry['items']:
        raise ValueError('nothing to record')
    before = latest(db)
    seen = set()
    for item in entry['items']:
        required(item, 'id owner state action source')
        name = task+'/'+item['id']
        if name in seen or '/' in item['id']:
            raise ValueError('use one stable ID per deliverable')
        seen.add(name)
        prior = before.get(name)
        old = json.loads(prior['body']) if prior else {}
        if item.get('version', 0) != (prior['seq'] if prior else 0):
            raise ValueError('read latest version first')
        item['opened'] = old.get('opened', now.isoformat())
        if item['state'] in FINAL:
            required(item, 'receipt')
            if not prior or item['receipt'].lower() in ('sent','done','ok','verified','complete'):
                raise ValueError('close an existing part with an exact receipt')
        else:
            if item['state'] not in ('ready', 'prepared', 'waiting'):
                raise ValueError('unknown stage')
            if item['state'] == 'waiting':
                required(item, 'dependency')
            required(item, 'check due')
            if moment(item['check']) > moment(item['due']):
                raise ValueError('first check must be by deadline')
            if old.get('due') and moment(item['due']) > moment(old['due']):
                required(item, 'rescheduled_by')
        db.execute("INSERT INTO parts(at,name,body,proof) VALUES(?,?,?,?)",
                   (now.isoformat(), name, json.dumps(item), proof))
    if entry.get('batch'):
        db.execute("UPDATE intake SET receipt=? WHERE task=? AND receipt IS NULL",
                   (json.dumps(dict(entry, at=now.isoformat())), task))


def report(db, now):
    active = {r[0] for r in db.execute('SELECT task FROM registered')}
    needs = {}
    for row in db.execute("SELECT task,min(at) FROM intake WHERE receipt IS NULL GROUP BY task ORDER BY min(at)"):
        refs = pending(db, row[0])
        needs[row[0]] = dict(first=row[1], batch=batch(refs), refs=refs)
    todos = {}
    for key, r in latest(db).items():
        item = json.loads(r['body'])
        why = []
        if not proof_ok(r['proof']):
            why.append('missing proof')
        if item['state'] not in FINAL:
            if item['owner'] not in active:
                why.append('missing owner')
            if moment(item['due']) < now:
                why.append('late')
            if item['state'] == 'ready' or moment(item['check']) <= now:
                why.append('act now')
        if why:
            todos[key] = dict(item, version=r['seq'], why=why)
    day = now.astimezone(PT).date().isoformat()
    for key, body in db.execute("SELECT * FROM source_state"):
        item = json.loads(body)
        why = []
        if item['state'] in FINAL:
            if not item.get('receipt'):
                why.append('missing receipt')
        else:
            if OWNERS.get(item['owner']) not in active:
                why.append('missing owner')
            if item['state'] == 'ready' or item['check'] <= day or item['due'] <= day:
                why.append('late' if item['due'] < day else 'check owner')
        if why:
            todos[key] = dict(item, why=why)
    return dict(registered=len(active), intake=needs, work=todos,
                tracked=len(latest(db))+db.execute('SELECT count(*) FROM source_state').fetchone()[0])


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('cmd', choices=['scan','record','list'])
    parser.add_argument('file', type=Path, nargs='?')
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    with repairs.connect(ROOT/'repairs.sqlite') as db:
        setup(db)
        if args.cmd == 'record':
            db.execute('BEGIN IMMEDIATE')
            for entry in json.loads(args.file.read_text()):
                record(db, entry, now)
            return
        if args.cmd == 'list':
            print(json.dumps({k: dict(json.loads(v['body']), version=v['seq'], proof=v['proof'])
                              for k, v in latest(db).items()}, indent=2))
            return
        issues = []
        try:
            data = source(repairs.audit.CODE/'cleanstreets')
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            data = None
            issues.append('owner source '+type(exc).__name__)
        db.execute('BEGIN IMMEDIATE')
        try:
            collect(db, now, ROOT/'claude-watch/reviews.jsonl')
            if data is not None:
                issues.extend('disappeared '+k for k in sync(db, data, now))
        except (KeyError, TypeError, OSError, ValueError, sqlite3.Error) as exc:
            issues.append('incomplete intake '+type(exc).__name__)
        result = report(db, now)
        if not result['registered']:
            issues.append('missing registrations')
        print(json.dumps(dict(result, issues=issues, at=now.isoformat()), indent=2))
        return int(bool(issues))


if __name__ == '__main__':
    raise SystemExit(main())
