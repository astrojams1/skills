"""Format the weekly scout report. Only the Mac's gmail.mjs sends mail."""
import argparse
import datetime as dt
import fcntl
import json
import os
import re
import subprocess
import tempfile
from email.utils import getaddresses
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

HOME = Path('/Volumes/ssd/projects/ph-clone-scout')
MAIL = Path('/Volumes/ssd/code/vegas-microworks')
NODE = '/opt/homebrew/opt/node@22/bin/node'
OWNER = 'astrojams1@gmail.com'
PACIFIC = ZoneInfo('America/Los_Angeles')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def subject(monday):
    return f'Product Hunt clone picks, week of {monday:%b} {monday.day}'


def report(data):
    monday = dt.date.fromisoformat(data['monday'])
    require(monday.weekday() == 0 and data['coverage_ok'] is True, 'Check Monday and research coverage')
    picks, misses = data['picks'], data['near_misses']
    require(isinstance(picks, list) and isinstance(misses, list), 'Expected lists of picks and near-misses')
    blocks, seen = [], set()
    for label, rows in [('Picks', picks[:3]), ('Near-misses', misses[:max(0, 3 - len(picks))])]:
        if not rows:
            continue
        lines = []
        for row in rows:
            slug = row['slug']
            require(re.fullmatch(r'[A-Za-z0-9_-]+', slug) and slug.lower() not in seen, 'Bad or repeated slug')
            seen.add(slug.lower())
            fields = ['name', 'idea'] + (['blocker', 'test'] if label == 'Near-misses' else [])
            require(all(isinstance(row[k], str) and row[k].strip() for k in fields), 'Incomplete report entry')
            line = f"{row['name']} · {row['idea']}"
            if label == 'Near-misses':
                line += f" {row['blocker']} {row['test']}"
            lines.append(f"{line}\nhttps://www.producthunt.com/products/{slug}")
        blocks.append(label + '\n' + '\n\n'.join(lines))
    if not picks:
        blocks.insert(0, 'No picks this week.')
    if not misses and len(picks) < 3:
        why = data.get('no_close_calls', '').strip()
        require(why, 'Include the strongest near-misses or explain why none came close')
        blocks.append(why)
    body = '\n\n'.join(blocks)
    require('astrojams1+office' not in body.lower(), 'The office filter would archive this report')
    return {'to': OWNER, 'subject': subject(monday), 'body': body}


def gmail():
    # Use the same read-only vault account and items as gmail.mjs. No keys in arguments.
    key = re.search(r'ops_[A-Za-z0-9_-]+', Path('/Volumes/ssd/1password-token.md').read_text())
    require(key, 'Check the Mac credential guide')
    def op(*args):
        return subprocess.check_output(['op', *args], env=dict(os.environ, OP_SERVICE_ACCOUNT_TOKEN=key[0]),
                                       timeout=30, text=True)
    op('whoami')
    def item(name):
        obj = json.loads(op('item', 'get', name, '--vault', 'API Tokens', '--format', 'json'))
        return {f['label'].lower(): f.get('value') for f in obj['fields'] if f.get('label')}
    client = item('YouTube API')
    form = urlencode(dict(client_id=client['client id'], client_secret=client['client secret'],
                          refresh_token=item('Gmail API')['refresh token'], grant_type='refresh_token'))
    with urlopen('https://oauth2.googleapis.com/token', form.encode(), timeout=30) as res:
        token = json.load(res)['access_token']

    def api(path, add_inbox=False):
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        body = b'{"addLabelIds":["INBOX"]}' if add_inbox else None
        req = Request('https://gmail.googleapis.com/gmail/v1/users/me/' + path, body, headers)
        with urlopen(req, timeout=30) as res:
            return json.load(res)
    return api


def metadata(api, mid):
    require(re.fullmatch('[a-f0-9]+', mid), 'Unexpected Gmail message ID')
    msg = api(f'messages/{mid}?format=metadata&metadataHeaders=From&metadataHeaders=To&metadataHeaders=Subject')
    headers = {h['name'].lower(): h['value'] for h in msg['payload']['headers']}
    for field in ('from', 'to'):
        headers[field] = [a.lower() for _, a in getaddresses([headers.get(field, '')])]
    return msg, headers


def check_account(api):
    require(api('profile')['emailAddress'] == OWNER, 'Wrong Gmail account')
    latest = api('messages?labelIds=SENT&maxResults=1')['messages'][0]
    _, headers = metadata(api, latest['id'])
    require(headers['from'] == [OWNER], 'Recent Sent sender does not match the owner')


def exact_report(msg, headers, title):
    return ('SENT' in msg['labelIds'] and headers['from'] == headers['to'] == [OWNER]
            and headers['subject'] == title)


def find_sent(api, monday):
    title = subject(monday)
    # Subjects repeat in later years. Include trashed mail when guarding against a second send.
    start = int(dt.datetime.combine(monday, dt.time(), PACIFIC).timestamp())
    args = {'q': f'from:{OWNER} to:{OWNER} after:{start-1} subject:"{title}"', 'includeSpamTrash': 'true'}
    while True:
        page = api('messages?' + urlencode(args))
        for hit in page.get('messages', []):
            if exact_report(*metadata(api, hit['id']), title):
                return hit['id']
        if not page.get('nextPageToken'):
            return None
        args['pageToken'] = page['nextPageToken']


def ensure_inbox(api, mid, title):
    msg, headers = metadata(api, mid)
    require(exact_report(msg, headers, title), 'Sent copy does not match the weekly report')
    if 'INBOX' not in msg['labelIds']:
        require(not {'TRASH', 'SPAM'}.intersection(msg['labelIds']), 'Check the message folder')
        api(f'messages/{mid}/modify', add_inbox=True)
        msg, headers = metadata(api, mid)
    require(exact_report(msg, headers, title) and 'INBOX' in msg['labelIds'], 'Inbox delivery unconfirmed')
    return msg


def sender(spec, dry):
    with tempfile.NamedTemporaryFile(mode='w', dir=HOME, suffix='.json') as f:
        json.dump(spec, f)
        f.flush()
        args = [NODE, 'scripts/gmail.mjs', 'send', '--file', f.name, '--dry' if dry else '--confirm-not-cold']
        return subprocess.check_output(args, cwd=MAIL, timeout=120)


def deliver(data, api, now):
    spec = report(data)
    monday = now.date() - dt.timedelta(days=now.weekday())
    week = monday.isoformat()
    require(data['monday'] == week and now.weekday() == 6 and monday >= dt.date(2026, 10, 26),
            'Only send this Sunday’s report')
    state_path = HOME / 'state.json'
    with (HOME / '.state.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = json.loads(state_path.read_text())
        check_account(api)
        prior = find_sent(api, monday)
        if week in state['deliveries']:
            return {'week': week, 'duplicate': True, 'sent': False, 'existing_id': prior}
        if prior:
            # A previous process stopped after sending. Recover its Inbox check without a second send.
            ensure_inbox(api, prior, spec['subject'])
            return {'week': week, 'duplicate': True, 'sent': False, 'existing_id': prior, 'inbox': True}
        try:
            receipt = json.loads(sender(spec, dry=False))
        except Exception as error:
            prior = find_sent(api, monday)
            raise RuntimeError(f'Send unconfirmed. Sent lookup found {prior}. Stop and ask the owner.') from error
        mid = receipt['id']
        require(receipt['html'] and receipt['labeled'], 'Verify the sent copy and Claude label. Do not resend.')
        msg = ensure_inbox(api, mid, spec['subject'])
        sent = dt.datetime.fromtimestamp(int(msg['internalDate']) / 1000, dt.timezone.utc).isoformat()
        state['deliveries'][week] = dict(message_id=mid, thread_id=msg['threadId'], sent_at=sent,
                                         from_account=OWNER, to_account=OWNER, verified=True, inbox=True,
                                         picks=min(3, len(data['picks'])), report_type='weekly_scout')
        state.update(last_message_id=mid, last_sent_week=week, last_sent_at=sent)
        with tempfile.NamedTemporaryFile(mode='w', dir=HOME, delete=False) as f:
            json.dump(state, f, indent=2)
            f.write('\n')
        os.replace(f.name, state_path)
        return {'week': week, 'id': mid, 'sent': True, 'inbox': True, 'html': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['check', 'preview', 'deliver'])
    parser.add_argument('file', nargs='?', type=Path)
    args = parser.parse_args()
    if args.mode == 'check':
        check_account(gmail())
        print('Personal Gmail profile and recent Sent sender verified.')
    elif args.mode == 'preview':
        print(sender(report(json.loads(args.file.read_text())), dry=True).decode())
    else:
        print(json.dumps(deliver(json.loads(args.file.read_text()), gmail(), dt.datetime.now(PACIFIC))))
