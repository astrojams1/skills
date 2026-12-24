"""Check the remaining weekly times in the growth plan without running the jobs."""
import hashlib
import json
import os
import subprocess
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


def load(repo, issues, refresh):
    def git(*args):
        return subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True,
                              check=True, timeout=15, env=dict(os.environ, GIT_TERMINAL_PROMPT='0')).stdout

    if refresh:
        try:
            git('fetch', '--quiet', '--no-tags', '--no-write-fetch-head', 'origin', 'main')
        except (OSError, subprocess.SubprocessError):
            # Keep testing known cuts. An old plan cannot certify complete coverage.
            issues.append('Growth schedule refresh failed. Check the last fetched plan.')
    return json.loads(git('show', 'refs/remotes/origin/main:okrs.json'))['schedule_targets']


def dispatch(rule, deployed, last, now):
    """Only compare post-deployment starts. Allow the primary its 15-minute head start."""
    zone = ZoneInfo(rule['timezone'])
    hour, minute = map(int, rule['at'].split(':'))
    grace = timedelta(minutes=15)
    if last and last >= deployed:
        started = last.astimezone(zone)
        scheduled = started.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if started.weekday() not in rule['days'] or not scheduled <= started < scheduled + grace:
            return 'unexpected-start'
    local = now.astimezone(zone)
    for back in range(8):
        due = (local - timedelta(days=back)).replace(hour=hour, minute=minute, second=0, microsecond=0)
        if due.weekday() in rule['days'] and deployed <= due and due + grace <= local:
            return 'missing-start' if not last or last < due else None
    return None


def compare(rules, catalog, records, root, online):
    """A pair of matching implementations can both be wrong. Compare each to the decision."""
    if not isinstance(rules, dict) or not {'cs-field-updates', 'cs-field-updates-other'} <= rules.keys():
        raise ValueError('Missing field schedules')
    problems = {}
    prompts = json.loads((root/'native-prompt-updates.json').read_bytes()) if online else {}
    receipts = json.loads((root/'native-deployment-receipts.json').read_bytes()) if online else {}
    for job, rule in rules.items():
        local = [j for j in catalog if j['id'] == job]
        days, clock, zone = sorted(rule['days']), rule['at'], rule['timezone']
        if len(local) != 1:
            problems['codex-fallback-'+job] = 'registration'
        else:
            slots = local[0].get('schedule', [])
            expected = dict(at=clock, days=days, **{'pass': rule['pass']})
            if (local[0].get('timezone') != zone or len(slots) != 1 or
                    dict(slots[0], days=sorted(slots[0].get('days', []))) != expected):
                problems['codex-fallback-'+job] = 'clock'
        if not online:
            continue

        cloud = [r for r in records if r.get('source') == 'Cloud' and r.get('job') == job]
        if len(cloud) != 1:
            # The private catalog can lose its link. Keep a repair target even without the ID.
            problems['codex-fallback-'+job] = 'hosted-registration'
            continue
        r = cloud[0]
        hour, minute = map(int, clock.split(':'))
        dow = ','.join(map(str, sorted((day+1) % 7 for day in days)))
        cron = f'{minute} {hour} * * {dow}'
        full = f'CRON_TZ={zone} {cron}'
        ident = local[0].get('trigger_id') if len(local) == 1 else None
        receipt, saved = receipts.get(ident, {}), prompts.get(ident, {})
        text = saved.get('prompt', '')
        sha = hashlib.sha256(text.encode()).hexdigest()
        if r['state'] != 'active' or r['schedule'] != full:
            problems[r['key']] = 'clock'
        elif (saved.get('job') != job or receipt.get('job') != job or receipt.get('cron') != full
              or f'cron {cron} in {zone}' not in text
              or not sha == saved.get('sha256') == receipt.get('sha256') == r.get('prompt_sha')):
            problems[r['key']] = 'brief-or-receipt'
        else:
            deployed = datetime.fromisoformat(receipt['updatedAt'].replace('Z', '+00:00'))
            last = r.get('last_at')
            fired = datetime.fromisoformat(last.replace('Z', '+00:00')) if last else None
            finding = dispatch(rule, deployed, fired, datetime.now(timezone.utc))
            if finding:
                problems[r['key']] = finding
    return problems
