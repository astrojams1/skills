"""Keep one Claude in Chrome connection for a Mac pass. Run interactively from its private export."""
import atexit
import hashlib
import json
import os
from pathlib import Path
import re
import select
import signal
import subprocess
import sys
import time
from urllib.parse import urlsplit


class Bridge:
    def __init__(self):
        self.process = subprocess.Popen(['claude', '--claude-in-chrome-mcp'], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, bufsize=0)
        self.seq = 0
        atexit.register(self.stop)
        self.rpc('initialize', dict(protocolVersion='2025-06-18', capabilities={},
                                    clientInfo=dict(name='mac-pass', version='1.0')))
        self.rpc('notifications/initialized', {})

    def stop(self):
        if self.process.poll() is None:
            self.process.terminate()
            self.process.wait(timeout=5)

    def rpc(self, method, params):
        self.seq += 1
        msg = dict(jsonrpc='2.0', method=method, params=params)
        if not method.startswith('notifications/'):
            msg['id'] = self.seq
        self.process.stdin.write((json.dumps(msg) + '\n').encode())
        if 'id' not in msg:
            return
        deadline = time.monotonic() + 60
        while select.select([self.process.stdout], [], [], max(0, deadline - time.monotonic()))[0]:
            line = self.process.stdout.readline()
            if not line:
                raise RuntimeError('Chrome connection ended. Check the last action before retrying.')
            reply = json.loads(line)
            if reply.get('id') == self.seq:
                if 'error' in reply:
                    raise RuntimeError('Chrome RPC error. Check the current tab.')
                return reply['result']
        raise TimeoutError('No answer. Check the effect before retrying.')

    def __call__(self, name, **kwargs):
        result = self.rpc('tools/call', dict(name=name, arguments=kwargs))
        if result.get('isError') or re.match(r'^(error:|failed:|permission (still|denied))',
                                              text(result['content']).strip(), re.I):
            raise RuntimeError('Chrome tool failed. Check the current tab and permission.')
        return result['content']


def text(blocks):
    return '\n'.join(b['text'] for b in blocks if b['type'] == 'text')


def tabs(raw, protected=None):
    """Extract tab objects from a bridge reply with a prose header or footer."""
    found = {}
    for match in re.finditer(r'\{', raw):
        try:
            item, _ = json.JSONDecoder().raw_decode(raw[match.start():])
        except ValueError:
            continue
        if type(item.get('tabId')) is int and isinstance(item.get('url'), str):
            found[item['tabId']] = item['url']
            if protected is not None and any(item.get(k) for k in ('pinned', 'isPinned', 'dirty', 'unsaved')):
                protected.add(item['tabId'])
    return found


class Session:
    def __init__(self, call, folder, run_id):
        self._call = call
        self.path = Path(folder) / 'browser.jsonl'
        self.run_id = run_id
        self.owned = {}
        self.created = {}
        self.protected = set()
        self.unsaved = set()
        self.writes = set()
        self.seen = set()
        if self.path.exists():
            self.seen = {json.loads(line)['key'] for line in self.path.read_text().splitlines()}

    def record(self, url, kind):
        key = hashlib.sha256(url.encode()).hexdigest()
        row = dict(run_id=self.run_id, kind=kind, key=key)
        with open(self.path, 'a', opener=lambda p, flags: os.open(p, flags, 0o600)) as f:
            f.write(json.dumps(row) + '\n')
        self.seen.add(key)

    def context(self):
        raw = text(self._call('tabs_context_mcp', createIfEmpty=False))
        if 'No MCP tab groups found' in raw:
            return {}
        current = tabs(raw, self.protected)
        if not current:
            raise RuntimeError('Cannot verify the tab list. Check the bridge.')
        return current

    def blank(self, current):
        if current:
            reply = text(self._call('tabs_create_mcp'))
            after = self.context()
            ids = [i for i in after.keys() - current.keys() if re.search(rf'\b{i}\b', reply)]
        else:
            after = tabs(text(self._call('tabs_context_mcp', createIfEmpty=True)))
            ids = list(after)
        if len(ids) != 1 or after[ids[0]] not in ('about:blank', 'chrome://newtab/', 'chrome://new-tab-page/'):
            raise RuntimeError('Could not identify a new blank tab. No navigation sent.')
        return ids[0]

    def page(self, url, *, recover=False):
        u = urlsplit(url)
        if u.scheme != 'https' or not u.hostname or u.username is not None:
            raise ValueError('Use an HTTPS page without credentials')
        current = self.context()
        tab = self.owned.get(url)
        if tab in self.protected:
            raise RuntimeError('Leave the protected tab alone.')
        if tab is not None and current.get(tab) == url:
            if recover:
                self._navigate(tab, url, 'recovery')
            else:
                self.record(url, 'reuse')
            return tab
        seen = hashlib.sha256(url.encode()).hexdigest() in self.seen
        if seen and not recover:
            self.record(url, 'prevented')
            raise RuntimeError('Already opened. Inspect the original tab or saved result. Use recover=True only for lost or changed state.')
        tab = self.blank(current)
        self.owned[url] = tab
        self.created[tab] = url
        self._navigate(tab, url, 'recovery' if seen else 'open')
        return tab

    def _navigate(self, tab, url, kind):
        # Record before sending. A timeout does not prove Chrome ignored the request.
        self.writes.discard(tab)
        self.record(url, kind)
        self._call('navigate', tabId=tab, url=url)

    def checked(self, tab):
        url = self.context().get(tab)
        if self.owned.get(url) != tab or url is None or tab in self.protected:
            raise RuntimeError('Tab moved or still loading. Inspect context and check the destination.')
        return url

    def follow(self, tab, expected):
        """Rebind a run-owned tab after an in-site click changed its path."""
        old = next((u for u, t in self.owned.items() if t == tab), None)
        if (not old or urlsplit(old).netloc != urlsplit(expected).netloc
                or urlsplit(expected).scheme != 'https' or self.context().get(tab) != expected
                or expected in self.owned):
            raise RuntimeError('Check the owned tab and exact same-site destination.')
        del self.owned[old]
        self.owned[expected] = tab
        self.created[tab] = expected
        self.writes.discard(tab)
        self.record(expected, 'open')

    def verify_save(self, tab):
        url = self.checked(tab)
        if tab not in self.writes:
            self.record(url, 'prevented')
            raise RuntimeError('No new action since the last check. Read the current page.')
        self._navigate(tab, url, 'verify')

    def use(self, tab, tool='read_page', **args):
        if tool not in ('read_page', 'get_page_text', 'find', 'computer', 'form_input', 'javascript_tool'):
            raise ValueError('Use a tool for the current page')
        self.checked(tab)
        if tool == 'form_input' or (tool == 'computer' and args.get('action') in
                                    ('left_click', 'double_click', 'key', 'type')):
            self.writes.add(tab)
        if tool == 'form_input' or (tool == 'computer' and args.get('action') in ('type', 'key')):
            self.unsaved.add(tab)
        return self._call(tool, tabId=tab, **args)

    def saved(self, tab):
        self.checked(tab)
        self.unsaved.discard(tab)

    def keep(self, tab):
        if tab not in self.created:
            raise ValueError('Expected a session tab')
        self.protected.add(tab)

    def close(self):
        """Close by live ID, independently. A close request alone proves nothing."""
        pending = dict(self.created)
        kept, uncertain = set(), set()
        for tab, url in pending.items():
            if tab in self.unsaved or tab in self.protected:
                kept.add(tab)
                continue
            try:
                current = self.context()
                if tab not in current:
                    continue
                if current[tab] != url or tab in self.protected:
                    if current[tab] != url:
                        uncertain.add(tab)
                    self.protected.add(tab)
                    kept.add(tab)
                    continue
                self._call('tabs_close_mcp', tabId=tab)
            except (RuntimeError, OSError, ValueError, KeyError):
                # A timeout can mean it closed. Check before doing anything else.
                uncertain.add(tab)
        if pending:
            try:
                live = self.context()
            except (RuntimeError, OSError, ValueError, KeyError):
                live = pending
                uncertain.update(pending)
            for tab in pending.keys() - live.keys():
                del self.created[tab]
            self.owned = {url: tab for url, tab in self.owned.items() if tab in self.created}
        result = dict(opened=len(pending), closed=len(pending)-len(self.created), kept=len(self.created))
        if self.created:
            result['reason'] = 'review' if self.created.keys() - kept or uncertain & self.created.keys() else 'protected'
        return result


def finish(browser):
    if browser.created:
        print(json.dumps(dict(browser_cleanup=browser.close())), file=sys.stderr)


def stop_session(signum, frame):
    # Normal interpreter exit runs cleanup before terminating the bridge.
    raise SystemExit(128 + signum)


if __name__ == '__main__':
    folder = Path(__file__).resolve().parents[3]
    if folder.parent != Path('/Volumes/ssd/projects/app-marketing/run') or len(sys.argv) != 2:
        sys.exit('Use python3 -i "$R/browser.py" "$RUN_ID" in the private Mac export.')
    browser = Session(Bridge(), folder, sys.argv[1])
    atexit.register(finish, browser)
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, stop_session)
