"""Request the private, read-only scorecard if the hourly start is missing."""
from datetime import datetime, timezone
import json
import subprocess

REPO = 'astrojams1/app-sites'
FILE = 'choice-report.yml'
API = f'repos/{REPO}/actions/workflows/{FILE}'


def gh(*args):
    return subprocess.run(['gh', *args], check=True, capture_output=True,
                          text=True, timeout=20).stdout.strip()


def check(install, now, run=gh):
    """One attempt per UTC hour, even if a dispatch has an ambiguous response."""
    now = now.astimezone(timezone.utc)
    if (install / 'PAUSED').exists() or not json.loads((install / 'catalog.json').read_text())['jobs']:
        return 'maintenance'
    if now.minute < 17:
        return 'not due'
    status = json.loads(run('api', API))
    if status['state'] != 'active':
        return 'workflow disabled'
    rows = json.loads(run('api', API + '/runs?branch=main&per_page=10'))['workflow_runs']
    if not rows:
        return 'no prior run to verify'
    latest = max(rows, key=lambda r: r['created_at'])
    if any(r['status'] != 'completed' for r in rows):
        return 'in progress'
    if latest['conclusion'] != 'success':
        return 'inspect last run'
    start = datetime.fromisoformat(latest['created_at'].replace('Z', '+00:00'))
    if start >= now.replace(minute=0, second=0, microsecond=0):
        return 'current'
    marker = install / 'worker-runtime' / now.strftime('choice-%Y%m%dT%H.request')
    try:
        marker.touch(mode=0o600, exist_ok=False)
    except FileExistsError:
        return 'verify prior request'
    # No arbitrary workflow, branch or inputs. Never replay an unanswered request.
    run('workflow', 'run', FILE, '--repo', REPO, '--ref', 'main')
    return 'requested'
