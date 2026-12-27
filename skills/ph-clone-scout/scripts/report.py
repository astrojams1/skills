"""Format the weekly scout report. Only the Mac's gmail.mjs sends mail."""
import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import subprocess
import tempfile
from email.utils import getaddresses
from html import escape
from pathlib import Path
from urllib.parse import urlencode, urlsplit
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


CATEGORIES = ('fit', 'evidence', 'distinction', 'scope', 'revenue', 'action')
LINK = re.compile(r'\[([^\[\]\n]+)\]\((https://[^\s()<>"\[\]]+)\)')


def inline(value, sources):
    """Render the same words and references in both mail parts."""
    require(isinstance(value, str) and value.strip(), 'Missing report text')
    plain, html, end = [], [], 0
    for match in LINK.finditer(value):
        label, url = match.groups()
        require(urlsplit(url).hostname and not urlsplit(url).username, 'Bad source URL')
        index = sources.setdefault(url, len(sources) + 1)
        plain.append(f'{value[end:match.start()]}{label} [{index}]')
        html.append(escape(value[end:match.start()]) +
                    f'<a style="color:#096860" href="{escape(url)}">{escape(label)}</a>')
        end = match.end()
    plain.append(value[end:])
    html.append(escape(value[end:]))
    text = ''.join(plain)
    require('](' not in text and '://' not in text, 'Use [label](https://...) for each link')
    return text, ''.join(html)


def report(data):
    monday = dt.date.fromisoformat(data['monday'])
    require(monday.weekday() == 0 and data['coverage_ok'] is True, 'Check Monday and research coverage')
    picks, misses = data['picks'], data['near_misses']
    require(isinstance(picks, list) and isinstance(misses, list), 'Expected lists of picks and near-misses')
    rows = picks[:3] + misses[:max(0, 3 - len(picks))]
    decision = data['decision']
    require(decision in (['Build'] if picks else ['Test', 'Pass']), 'Decision does not fit the picks')
    require(rows or decision == 'Pass', 'A test needs a lead')
    sources, seen, plain, html = {}, set(), [], []

    def paragraph(value, style='', title=''):
        body, rich = inline(value, sources)
        plain.append((title + '\n' if title else '') + body)
        head = f'<strong>{escape(title)}</strong><br>' if title else ''
        html.append(f'<p style="margin:0 0 16px;{style}">{head}{rich}</p>')

    def product(row):
        slug, name = row['slug'], row['name']
        require(re.fullmatch(r'[A-Za-z0-9_-]+', slug) and slug.lower() not in seen, 'Bad or repeated slug')
        require(name.strip() and not re.search(r'[\[\]\n]', name), 'Bad launch name')
        seen.add(slug.lower())
        return f'[{name}](https://www.producthunt.com/products/{slug})'

    label = {'Build': 'Build', 'Test': 'Test before building', 'Pass': 'Pass this week'}[decision]
    paragraph(label + ('  ·  ' + product(rows[0]) if rows else ''), 'color:#096860;font-weight:bold')
    paragraph(data['headline'], 'font-size:23px;font-weight:bold;line-height:1.25')
    sections = data['sections']
    require(isinstance(sections, list) and sections, 'Missing decision brief')
    for section in sections:
        require(section['title'].strip(), 'Missing section title')
        paragraph(section['text'], title=section['title'])
    require(any(urlsplit(url).hostname not in ('www.producthunt.com', 'producthunt.com') for url in sources),
            'Cite the evidence behind the lead')
    for i, row in enumerate(rows[1:], 1):
        title = 'Also worth building' if i < len(picks) else 'Pass for now'
        paragraph(f"{product(row)} · {row['note']}", title=title if i == 1 or i == len(picks) else '')
        require(row['note'].strip(), 'Missing verdict')
    if not misses and len(picks) < 3:
        paragraph(data.get('no_close_calls', ''), title='What ruled the rest out')
    plain.append('\n'.join(f'[{i}] {url}' for url, i in sources.items()))
    body = '\n\n'.join(plain)
    require('astrojams1+office' not in body.lower(), 'The office filter would archive this report')
    wrapper = ('<div dir="ltr" style="font:16px/1.48 Arial,Helvetica,sans-serif;color:#162632;'
               'max-width:580px;margin:auto;padding:12px;overflow-wrap:anywhere">')
    return {'to': OWNER, 'subject': subject(monday), 'body': body, 'html': wrapper + ''.join(html) + '</div>'}


def fingerprint(spec):
    return hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()


def check_reviews(data, spec):
    reviews = data.get('reviews', [])
    require(isinstance(reviews, list) and len(reviews) >= 2, 'Need two independent reviews')
    seen = set()
    for review in reviews:
        reviewer = review['reviewer'].strip().casefold()
        require(reviewer and reviewer not in seen, 'Missing or repeated reviewer')
        seen.add(reviewer)
        require(review['digest'] == fingerprint(spec), 'Review is for a different preview')
        scores = review['scores']
        require(set(scores) == set(CATEGORIES) and all(type(n) is int and n in (9, 10) for n in scores.values()),
                'Every reviewer must give each category at least 9/10')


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
        check_reviews(data, spec)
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
    parser.add_argument('mode', choices=['check', 'preview', 'verify', 'deliver'])
    parser.add_argument('file', nargs='?', type=Path)
    args = parser.parse_args()
    if args.mode == 'check':
        check_account(gmail())
        print('Personal Gmail profile and recent Sent sender verified.')
    elif args.mode == 'verify':
        data = json.loads(args.file.read_text())
        spec = report(data)
        check_reviews(data, spec)
        print('Review scores verified for', fingerprint(spec))
    elif args.mode == 'preview':
        spec = report(json.loads(args.file.read_text()))
        print('Review digest:', fingerprint(spec))
        print(spec['subject'], spec['body'], spec['html'], sep='\n\n')
        sender(spec, dry=True)
    else:
        print(json.dumps(deliver(json.loads(args.file.read_text()), gmail(), dt.datetime.now(PACIFIC))))
