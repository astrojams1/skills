"""Check delivery gaps and repeated follow-ups, without reading mail or starting workflows."""
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from urllib.parse import urlencode
import statistics
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'bin'))
from marketing_sender_health import QUEUE, WORKFLOWS, read


def summarize(rows):
    output = {}
    for field in ('orgId', 'to', 'subject', 'body', 'followUp', 'followUp2'):
        values = [' '.join(str(r.get(field) or '').lower().split()) for r in rows]
        counts = Counter(v for v in values if v)
        output[field] = dict(unique=len(counts), largest_group=max(counts.values(), default=0),
                             blank=values.count(''))
    return dict(drafts=len(rows), fields=output)


def cadence(runs):
    starts = sorted(datetime.fromisoformat(x['created_at'].replace('Z', '+00:00'))
                    for x in runs if x['event'] == 'schedule')
    gaps = [(b-a).total_seconds()/60 for a,b in zip(starts, starts[1:])]
    return dict(rows=len(runs), schedule=len(starts),
                successes=sum(x['event']=='schedule' and x['conclusion']=='success' for x in runs),
                last=starts[-1].isoformat() if starts else None,
                median_minutes=round(statistics.median(gaps), 1) if gaps else None,
                longest_minutes=round(max(gaps), 1) if gaps else None)


def recent(repo, workflow, now, fetch=read):
    # A median over the latest 100 runs can hide a stalled clock. Query a full day by event.
    end = now.astimezone(timezone.utc).replace(microsecond=0) - timedelta(minutes=10)
    start = end - timedelta(days=1)
    query = urlencode(dict(event='schedule', per_page=1,
                           created=start.strftime('%Y-%m-%dT%H:%M:%SZ') + '..' +
                           (end-timedelta(seconds=1)).strftime('%Y-%m-%dT%H:%M:%SZ')))
    url = f'repos/astrojams1/{repo}/actions/workflows/{workflow}.yml/runs?{query}'
    def count(suffix):
        n = fetch(['gh','api','--method','GET',url+suffix])['total_count']
        if type(n) != int or n < 0:
            raise ValueError('Invalid workflow count')
        return n
    return dict(start=start.isoformat(), end=end.isoformat(), scheduled_starts=count(''),
                successful=count('&status=success'))


def main():
    report = dict(at=datetime.now(timezone.utc).isoformat(), workflows={}, issues=[])
    errors = (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError)
    for repo, workflow in WORKFLOWS.items():
        try:
            path = f'repos/astrojams1/{repo}/actions/workflows/{workflow}.yml/runs?per_page=100'
            rows = read(['gh','api','--method','GET',path])['workflow_runs']
            report['workflows'][repo] = cadence(rows)
            report['workflows'][repo]['day'] = recent(repo, workflow, datetime.fromisoformat(report['at']))
        except errors as exc:
            report['issues'].append(repo+' '+type(exc).__name__)
    try:
        root = '/Volumes/ssd/code/money-coaching'
        path = 'content/outreach/outbox.json'
        drafts = read(['git','-C',root,'show','origin/main:'+path])
        last = subprocess.check_output(['git','-C',root,'log','-1','--format=%H','origin/main','--',path],
                                       timeout=15, text=True).strip()
        old = read(['git','-C',root,'show',last+'^:'+path])
        previous = {r['orgId'] for r in old}
        new = [r for r in drafts if r['orgId'] not in previous]
        queue = read(['curl','--disable','--fail','--silent','--max-time','15',QUEUE])
        report['coaching'] = dict(commit=last[:12], all_drafts=summarize(drafts), new=summarize(new),
                                  pending=len(queue['outbox']['pending']),
                                  known_new=sum(r['orgId'] in queue['known'] for r in new),
                                  outcomes={key: sum(r[key] for r in queue['approaches'])
                                            for key in ('queued','sent','positive')})
    except errors as exc:
        report['issues'].append('coaching '+type(exc).__name__)
    print(json.dumps(report, indent=2))
    return int(bool(report['issues']))


if __name__ == '__main__':
    sys.exit(main())
