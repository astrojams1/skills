import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import Mock

read = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'skills/app-marketing/scripts/public_read.py'))['read_once']


class PublicRead(unittest.TestCase):
    def test_filter_text_form_and_sitemap_locally(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            fetch = Mock(side_effect=lambda url, path: path.write_text('completed'))
            for name, times in [('submit', 2), ('sitemap.xml', 3), ('llms.txt', 2), ('brief', 2)]:
                for n in range(times):
                    path = read(folder, f'https://site.test/{name}#{n}', fetch=fetch)
                    self.assertEqual(path.read_text(), 'completed')
            self.assertEqual(fetch.call_count, 4)
            log = (folder/'public-reads.jsonl').read_text()
            self.assertNotIn('site.test', log)
            self.assertEqual(sum(json.loads(line)['kind']=='reuse' for line in log.splitlines()), 5)
            read(folder, 'https://site.test/brief?day=2', fetch=fetch)
            read(folder, 'https://site.test/brief', refresh=True, fetch=fetch)
            self.assertEqual(fetch.call_count, 6)

    def test_incomplete_or_failed_read_never_replaces_a_good_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            url = 'https://site.test/page'
            with self.assertRaises(ValueError):
                read(folder, url, fetch=lambda url,path: None)
            saved = read(folder, url, fetch=lambda url,path: path.write_text('original'))
            with self.assertRaises(OSError):
                read(folder, url, True, Mock(side_effect=OSError()))
            self.assertEqual(saved.read_text(), 'original')
            for invalid in ['file:///private/example', 'https://user:pass@site.test/']:
                with self.assertRaises(ValueError):
                    read(folder, invalid, fetch=Mock())
