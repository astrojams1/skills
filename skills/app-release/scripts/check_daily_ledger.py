"""Read the current App Review run's activity before closing a skill. Never write on its behalf."""
import gzip
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

LEDGER = Path.home() / 'Library/Application Support/AgentActivityLedger/events.jsonl'


def records(run, ledger=LEDGER):
    start = datetime.strptime(run, 'app-review-daily-%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
    for path in [*sorted(ledger.parent.glob('events-*.jsonl.gz')), ledger]:
        if path != ledger and path.stat().st_mtime < start.timestamp():
            continue
        with (path.open() if path == ledger else gzip.open(path, 'rt')) as stream:
            for line in stream:
                if run in line:
                    row = json.loads(line)
                    key = row['run_id']
                    if key == run or key.startswith(run + '-'):
                        yield row


def problems(rows, run, closing):
    if closing != run and not closing.startswith(run + '-'):
        raise ValueError('Expected the daily ID or its child ID')
    groups = {closing: []}
    for row in rows:
        key = row['run_id']
        if closing == run or key == closing:
            groups.setdefault(key, []).append(row)
    for key, events in groups.items():
        phases = [e['event'] for e in events]
        if phases.count('start') != 1 or phases[0] != 'start':
            yield key + ' needs one start at the beginning'
        if len({e['skill'] for e in events}) > 1:
            yield key + ' is shared by multiple skills'
        work = [i for i, phase in enumerate(phases) if phase in ('action', 'finding')]
        if not work:
            yield key + ' lacks an action or finding'
        if not any(e['event'] == 'verify' and (e.get('evidence') or e.get('artifacts'))
                   for e in events[work[-1] + 1 if work else 0:]):
            yield key + ' needs verification with evidence after the work'
        if key == closing:
            if 'end' in phases:
                yield key + ' already closed'
        elif phases.count('end') != 1 or phases[-1] != 'end':
            yield key + ' needs exactly one final end'


if __name__ == '__main__':
    parent, current = sys.argv[1:]
    issues = list(problems(records(parent), parent, current))
    if issues:
        sys.exit('\n'.join(issues))
    print(current + ' ready to close')
