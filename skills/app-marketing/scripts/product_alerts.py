"""Show which public products need a Google Alerts review. No browser or writes."""
import json
from pathlib import Path


MAP = Path(__file__).resolve().parents[3] / 'docs/marketing-system.md'
REGISTER = Path('/Volumes/ssd/projects/app-marketing/private/product-alerts.json')


def inventory(root, system_map):
    """Use only the fields that can affect a query, never include private campaign notes."""
    products = {}
    for path in sorted((root / 'marketing/apps').glob('*.json')):
        app = json.loads(path.read_text())
        if app['stage'] == 'live':
            products['profile/' + app['id']] = [app['name'], app.get('appStoreId'), app.get('webUrl')]
    if not products:
        raise ValueError('Missing live profiles. Run from the active app-sites checkout.')
    for site in ('ouro', 'astrojams'):
        catalog = json.loads((root / 'sites' / site / 'src/data/apps.json').read_text())
        home = catalog['site']
        products['publisher/' + site] = [home['name'], home['url']]
        for key, item in home.items():
            if isinstance(item, dict) and item.get('title'):
                products[f'{site}/offer/{key}'] = [item['title'], item.get('url') or item.get('path')]
        if not catalog['apps']:
            raise ValueError(f'Empty {site} catalog')
        for app in catalog['apps']:
            products[site + '/' + app['slug']] = [
                app['fullName'], app.get('appStoreId'), app.get('links', {}).get('website')]
    section = system_map.split('## The businesses\n', 1)[1].split('\n## ', 1)[0]
    businesses = [row.split('|')[1].strip() for row in section.splitlines() if row.startswith('| ')]
    if len(businesses) < 2 or businesses[0] != 'Business':
        raise ValueError('Check the businesses table in the marketing system map.')
    for name in businesses[1:]:
        products['business/' + name] = True
    return products


def changes(previous, current):
    return {key: {'before': previous.get(key), 'now': current.get(key)}
            for key in sorted(previous.keys() | current.keys())
            if previous.get(key) != current.get(key)}


if __name__ == '__main__':
    register = json.loads(REGISTER.read_text()) if REGISTER.exists() else {}
    current = inventory(Path.cwd(), MAP.read_text())
    print(json.dumps({
        'changes': changes(register.get('sources', {}), current),
        'managed': len(register.get('alerts', {})),
        'next_review': register.get('next_review'),
        'mail_checked_through': register.get('mail_checked_through'),
        'pending': register.get('pending', []),
    }, ensure_ascii=False, indent=2))
