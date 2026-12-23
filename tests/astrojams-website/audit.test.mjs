import { test } from 'node:test';
import assert from 'node:assert/strict';
import { compare, englishLocalization, parseArgs, pem, primaryConfigs, releasedListing, serviceToken, teamConfigs } from '../../skills/astrojams-website/scripts/audit.mjs';
import { mkdirSync, mkdtempSync, realpathSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';

const catalog = {
  site: { url: 'https://astrojams-apps.vercel.app' },
  developer: { teamId: 'TEAM' },
  apps: [
    { appStoreId: '1', slug: 'newsworthy', name: 'Newsworthy', fullName: 'Newsworthy: Calm News', subtitle: 'World news, rated' },
    { appStoreId: '2', slug: 'rhythm', name: 'Rhythm', fullName: 'Rhythm: Endless Beats', subtitle: 'An endless place to slow down' }
  ],
  excluded: [{ appStoreId: '9', name: 'Old placeholder', reason: 'never released' }]
};
const row = (appStoreId, name, subtitle, released = false) => ({ appStoreId, bundleId: 'b' + appStoreId, name, subtitle, latest: null, released });
const config = (dir, ascAppId, marketingUrl, worktree = false) => ({ dir, config: { storeData: 'store/store.json', ios: { ascAppId } }, listing: { marketingUrl }, worktree });

test('a matching team needs nothing', () => {
  const team = [row('1', 'Newsworthy: Calm News', 'World news, rated', true), row('2', 'Rhythm: Endless Beats', ''), row('9', 'Old placeholder', '')];
  const { actions, rows } = compare(team, catalog, { apps: { 1: {} } }, []);
  assert.deepEqual(actions, []);
  assert.deepEqual(rows.map(r => r.status), ['site: available', 'site: coming soon', 'excluded']);
});

test('new records, renames, unsynced releases and departed apps become actions', () => {
  const team = [row('1', 'Newsworthy: World News', 'World news, rated'), row('2', 'Rhythm: Endless Beats', 'Slow down', true), row('5', 'Data Center: AI Frontier', 'Build a mind.')];
  const { actions } = compare(team, catalog, { apps: {} }, []);
  assert.equal(actions.length, 4);
  assert.match(actions.join('\n'), /Add or exclude Data Center: AI Frontier/);
  assert.match(actions.join('\n'), /name is now "Newsworthy: World News"/);
  assert.match(actions.join('\n'), /subtitle is now "Slow down"/);
  assert.match(actions.join('\n'), /Rhythm is released but the site still says coming soon/);
  const departed = compare([row('2', 'Rhythm: Endless Beats', '')], catalog, { apps: {} }, []).actions;
  assert.match(departed.join('\n'), /Newsworthy \(1\) is in the catalog but not on the App Store Connect team/);
});

test('only an app without a marketing URL of its own is told to use its page here', () => {
  const configs = [config('/code/newsworthy', '1', 'https://newsworthy.example/'), config('/code/rhythm', 2, '')];
  const { followUps, rows } = compare([row('1', 'Newsworthy: Calm News', 'World news, rated')], catalog, { apps: {} }, configs);
  assert.equal(followUps.length, 1);
  assert.match(followUps[0], /Rhythm: set listing\.marketingUrl to https:\/\/astrojams-apps\.vercel\.app\/rhythm\/ in \/code\/rhythm\/store\/store\.json/);
  assert.equal(rows[0].repo, '/code/newsworthy');
});

test('a main checkout wins over its worktrees, so each app is reported once', () => {
  const configs = [config('/code/rhythm-feature', '2', '', true), config('/code/rhythm', '2', ''), config('/code/rhythm-other', '2', '', true)];
  assert.equal(primaryConfigs(configs).get('2').dir, '/code/rhythm');
  assert.equal(compare([], catalog, { apps: {} }, configs).followUps.length, 1);
  assert.equal(primaryConfigs([config('/code/only-worktree', '2', '', true)]).get('2').dir, '/code/only-worktree');
});

test('a nonempty support/privacy URL is reviewed instead of silently treated as a dedicated marketing site', () => {
  for (const field of ['supportUrl', 'privacyPolicyUrl']) {
    const entry = config('/code/rhythm', '2', 'https://support.example/');
    entry.listing[field] = 'https://support.example';
    const result = compare([], catalog, { apps: {} }, [entry]);
    assert.equal(result.followUps.length, 1, field);
    assert.match(result.followUps[0], /support|privacy/i);
    assert.match(result.followUps[0], /https:\/\/astrojams-apps\.vercel\.app\/rhythm\//);
  }
  const withLinks = structuredClone(catalog);
  withLinks.apps[1].links = { support: 'https://support.example/' };
  assert.equal(compare([], withLinks, { apps: {} }, [config('/code/rhythm', '2', 'https://support.example/')]).followUps.length, 1);
  const official = config('/code/rhythm', '2', 'https://astrojams-apps.vercel.app/rhythm/');
  official.listing.supportUrl = 'https://support.example/';
  assert.equal(compare([], catalog, { apps: {} }, [official]).followUps.length, 0);
  const dedicated = config('/code/rhythm', '2', 'https://rhythm.example/');
  dedicated.listing.supportUrl = 'https://rhythm.example/#support';
  assert.equal(compare([], catalog, { apps: {} }, [dedicated]).followUps.length, 0, 'Preserve a genuine product home; a support section is a different target');
  const confirmed = structuredClone(catalog);
  confirmed.apps[1].links = { website: 'https://rhythm.example/', support: 'https://rhythm.example/' };
  assert.equal(compare([], confirmed, { apps: {} }, [dedicated]).followUps.length, 0, 'Explicitly confirmed dual-purpose websites remain valid');
});

test('saved local marketing metadata does not hide a different URL actually held by Apple', () => {
  const entry = config('/code/rhythm', '2', 'https://astrojams-apps.vercel.app/rhythm/');
  const actual = { ...row('2', 'Rhythm: Endless Beats', ''), marketingUrl: 'https://old-support.example/' };
  const before = compare([actual], catalog, { apps: {} }, [entry]);
  assert.equal(before.followUps.length, 1);
  assert.match(before.followUps[0], /Apple.*https:\/\/old-support\.example\//);
  actual.marketingUrl = entry.listing.marketingUrl;
  assert.equal(compare([actual], catalog, { apps: {} }, [entry]).followUps.length, 0);
});

test('discover a linked main checkout outside the scanned code root rather than trust stale worktree metadata', () => {
  const root = mkdtempSync(join(tmpdir(), 'marketing-audit-'));
  try {
    const main = join(root, 'elsewhere', 'main');
    const code = join(root, 'code');
    mkdirSync(main, { recursive: true }); mkdirSync(code);
    const git = (...args) => execFileSync('git', ['-C', main, ...args], { stdio: 'pipe' });
    git('init');
    writeFileSync(join(main, 'app-release.config.json'), JSON.stringify({ ios: { ascAppId: '2', teamId: 'TEAM' }, storeData: 'store.json' }));
    writeFileSync(join(main, 'store.json'), JSON.stringify({ listing: { marketingUrl: 'https://astrojams-apps.vercel.app/rhythm/' } }));
    git('add', '.'); git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test', 'commit', '-m', 'fixture');
    const worktree = join(code, 'feature');
    git('worktree', 'add', '-b', 'fixture-feature', worktree);
    writeFileSync(join(worktree, 'store.json'), JSON.stringify({ listing: { marketingUrl: 'https://stale.example/' } }));
    const actual = primaryConfigs(teamConfigs(code, 'TEAM')).get('2');
    assert.equal(actual.dir, realpathSync(main));
    assert.equal(actual.listing.marketingUrl, 'https://astrojams-apps.vercel.app/rhythm/');
  } finally { rmSync(root, { recursive: true, force: true }); }
});

test('the service-account token comes from the environment or the token file, prefix stripped', () => {
  assert.equal(serviceToken({ OP_KEY: 'OP_KEY=ops_abc' }, () => ''), 'ops_abc');
  assert.equal(serviceToken({}, () => '# token\n\n`OP_KEY=ops_fromFile123`\n'), 'ops_fromFile123');
  assert.throws(() => serviceToken({}, () => 'nothing here'), /No 1Password service-account token/);
});

test('pem restores armor and line breaks', () => {
  const body = 'A'.repeat(100);
  assert.equal(pem(body), '-----BEGIN PRIVATE KEY-----\n' + 'A'.repeat(64) + '\n' + 'A'.repeat(36) + '\n-----END PRIVATE KEY-----\n');
});

test('arguments', () => {
  assert.deepEqual(parseArgs(['--pull', '123', '--out', '/tmp/x', '--json']), { site: '/Volumes/ssd/code/app-sites/sites/astrojams', code: '/Volumes/ssd/code', json: true, pull: '123', out: '/tmp/x' });
  assert.throws(() => parseArgs(['--nope']), /Unknown argument/);
});

test('englishLocalization prefers en-US and never falls back to another language', () => {
  const loc = (id, locale) => ({ id, type: 'appInfoLocalizations', attributes: { locale } });
  assert.equal(englishLocalization([loc('de', 'de-DE'), loc('gb', 'en-GB'), loc('us', 'en-US')], 'appInfoLocalizations').id, 'us');
  assert.equal(englishLocalization([loc('tr', 'tr'), loc('gb', 'en-GB')], 'appInfoLocalizations').id, 'gb');
  assert.equal(englishLocalization([loc('vi', 'vi')], 'appInfoLocalizations'), null);
  assert.equal(englishLocalization(undefined, 'appInfoLocalizations'), null);
});

test('store data comes from the fetched release branch, not a stale checkout', () => {
  const dir = mkdtempSync(join(tmpdir(), 'released-listing-'));
  try {
    const git = (...args) => execFileSync('git', ['-C', dir, '-c', 'user.name=t', '-c', 'user.email=t@example.com', ...args]);
    const save = url => writeFileSync(join(dir, 'store.json'), JSON.stringify({ listing: { marketingUrl: url } }));
    const config = { storeData: 'store.json' };
    git('init', '-q');
    save('https://merged.example/');
    assert.equal(releasedListing(dir, config).marketingUrl, 'https://merged.example/');
    git('add', '.');
    git('commit', '-qm', 'merged');
    git('update-ref', 'refs/remotes/origin/main', 'HEAD');
    git('symbolic-ref', 'refs/remotes/origin/HEAD', 'refs/remotes/origin/main');
    save('https://stale.example/');
    assert.equal(releasedListing(dir, config).marketingUrl, 'https://merged.example/');
    assert.equal(releasedListing(dir, { ...config, releaseBranch: 'main' }).marketingUrl, 'https://merged.example/');
  } finally { rmSync(dir, { recursive: true, force: true }); }
});
