"""Both weekly readers require evidence from the work, separate from the audit trail."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path


def document(root, ref, task, kind, since):
    path = (root / ref['file']).resolve()
    if root not in path.parents or not path.is_file() or path.suffix != '.json':
        raise ValueError('Keep private proof under this run')
    body = path.read_bytes()
    if sha256(body).hexdigest() != ref['sha256']:
        raise ValueError('Changed proof')
    data = json.loads(body)
    if data['task'] != task or data['kind'] != kind:
        raise ValueError('Wrong task or source')
    if not since <= datetime.fromisoformat(data['checked_at'].replace('Z', '+00:00')) <= datetime.now(timezone.utc):
        raise ValueError('Review outside this audit')
    return data


def text_fields(obj, names):
    for name in names:
        if not isinstance(obj.get(name), str) or not obj[name].strip():
            raise ValueError('Missing ' + name)


def validate(row, root, key, since):
    review = row['work_review']
    text_fields(review, ['owner', 'comparison', 'reason', 'next'])
    if review['decision'] not in ('keep', 'fix', 'watch', 'blocked'):
        raise ValueError('Missing disposition')
    source = document(root, review['history'], key, 'history', since)
    outcome = document(root, review['outcome'], key, 'outcome', since)
    text_fields(source, ['source', 'window', 'observation'])
    text_fields(outcome, ['test', 'expected', 'actual', 'reader'])
    if source['basis'] not in ('job-ledger', 'run-log', 'no-run', 'unavailable'):
        raise ValueError('Unrecognized history')
    if source['basis'] in ('no-run', 'unavailable'):
        text_fields(source, ['gap'])
        if review['decision'] not in ('blocked', 'watch'):
            raise ValueError('No evidence of real success')
    else:
        text_fields(source, ['record'])
        if source['record'] in row.get('runs', []):
            raise ValueError('Audit cannot be its own source')
    if source['basis'] == 'unavailable' and review['decision'] != 'blocked':
        raise ValueError('Report the unavailable source')
    if review['decision'] == 'fix' or row.get('changed'):
        text_fields(outcome, ['before', 'change', 'after'])
        if outcome['before'] == outcome['after']:
            raise ValueError('Missing comparison')
        if not row.get('changed'):
            raise ValueError('Rerun changed work')
    if review['decision'] == 'blocked' and row.get('mode') != 'blocked':
        raise ValueError('Report the block')


def problems(jobs, notes, root, before):
    root = Path(root).resolve()
    since = datetime.fromisoformat(before['at'].replace('Z', '+00:00'))
    required = {r['key'] for r in jobs}
    seen = set()
    for row in notes:
        key = row['key']
        if key not in required or key in seen:
            yield key + ' unexpected or duplicate work review'
            continue
        seen.add(key)
        try:
            validate(row, root, key, since)
        except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
            yield key + ' invalid work review ' + str(exc)[:110]
    for key in sorted(required - seen):
        yield key + ' missing work review'
