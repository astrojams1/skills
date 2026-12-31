"""Join seven days of nominal starts to the shared gate and independent business logs."""
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

CODE = Path('/Volumes/ssd/code')
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'bin'))
import marketing_due as due
import marketing_gate as gate

CATALOG = Path('/Volumes/ssd/projects/skills/marketing-orchestration/catalog.json')
LOGS = {
    'app-sites': 'marketing/ledger.jsonl',
    'money-coaching': 'skills/lead-gen/ledger.jsonl',
    'pipsqueak': 'marketing/gtm/runs.jsonl',
    'vegas-microworks': 'ledger/runs.jsonl',
}
METRICS = {'prospects', 'first_emails_total', 'follow_ups_total', 'queued', 'bounces',
           'positive_replies_7d', 'active_slps', 'partner_contacts_sent', 'partner_replies',
           'applications_all', 'real_visitors_7d', 'real_yeses', 'real_yeses_7d',
           'funding_usd', 'patreon_usd', 'patrons', 'sends', 'real_replies', 'converted',
           'posts_social', 'posts_site', 'replied', 'waiting', 'swept', 'outlets_published',
           'cold_sent_24h', 'bids_submitted_7d', 'human_replies_7d'}


def git(repo, *args):
    return subprocess.run(['git', '-C', repo, *args], text=True, check=True, capture_output=True,
                          timeout=90).stdout


def log_path(job, files):
    """Match the job before using a shared ledger. Never guess between two sources."""
    name = job['id']
    repo = Path(job['repo']).name
    skill = name.removeprefix('cs-').removesuffix('-other')
    if job.get('audit_log'):
        path = job['audit_log']
        if path not in files:
            raise ValueError('Missing configured log')
        return path
    choices = [p for p in files if Path(p).name in ('LEDGER.md', 'ledger.jsonl', 'runs.jsonl')
               and skill in Path(p).parts]
    if len(choices) == 1:
        return choices[0]
    if not choices and repo in LOGS and LOGS[repo] in files:
        return LOGS[repo]
    if not choices and repo not in LOGS:
        choices = [p for p in files if p in ('marketing/ledger.jsonl','ledger/runs.jsonl','runs.jsonl')]
        if len(choices) == 1:
            return choices[0]
    raise ValueError('Check business ledger mapping')


def rows(text, job, repo):
    if repo == 'cleanstreets' or text.lstrip().startswith('#'):
        for section in re.split(r'^## ', text, flags=re.M):
            header = re.match(r'(\d{4}-\d\d-\d\dT\S+) \| run (\d+) \| ([\w-]+)', section)
            if not header:
                continue
            ts, number, status = header.groups()
            line = re.search(r'^- metrics: (.+)$', section, re.M)
            fields = dict(re.findall(r'(\w+)=([^ ]+)', line[1])) if line else {}
            # gmail_api fold records deliveries already described in the business pass.
            if 'folded' in fields:
                continue
            yield dict(ts=ts, status=status, run_id=number, slot=fields.get('nominal_slot'),
                       counts={k: int(v) for k,v in fields.items() if v.isdigit()})
        return
    for line in text.splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get('event') not in ('end', None):
            continue
        if repo not in LOGS and r.get('job', job) != job:
            continue
        if repo == 'app-sites' and r.get('runner') != job.split('-')[-1]:
            continue
        if repo == 'vegas-microworks' and job == 'vegas-microworks-outreach':
            # The outreach ledger also covers the weekly review and issue replies.
            source = r.get('source') or ''
            if r.get('run') not in ('full', 'midday', 'reply') or re.search(r'\bissue[ .]\d+', source, re.I):
                continue
            if not r.get('slot') and source.startswith('slot '):
                match = re.match(r'slot (\d{4}-\d\d-\d\d\.\d{4})(?=[,;\s]|$)', source)
                if not match:
                    continue
                r['slot'] = match[1]
        yield r


def local_time(ts, zone):
    d = datetime.fromisoformat(ts.replace('Z', '+00:00'))
    if d.tzinfo is None:
        raise ValueError('undated time zone')
    return d.astimezone(zone)


def browser_counts(events, start, now):
    """Both stages can end hours after dispatch and may lack a slot. Use actual end times."""
    counts = Counter()
    fields = ('open', 'reuse', 'verify', 'recovery', 'prevented', 'waste')
    corrections = {(e.get('run_id'), e['corrects']) for e in events if e.get('corrects')}
    for e in events:
        if (e.get('run_id'), e.get('ts')) in corrections:
            continue
        try:
            if not start < local_time(e['ts'], timezone.utc) <= now:
                continue
        except (ValueError, KeyError, AttributeError, TypeError):
            counts['invalid_dates'] += 1
            continue
        counts['stages'] += 1
        if e.get('native_review'):
            counts['native_review'] += 1
        carried = e.get('carried_browser')
        if carried is not None:
            if isinstance(carried, dict) and all(type(carried.get(k)) is int and carried[k] >= 0 for k in fields):
                counts.update({k: carried[k] for k in fields})
                counts['carried_windows'] += 1
            else:
                counts['unmeasured'] += 1
        row = e.get('browser')
        if not isinstance(row, dict) or any(type(row.get(k)) is not int or row[k] < 0 for k in fields):
            counts['unmeasured'] += 1
            continue
        counts.update({k: row[k] for k in fields})
        counts['separate'] += int(bool(row.get('separate')))
        engine = e.get('agent')
        if engine not in ('claude', 'codex'):
            engine = 'other'
        counts[engine + '_bridge_stages'] += int(bool(row.get('bridge')))
    return dict(counts)


def measure(job, state, events, now):
    # Count older superseded scans too. Dispatch normally coalesces them.
    raw = dict(job, schedule=[dict(x, coalesce=False) for x in job['schedule']])
    start = now - timedelta(days=7)
    raw['from'] = max(due.instant(job['from']), start).isoformat()
    zone = ZoneInfo(job['timezone'])
    nominal = [x for x in due.occurrences(raw, now) if local_time(x['scheduled_at'], zone) > start]
    name = job['id']
    done = {k.split('/', 1)[1]: v for k, v in state['finished'].items() if k.startswith(name + '/')}
    slots = {x['slot']: local_time(x['scheduled_at'], zone) for x in nominal}
    if not slots:
        return {'due': 0, 'last_closed': max((k for k in done if due.SLOT.fullmatch(k)), default=None),
                'check': 'Inspect the latest actual pass and replay its work.'}
    counts, exact, near = Counter(), Counter(), Counter()
    metrics = {}
    errors = 0
    for e in events:
        try:
            ts = local_time(e.get('ts') or e['at'], zone)
        except (ValueError, TypeError, KeyError, AttributeError):
            errors += 1
            continue
        if not start <= ts <= now or e.get('pass') in ('webhook', 'event'):
            continue
        # Never assign a surplus run, event reply or off-day field pass by proximity alone.
        if e.get('pass') == 'surplus' or 'surplus' in str(e.get('run_id', '')):
            continue
        k = e.get('slot')
        if k:
            if k not in slots:
                continue
            exact[k] += 1
        else:
            prev = max((k for k in slots if slots[k] <= ts), default=None)
            if not prev or ts - slots[prev] >= timedelta(minutes=60):
                continue
            near[prev] += 1
        status = str(e.get('status') or e.get('outcome') or 'recorded')
        counts[status if status in ('success','partial','failed','ok','noop','skipped','blocked') else 'recorded'] += 1
        for data in [e, e.get('counts'), e.get('metrics_after')]:
            if isinstance(data, dict):
                for k, value in data.items():
                    if k in METRICS and type(value) in (int, float):
                        if k not in metrics or ts > metrics[k][0]:
                            metrics[k] = (ts, value)
    closed = slots.keys() & done.keys()
    holds = [v for v in state.get('effects', {}).values() if v.get('job') == name]
    extra = {}
    if name == 'app-marketing-mac':
        extra['browser'] = browser_counts(events, start, now)
    return dict(**extra, due=len(slots), closed=len(closed), missing=sorted(slots.keys()-closed),
                superseded=sorted(k for k in closed if 'supersed' in str(done[k]).lower()),
                open_actions=len(holds), direct_slot_matches=len(closed & exact.keys()),
                time_only_matches=len((closed - exact.keys()) & near.keys()),
                no_close_log_match=sorted(closed-exact.keys()-near.keys()),
                multiple_direct_logs=sorted(k for k in exact if exact[k] > 1),
                log_results=dict(counts), unparsed_times=errors,
                latest_counts={k: {'as_of': t.isoformat(), 'value': v} for k,(t,v) in metrics.items()})


def main():
    now = datetime.now(timezone.utc)
    jobs = json.loads(CATALOG.read_text())['jobs']
    report = {'at': now.isoformat(), 'days': 7, 'jobs': {}, 'errors': {}}
    cache = {}
    for j in jobs:
        name = j['id']
        try:
            repo = Path(j['repo']).name
            if not repo or Path(j['repo']).resolve().parent != CODE:
                raise ValueError('Check project root')
            key = (repo, j['group'])
            if key not in cache:
                ref = git(j['repo'], 'symbolic-ref', '--short', 'refs/remotes/origin/HEAD').strip()
                branch = ref.removeprefix('origin/')
                git(j['repo'], 'fetch', '-q', 'origin', branch)
                commit = git(j['repo'], 'rev-parse', 'origin/'+branch).strip()
                store = gate.GitState(j['repo'], j['group'])
                head = store.head()
                if not head:
                    raise ValueError('no gate head')
                files = git(j['repo'], 'ls-tree', '-r', '--name-only', commit).splitlines()
                cache[key] = (commit, head, store.read(head), files, {})
            commit, head, state, files, logs = cache[key]
            path = log_path(j, files)
            if path not in logs:
                logs[path] = git(j['repo'], 'show', commit+':'+path)
            data = logs[path]
            events = list(rows(data, name, repo))
            if not events:
                raise ValueError('no ledger rows')
            result = measure(j, state, events, now)
            prior = measure(j, state, events, now - timedelta(days=7))
            report['jobs'][name] = dict(result, prior_week=prior, gate=head[:12], code=commit[:12], log=path)
        except (KeyError, ValueError, TypeError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
            report['errors'][name] = type(exc).__name__
    print(json.dumps(report, indent=2))
    return int(not jobs or bool(report['errors']))


if __name__ == '__main__':
    sys.exit(main())
