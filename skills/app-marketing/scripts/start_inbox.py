"""Return the inbox address after its own start has been saved. Never open a browser."""
import argparse
from datetime import datetime, timezone
import fcntl
import gzip
import json
from pathlib import Path
import re
import runpy

INBOX = 'https://business.facebook.com/latest/inbox/instagram_direct?asset_id=107861380972628'


def begin(core, agent, ledger):
    match = re.fullmatch(r'mkt-mac-(\d{8}T\d{6}Z)', core)
    if not match or agent not in ('claude', 'codex'):
        raise ValueError('Use the Mac core run ID and actual engine')
    run = 'cs-instagram-inbox-' + match[1]
    root = ledger['ROOT']
    # A repeated command for this run must neither start again nor reopen a finished inbox.
    with (root / '.cs-inbox-start.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        # Archive names use the Mac's local date. The run ID uses UTC.
        stamp = datetime.strptime(match[1], '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc).astimezone().strftime('%Y%m%d')
        archives = (p for p in root.glob('events-*.jsonl.gz') if p.name[7:15] >= stamp)
        started = False
        for path in [root / 'events.jsonl', *archives]:
            if not path.exists():
                continue
            with (gzip.open if path.suffix == '.gz' else open)(path, 'rt') as stream:
                for line in stream:
                    if run not in line:
                        continue
                    row = json.loads(line)
                    if row.get('run_id') != run:
                        continue
                    if row.get('agent') != agent:
                        raise ValueError('Check the current owner before continuing')
                    if row['event'] == 'end':
                        return dict(run_id=run, state='ended')
                    started |= row['event'] == 'start'
        if not started:
            ledger['append'](dict(skill='app-marketing', run_id=run, agent=agent, event='start',
                                  status='running', targets=['app-marketing-mac', core],
                                  operation='Check the Clean Streets Instagram inbox'))
        return dict(run_id=run, state='resume' if started else 'started', url=INBOX)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('core')
    parser.add_argument('agent', choices=['claude', 'codex'])
    args = parser.parse_args()
    helper = Path.home() / '.codex/skills/mac-memory-maintenance/scripts/ledger.py'
    print(json.dumps(begin(args.core, args.agent, runpy.run_path(str(helper)))))
