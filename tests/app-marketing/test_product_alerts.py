import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'skills/app-marketing/scripts'))
from product_alerts import MAP, changes, inventory


class ProductAlerts(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.profile = self.root / 'marketing/apps/demo.json'
        self.profile.parent.mkdir(parents=True)
        self.profile.write_text('{"id":"demo","name":"Demo","stage":"live"}')
        for site in ('astrojams', 'ouro'):
            catalog = self.root / 'sites' / site / 'src/data/apps.json'
            catalog.parent.mkdir(parents=True)
            catalog.write_text(json.dumps({
                'site': {'name': site, 'url': 'https://example.org'},
                'apps': [{'slug': 'sample', 'fullName': 'Sample', 'appStoreId': '123'}],
                'excluded': [{'slug': 'old'}]}))
        self.text = MAP.read_text()
        self.before = inventory(self.root, self.text)

    def test_quiet_when_campaign_fields_or_inactive_profiles_change(self):
        self.profile.with_name('draft.json').write_text('{"stage":"not-marketed"}')
        self.profile.write_text('{"id":"demo","name":"Demo","stage":"live","goal":"new"}')
        self.assertEqual(changes(self.before, inventory(self.root, self.text)), {})
        self.assertIn('ouro/sample', self.before)
        self.assertNotIn('ouro/old', self.before)

    def test_new_business_rename_and_launch(self):
        self.profile.write_text('{"id":"demo","name":"Renamed","stage":"live"}')
        self.profile.with_name('new.json').write_text('{"id":"new","name":"New","stage":"live"}')
        text = self.text
        index = text.index('\n| ', text.index('| Business | Audience'))
        current = inventory(self.root, text[:index] + '\n| New service | Details |' + text[index:])
        self.assertEqual(set(changes(self.before, current)),
                         {'profile/demo', 'profile/new', 'business/New service'})

    def test_incomplete_source_is_not_a_removal(self):
        (self.root / 'sites/ouro/src/data/apps.json').unlink()
        with self.assertRaises(FileNotFoundError):
            inventory(self.root, self.text)


if __name__ == '__main__':
    unittest.main()
