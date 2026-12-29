"""Offline replay of the Mac pass. Never open a real browser or read history."""
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/app-marketing/scripts'))
from browser import Session, tabs


class FakeChrome:
    def __init__(self):
        self.tabs = {}
        self.next_id = 10000000
        self.loads = []
        self.timeout = False

    def create(self):
        self.next_id += 1
        self.tabs[self.next_id] = 'chrome://newtab/'
        return self.next_id

    def __call__(self, name, **args):
        reply = 'ok'
        if name == 'tabs_context_mcp':
            if args['createIfEmpty'] and not self.tabs:
                self.create()
            reply = 'No MCP tab groups found'
            if self.tabs:
                reply = 'Tab Context: ' + json.dumps([
                    dict(tabId=k, title='Page with "quotes"', url=v) for k,v in self.tabs.items()])
        elif name == 'tabs_create_mcp':
            reply = f'Created tab {self.create()}'
        elif name == 'navigate':
            self.tabs[args['tabId']] = args['url']
            self.loads.append(args['url'])
            if self.timeout:
                raise TimeoutError()
        elif name == 'tabs_close_mcp':
            self.tabs.pop(args['tabId'])
        return [dict(type='text', text=reply)]


class TestBrowser(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.chrome = FakeChrome()
        self.session = Session(self.chrome, self.folder, 'core')
        self.url = 'https://example.org/app?private=redacted'

    def test_two_studio_edits_keep_both_ambiguous_save_checks(self):
        urls = ['https://example.org/video/' + vid + '/edit' for vid in ('a', 'b')]
        for step in ('inspect', 'choose', 'save'):
            for url in urls:
                tab = self.session.page(url)
                self.session.use(tab)
                if step == 'save':
                    self.session.use(tab, 'computer', action='left_click', ref='save')
                    self.session.verify_save(tab)
                    with self.assertRaises(RuntimeError):
                        self.session.verify_save(tab)
        self.assertEqual(Counter(self.chrome.loads), Counter({url: 2 for url in urls}))
        self.session.close()
        self.assertFalse(self.chrome.tabs)
        trace = (self.folder/'browser.jsonl').read_text()
        self.assertNotIn('example.org', trace)
        self.assertEqual(Counter(json.loads(line)['kind'] for line in trace.splitlines()),
                         dict(open=2, reuse=4, verify=2, prevented=2))

    def test_unchanged_campaign_is_one_load_not_five(self):
        for _ in range(5):
            self.session.use(self.session.page(self.url))
        self.assertEqual(self.chrome.loads, [self.url])
        self.assertNotIn('redacted', self.session.path.read_text())

    def test_lost_tab_and_restarted_stage_do_not_silently_reload(self):
        tab = self.session.page(self.url)
        self.chrome.tabs.pop(tab)
        with self.assertRaises(RuntimeError):
            self.session.page(self.url)
        second = Session(self.chrome, self.folder, 'shorts')
        with self.assertRaises(RuntimeError):
            second.page(self.url)
        self.assertEqual(len(self.chrome.loads), 1)
        second.page(self.url, recover=True)
        self.assertEqual(len(self.chrome.loads), 2)
        self.assertIn('recovery', second.path.read_text())

    def test_timeout_does_not_repeat_navigation_or_save(self):
        self.chrome.timeout = True
        with self.assertRaises(TimeoutError):
            self.session.page(self.url)
        tab = self.session.page(self.url)
        self.session.use(tab, 'computer', action='left_click', ref='save')
        with self.assertRaises(TimeoutError):
            self.session.verify_save(tab)
        with self.assertRaises(RuntimeError):
            self.session.verify_save(tab)
        self.assertEqual(len(self.chrome.loads), 2)

    def test_leave_other_and_redirected_tabs_alone(self):
        other = self.chrome.create()
        self.chrome.tabs[other] = self.url
        mine = self.session.page(self.url)
        self.assertNotEqual(mine, other)
        self.chrome.tabs[mine] = 'https://example.org/login'
        with self.assertRaises(RuntimeError):
            self.session.use(mine, 'computer', action='left_click', ref='save')
        with self.assertRaises(RuntimeError):
            self.session.page(self.url)
        self.session.close()
        self.assertEqual(set(self.chrome.tabs), {mine, other})
        self.assertEqual(len(self.chrome.loads), 1)

    def test_in_site_navigation_and_team_change_keep_the_owned_tab(self):
        tab = self.session.page(self.url)
        target = self.url + '&section=reviews'
        self.chrome.tabs[tab] = target
        with self.assertRaises(RuntimeError):
            self.session.follow(tab, 'https://another.example.org/')
        self.session.follow(tab, target)
        self.assertEqual(self.session.page(target), tab)
        self.assertEqual(self.session.page(target, recover=True), tab)
        self.assertEqual(self.chrome.loads, [self.url, target])
        self.assertEqual(len(self.chrome.tabs), 1)

    def test_failed_close_does_not_strand_other_tabs_or_fake_proof(self):
        first = self.session.page(self.url)
        self.session.page(self.url + '2')
        other = self.chrome.create()
        def fail_one(name, **args):
            if name == 'tabs_close_mcp' and args['tabId'] == first:
                raise TimeoutError()
            return self.chrome(name, **args)
        self.session._call = fail_one
        self.assertEqual(self.session.close(), dict(opened=2, closed=1, kept=1, reason='review'))
        self.assertEqual(set(self.chrome.tabs), {other, first})
        self.session._call = self.chrome
        self.assertEqual(self.session.close()['kept'], 0)
        self.assertEqual(set(self.chrome.tabs), {other})

    def test_close_acknowledgement_and_timeout_need_live_readback(self):
        tab = self.session.page(self.url)
        def silent(name, **args):
            if name == 'tabs_close_mcp':
                return [dict(type='text', text='ok')]
            return self.chrome(name, **args)
        self.session._call = silent
        self.assertEqual(self.session.close()['reason'], 'review')
        def lost(name, **args):
            result = self.chrome(name, **args)
            if name == 'tabs_close_mcp':
                raise TimeoutError()
            return result
        self.session._call = lost
        self.assertEqual(self.session.close(), dict(opened=1, closed=1, kept=0))
        self.assertNotIn(tab, self.chrome.tabs)

    def test_failed_navigation_pin_form_handoff_and_change_during_cleanup(self):
        first = self.session.page(self.url)
        moved = self.session.page(self.url + '2')
        form = self.session.page(self.url + '3')
        self.session.use(form, 'form_input', value='draft')
        kept = self.session.page(self.url + '4')
        self.session.keep(kept)
        pin = self.session.page(self.url + '5')
        self.chrome.timeout = True
        with self.assertRaises(TimeoutError):
            self.session.page(self.url + '6')
        def changing(name, **args):
            result = self.chrome(name, **args)
            if name == 'tabs_close_mcp' and args['tabId'] == first:
                self.chrome.tabs[moved] = 'https://example.org/personal'
            if name == 'tabs_context_mcp':
                key = f'"tabId": {pin},'
                result[0]['text'] = result[0]['text'].replace(key, key + ' "pinned": true,')
            return result
        self.session._call = changing
        self.assertEqual(self.session.close()['closed'], 2)
        self.assertEqual(set(self.chrome.tabs), {moved, form, kept, pin})
        self.session.saved(form)
        self.session.close()
        self.assertEqual(set(self.chrome.tabs), {moved, kept, pin})

    def test_no_guessing_on_bad_context_or_foreign_tab(self):
        self.assertEqual(tabs('{"something": 1}'), {})
        with self.assertRaises(RuntimeError):
            self.session.use(self.chrome.create())
        with self.assertRaises(ValueError):
            self.session.page('javascript:bad')
        with self.assertRaises(ValueError):
            self.session.use(1, 'navigate', url=self.url)
        self.assertFalse(self.chrome.loads)


if __name__ == '__main__':
    unittest.main()
