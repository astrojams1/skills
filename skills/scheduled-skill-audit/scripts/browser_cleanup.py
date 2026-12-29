"""Look for browser opens in scheduled Mac calls only. Never inspect or close live browser tabs."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from runners import database, key_for

# Match calls, not documentation, tool responses, web search or lists of existing tabs.
OPEN = re.compile(r"""\b(?:createBrowserTab|newTab|newWindow|window\.open)\s*\(|
                      \b(?:make\s+)?new\s+(?:document|tab|window)\s+with\s+properties\b|
                      \bopen\s+(?:-[a-z]+\s+)*-a\s+['"]?(?:Safari|Google\s+Chrome)\b|
                      \bosascript\s+[^\n;]{0,150}(?:safari|chrome)\w*\.scpt\b|
                      --claude-in-chrome-mcp|\bbrowser\.page\(|\bwebbrowser\.open\(""", re.X | re.I)
SHORTCUT = re.compile(r'\b(?:cmd|command|meta)\+[tn]\b', re.I)


def opens(name, args):
    tool = name.rsplit('__', 1)[-1]
    if tool == 'browser_batch':
        return any(opens('browser__'+a.get('name', ''), a.get('input', {})) for a in args.get('actions', []))
    if 'chrome' in name or 'browser' in name:
        return (tool in ('tabs_create', 'tabs_create_mcp', 'navigate', 'open_url')
                or bool(args.get('createIfEmpty')) or bool(args.get('newTab')))
    if tool in ('Bash', 'exec_command', 'exec', 'js'):
        code = args if isinstance(args, str) else args.get('code') or args.get('command') or args.get('cmd', '')
        return bool(OPEN.search(code) or (tool == 'js' and SHORTCUT.search(code)))
    return False


def last_open(path):
    """Read local call records only, returning a timestamp. No page text or URLs in the result."""
    last = None
    with path.open() as stream:
        for line in stream:
            if not any(k in line for k in ('"tool_use"', '"function_call"', '"custom_tool_call"')):
                continue
            row = json.loads(line)
            if row.get('type') == 'assistant':
                blocks = row.get('message', {}).get('content')
                used = isinstance(blocks, list) and any(
                    b.get('type') == 'tool_use' and opens(b['name'], b.get('input', {})) for b in blocks)
            elif row.get('type') == 'response_item':
                call = row.get('payload', {})
                if call.get('type') == 'function_call':
                    if call.get('name', '').rsplit('__', 1)[-1] not in ('exec_command', 'js', 'exec'):
                        continue
                    args = json.loads(call.get('arguments') or '{}')
                elif call.get('type') == 'custom_tool_call':
                    args = call.get('input', '')
                else:
                    continue
                used = opens(call.get('name', ''), args)
            else:
                continue
            if used:
                last = datetime.fromisoformat(row['timestamp'])
    return last


def valid(proof):
    if not isinstance(proof, dict):
        return False
    counts = [proof.get(k) for k in ('opened', 'closed', 'kept')]
    if any(type(n) is not int or n < 0 for n in counts):
        return False
    opened, closed, kept = counts
    return opened == closed + kept and (not kept or proof.get('reason') in
        ('pinned', 'unsaved', 'handoff', 'taken-over', 'mixed-window', 'protected'))


def sessions(since, support, home):
    """Use scheduler-owned session IDs only. Skip live runs and user conversations."""
    for path in (support/'Claude/claude-code-sessions').glob('*/*/local_*.json'):
        if path.stat().st_mtime < since.timestamp():
            continue
        r = json.loads(path.read_bytes())
        sid = r.get('cliSessionId') or ''
        if not r.get('scheduledTaskId') or not re.fullmatch(r'[\w-]+', sid):
            continue
        if not (r.get('completedTurns') or r.get('interruptedAwaitingPerson')):
            continue
        p = next(Path.home().glob('.claude/projects/*/'+sid+'.jsonl'), None)
        if p:
            yield 'mac-'+r['scheduledTaskId'], r['createdAt'], r.get('lastActivityAt') or path.stat().st_mtime*1000, [
                p, *p.with_suffix('').glob('subagents/*.jsonl')]
    with database(home/'sqlite/codex.db') as db, database(home/'state_5.sqlite') as state:
        for ident, thread, start, end in db.execute(
                'SELECT automation_id, thread_id, created_at, updated_at FROM automation_runs '
                "WHERE updated_at>=? AND status NOT IN ('QUEUED','RUNNING','IN_PROGRESS')",
                (since.timestamp()*1000,)):
            row = state.execute('SELECT rollout_path FROM threads WHERE id=?', (thread,)).fetchone()
            if row and Path(row[0]).is_file():
                yield 'codex-'+key_for(ident), start, end, [Path(row[0])]


def missing(runs, checks, since):
    for key, start, end, paths in runs:
        last = max(filter(None, map(last_open, paths)), default=None)
        if last is None or last < since or last.timestamp()*1000 < start:
            continue
        if not any(last <= ts <= datetime.fromtimestamp(end/1000, timezone.utc) for ts in checks.get(key, ())):
            yield key, last.isoformat(), 'browser-cleanup-missing', True
