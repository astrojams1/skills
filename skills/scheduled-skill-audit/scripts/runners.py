"""Read Codex registrations and runner definitions. Keep briefs and thread IDs private."""
import json
import plistlib
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from discovery import SALES, digest
from schedule_rules import hints


def key_for(ident):
    return digest(ident.encode())[:20]


def database(path):
    return closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True))


def automations(home, issues):
    import tomllib
    seen = set()
    with database(home/'sqlite/codex.db') as db:
        registry = {r[0]: r[1:] for r in db.execute(
            'select id,status,kind,rrule,prompt,model,target_thread_id from automations')}
    for path in sorted((home/'automations').rglob('automation.toml')):
        try:
            data = tomllib.loads(path.read_text())
            ident = data['id']
            seen.add(ident)
            key = key_for(ident)
            fields = ('status', 'kind', 'rrule', 'prompt', 'model', 'target_thread_id')
            if registry.get(ident) != tuple(data.get(k) for k in fields):
                issues.append('Reconcile Codex file and registration ' + key)
            item = {k: data.get(k) for k in ('name', 'status', 'kind', 'rrule', 'model', 'execution_environment')}
            if data['status'] not in ('ACTIVE', 'PAUSED', 'DISABLED', 'DELETED', 'COMPLETED'):
                issues.append('Check Codex status ' + key)
            if data.get('kind') == 'heartbeat' and not item['model'] and data['status'] == 'ACTIVE':
                # A heartbeat resumes a thread. Check its actual model.
                state = max(home.glob('state_*.sqlite'), key=lambda f: f.stat().st_mtime)
                with database(state) as db:
                    target = db.execute('select model from threads where id=?', (data['target_thread_id'],)).fetchone()
                item['model'] = target[0] if target else None
            route = [data.get(k) for k in ('cwds', 'target_thread_id', 'remote_host', 'local_environment_config_path')]
            yield dict(item, key=key, source='Codex', cwd_sha=digest(json.dumps(route).encode()),
                       prompt_sha=digest(data['prompt'].encode()), review=hints(data['prompt']),
                       sales=bool(SALES.search(data['prompt'])))
        except (KeyError, OSError, TypeError, ValueError, sqlite3.Error) as exc:
            issues.append('Unreadable automation ' + key_for(str(path)) + ' ' + type(exc).__name__)
    for ident, row in registry.items():
        if ident not in seen and row[0] == 'ACTIVE':
            issues.append('Active Codex registration missing file ' + key_for(ident))


def workers(root, home, agents, catalog):
    label = 'com.astro.marketing-handoff-recovery'
    launch = plistlib.loads((agents / (label + '.plist')).read_bytes())
    runner = root/'run-hourly-recovery.py'
    if str(runner) not in launch['ProgramArguments']:
        raise ValueError('Recovery launcher changed')
    model = re.search(r"""['"]--model['"],\s*['"]([^'"]+)""", runner.read_text())
    brief = '\n'.join((root / f).read_text() for f in (runner.name, 'native-standby.md', 'hourly-recovery.md'))
    yield dict(key='hourly-recovery', source='Codex CLI', name='Hourly handoff recovery',
               schedule=launch['StartCalendarInterval'], status='ACTIVE', sales=True,
               model=model[1] if model else None, prompt_sha=digest(brief.encode()), review=hints(brief))
    protocol = (root/'codex-worker-protocol.md').read_text()
    worker = (Path(__file__).resolve().parents[3]/'bin/marketing_worker.py').read_text()
    pin = re.search(r'"exec",\s*"--model",\s*"([^"]+)"', worker)
    model = pin[1] if pin else None
    for job in catalog:
        for field, kind in [('prompt', 'fallback'), ('surplus_prompt', 'supplement')]:
            if field == 'surplus_prompt' and not job.get(field):
                continue
            brief = protocol + '\n' + job[field]
            route = [job.get(k) for k in ('repo', 'group', 'timezone', 'schedule', 'from', 'reply_issues')]
            yield dict(key=kind+'-'+job['id'], source='Codex CLI', job=job['id'], kind=kind, sales=True,
                       name=kind+' '+job['id'], schedule=job['schedule'], model=model,
                       status='PAUSED' if (root/'PAUSED').exists() else 'ACTIVE',
                       cwd_sha=digest(json.dumps(route, sort_keys=True).encode()),
                       prompt_sha=digest(brief.encode()), review=hints(brief))
