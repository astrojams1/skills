// growth.test.mjs
// The growth loop's decisions come from the channel's own numbers once there are enough of them, formats are judged
// only on mature episodes, and API requests state every policy answer explicitly. No network.

import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { evaluate, reviewShorts, quantile, cutoffs, RULES, downloadDays, downloadVerdict, downloadsBySlug, readMetrics, siteDays, siteVerdict, decommission, knows, FAILED } from '../../skills/youtube-growth/scripts/evaluate.mjs';
import { analyticsQuery, rowsToSnapshots, uploadRequest, unansweredThreads, replyRequest, unscheduleStatus, updatedStatus, updatedSnippet, heldOrPulled, publishNowStatus, publishedNow, commentRequest, sameTags, sarProblem, localizationProblems, localizedVideo, coverAfterProcessing } from '../../skills/youtube-growth/scripts/yt-api.mjs';

const rules = JSON.parse(readFileSync(RULES, 'utf8'));
const NOW = new Date('2026-12-01T00:00:00Z');
const short = (id, format, day, m) => ({ id, app: 'fud', format, status: 'live', postedAt: `2026-11-${String(day).padStart(2, '0')}T00:00:00Z`,
  metrics: [{ at: `2026-11-${String(day + 8).padStart(2, '0')}T00:00:00Z`, ...m }] });

test('quantiles and cut-offs fall back to the rule until the channel has enough Shorts', () => {
  assert.equal(quantile([1, 2, 3, 4, 5], 0.5), 3);
  assert.equal(quantile([], 0.5), null);
  assert.deepEqual(cutoffs([70, 80], rules.hook, 8).basis, 'fallback (low confidence)');
  const channel = cutoffs([50, 60, 62, 65, 70, 72, 80, 90], rules.hook, 8);
  assert.match(channel.basis, /channel/);
  assert.ok(channel.weak > 60 && channel.weak < 65);
});

test('a Short gets hook, retention and reach notes against the channel', () => {
  const registry = { apps: { fud: {} }, episodes: [
    short('a', 'meal', 1, { engagedViews: 100, viewedRate: 50, averageViewPercentage: 120 }),
    short('b', 'meal', 2, { engagedViews: 100 }), short('c', 'meal', 3, { engagedViews: 100 }),
    short('d', 'meal', 4, { engagedViews: 900, viewedRate: 85 }),
  ] };
  const { shorts, actions } = evaluate(registry, rules, { now: NOW });
  const a = shorts.find(s => s.episode === 'a'), d = shorts.find(s => s.episode === 'd');
  assert.ok(a.notes.some(n => n.signal === 'hook' && n.verdict === 'weak'));
  assert.ok(a.notes.some(n => n.signal === 'retention' && n.verdict === 'loops'));
  assert.ok(d.notes.some(n => n.signal === 'reach' && n.verdict === 'outperformer'));
  assert.ok(actions.some(x => x.kind === 'make-next-episode' && x.why.startsWith('d:')));
});

test('formats wait for enough mature episodes, then double down or retire', () => {
  const weak = Array.from({ length: 8 }, (_, i) => short(`w${i}`, 'tour', i + 1, { engagedViews: 50 }));
  const strong = Array.from({ length: 5 }, (_, i) => short(`s${i}`, 'loop', i + 1, { engagedViews: 400 }));
  const young = [short('y0', 'new', 1, { engagedViews: 400 })];
  const { formats } = evaluate({ apps: {}, episodes: [...weak, ...strong, ...young] }, rules, { now: NOW });
  const by = Object.fromEntries(formats.map(f => [f.format, f.decision]));
  assert.equal(by.new, 'wait');
  assert.equal(by.loop, 'double-down');
  assert.equal(by.tour, 'drop');
});

test('legacy Shorts count toward the baseline but get no verdicts; idle apps get a produce action', () => {
  const registry = { apps: { fud: {}, rhythm: {}, old: { active: false } }, episodes: [
    { ...short('l', null, 1, { views: 1000 }), legacy: true }, short('n', 'meal', 2, { engagedViews: 10 })] };
  const { baseline, shorts, actions } = evaluate(registry, rules, { now: NOW });
  assert.equal(baseline, 505);
  assert.deepEqual(shorts.map(s => s.episode), ['n']);
  assert.deepEqual(actions.filter(a => a.kind === 'produce').map(a => a.app), ['fud', 'rhythm'], 'fud idle 29 days, rhythm never; old inactive');
});

test('analytics queries and rows map to registry snapshots', () => {
  const url = new URL(analyticsQuery(['a', 'b'], { end: '2026-11-04' }));
  assert.equal(url.searchParams.get('ids'), 'channel==MINE');
  assert.equal(url.searchParams.get('filters'), 'video==a,b');
  assert.match(url.searchParams.get('metrics'), /engagedViews/);
  const snaps = rowsToSnapshots({ columnHeaders: [{ name: 'video' }, { name: 'views' }, { name: 'engagedViews' }], rows: [['a', 120, 80]] }, '2026-11-07T00:00:00Z');
  assert.deepEqual(snaps, [{ videoId: 'a', snapshot: { at: '2026-11-07T00:00:00Z', source: 'analytics-api', views: 120, engagedViews: 80 } }]);
});

test('uploads go public now, never scheduled, and always state kids and synthetic media', () => {
  const base = { id: 'e', title: 'T', description: 'D', file: '/x.mp4' };
  const request = uploadRequest({ ...base, publishAt: '2026-11-06T01:00:00Z' });
  assert.equal(request.status.privacyStatus, 'public');
  assert.ok(!('publishAt' in request.status), 'a stale publishAt in the registry never schedules');
  assert.equal(request.status.selfDeclaredMadeForKids, false);
  assert.equal(request.status.containsSyntheticMedia, false);
  assert.throws(() => uploadRequest({ id: 'x' }), /no title/);
});

test('publishNowStatus makes a scheduled video public with no publish time and keeps its other settings', () => {
  const status = { privacyStatus: 'private', publishAt: '2026-11-17T01:00:00Z', uploadStatus: 'processed', madeForKids: false,
    selfDeclaredMadeForKids: false, embeddable: true, license: 'youtube', containsSyntheticMedia: false };
  assert.deepEqual(publishNowStatus(status), { privacyStatus: 'public', selfDeclaredMadeForKids: false, embeddable: true, license: 'youtube', containsSyntheticMedia: false });
  const at = '2026-11-12T22:05:41.066Z';
  assert.deepEqual(publishedNow({ id: 'a', status: 'scheduled', publishAt: '2026-11-17T01:00:00Z' }, at),
    { status: 'live', postedAt: at, wasPublishAt: '2026-11-17T01:00:00Z', publishAt: null }, 'the verdict clock starts when it really went public');
});

test('unansweredThreads keeps only viewers\' comments the channel has not answered', () => {
  const comment = (author, text = 'hi') => ({ snippet: { authorChannelId: { value: author }, authorDisplayName: author, textOriginal: text, publishedAt: 't', likeCount: 0 } });
  const threads = [
    { id: 'open', snippet: { topLevelComment: comment('viewer', 'Does it work offline?') }, replies: { comments: [comment('other')] } },
    { id: 'answered', snippet: { topLevelComment: comment('viewer') }, replies: { comments: [comment('owner')] } },
    { id: 'own', snippet: { topLevelComment: comment('owner') } },
  ];
  assert.deepEqual(unansweredThreads(threads, 'owner').map(t => t.id), ['open']);
});

test('replyRequest builds plain short replies and refuses links, blanks and long text', () => {
  assert.deepEqual(replyRequest('p1', '  Yes, it works offline. '), { snippet: { parentId: 'p1', textOriginal: 'Yes, it works offline.' } });
  assert.throws(() => replyRequest('p1', 'See https://example.com'), /no links/);
  assert.throws(() => replyRequest('p1', ' '), /--text/);
  assert.throws(() => replyRequest('p1', 'x'.repeat(301)), /300/);
  assert.throws(() => replyRequest(null, 'hello'), /--parent/);
});

test('unscheduleStatus makes a scheduled video private with no publish time and keeps its other settings', () => {
  const status = { privacyStatus: 'private', publishAt: '2026-11-19T01:00:00Z', uploadStatus: 'processed',
    selfDeclaredMadeForKids: false, embeddable: true, license: 'youtube', publicStatsViewable: true };
  assert.deepEqual(unscheduleStatus(status), { selfDeclaredMadeForKids: false, embeddable: true, license: 'youtube',
    publicStatsViewable: true, privacyStatus: 'private' });
});

test('updatedStatus sets not-for-kids and never sets a publish time, keeping other settings', () => {
  const status = { privacyStatus: 'public', uploadStatus: 'processed', madeForKids: true, selfDeclaredMadeForKids: true, embeddable: true, license: 'youtube' };
  assert.deepEqual(updatedStatus(status, { notForKids: true, publishAt: '2026-11-13T01:00:00Z' }),
    { privacyStatus: 'public', selfDeclaredMadeForKids: false, embeddable: true, license: 'youtube' });
});

const fixture = name => new URL(`./fixtures/${name}`, import.meta.url).pathname;
const metrics = readMetrics(fixture('metrics.jsonl'));
const profiles = JSON.parse(readFileSync(fixture('profiles.json'), 'utf8'));
const AFTER = new Date('2026-11-12T00:00:00Z');
const pub = (id, app, at, views, extra = {}) => ({ id, app, status: 'live', postedAt: at, videoId: id, format: 'f',
  metrics: views === null ? [] : [{ at: '2026-11-11T12:00:00Z', views }], ...extra });

test('download days keep the newest value of each day, never a sum', () => {
  const days = downloadDays(metrics);
  assert.deepEqual(days.fud.days['2026-11-01'], { first: 6, re: 0, sources: { 'App Store search': 1, 'App Store browse': 0, 'Web referrer': 5 } });
  assert.equal(days.fud.through, '2026-11-10');
  assert.ok(!knows(days['space-worms'], '2026-11-11'), 'a day after the covered span is unknown');
  assert.ok(!knows(days['space-worms'], '2026-10-31'), 'a day before the first ongoing row is unknown without a snapshot');
  assert.deepEqual(Object.keys(downloadsBySlug(metrics, profiles)).sort(), ['fud', 'nametag', 'space-worms-2']);
});

test('a day Apple leaves out inside the covered span had no downloads; a snapshot reaches back to the first download', () => {
  const row = (app, source, days, extra = {}) => ({ at: '2026-11-20T13:00:00Z', app, source, days, ...extra });
  const d = downloadDays([
    row('a', 'asc-analytics', { '2026-11-10': { first: 2 }, '2026-11-14': { first: 1 } }, { processedThrough: '2026-11-20' }),
    row('b', 'asc-snapshot', { '2026-10-01': { first: 4 } }),
    row('b', 'asc-analytics', { '2026-11-12': { first: 1 } }, { processedThrough: '2026-11-19' })
  ]);
  assert.equal(d.a.covered, '2026-11-18');
  assert.equal(d.b.covered, '2026-11-17', 'coverage uses this app’s processing date');
  assert.ok(!knows(d.b, '2026-11-18'), 'a newer report for a different app cannot establish zero downloads');
  const stillPending = downloadVerdict(pub('late-report', 'b', '2026-11-16T00:00:00Z'), d.b, rules.downloads,
    { now: new Date('2026-11-19T01:00:00Z'), views: 876 });
  assert.equal(stillPending.label, 'pending');
  assert.match(stillPending.missing, /2026-11-18/);
  assert.ok(knows(d.a, '2026-11-12') && !d.a.days['2026-11-12'], 'a left-out day in the span is known (zero)');
  assert.ok(!knows(d.a, '2026-11-09') && !knows(d.a, '2026-11-19'));
  assert.ok(knows(d.b, '2026-10-05') && !d.b.days['2026-10-05'], 'a snapshot covers the days before the ongoing rows');
  assert.ok(!knows(d.b, '2026-09-30'), 'a day before the first download falls outside the observed baseline');
  assert.equal(d.b.days['2026-10-01'].first, 4);
});

test('a Short is weak, lifted, no-effect, kept on views or pending; never inconclusive', () => {
  const data = downloadsBySlug(metrics, profiles), rule = rules.downloads;
  const lifted = downloadVerdict(pub('a', 'fud', '2026-11-08T01:00:00Z'), data.fud, rule, { now: AFTER, views: 900 });
  assert.equal(lifted.label, 'lifted');
  assert.deepEqual([lifted.window.downloads, lifted.expected, lifted.baseline.perDay], [10, 3, 1], 'web referrer downloads are left out');
  const flat = downloadVerdict(pub('b', 'space-worms-2', '2026-11-08T01:00:00Z'), data['space-worms-2'], rule, { now: AFTER, views: 800 });
  assert.equal(flat.label, 'no-effect');
  const few = downloadVerdict(pub('c', 'fud', '2026-11-08T01:00:00Z'), data.fud, rule, { now: AFTER, views: 120 });
  assert.equal(few.label, 'weak', 'under 500 views is a failure, not inconclusive');
  assert.match(few.why, /too few people/);
  const noViews = downloadVerdict(pub('d', 'fud', '2026-11-08T01:00:00Z'), data.fud, rule, { now: AFTER, views: null });
  assert.deepEqual([noViews.label, noViews.why], ['pending', 'no views read yet']);
  const young = downloadVerdict(pub('e', 'fud', '2026-11-10T01:00:00Z'), data.fud, rule, { now: AFTER, views: 900 });
  assert.equal(young.label, 'pending');
  assert.match(young.why, /not over/);
  const lag = downloadVerdict(pub('f', 'fud', '2026-11-09T01:00:00Z'), data.fud, rule, { now: new Date('2026-11-13T00:00:00Z'), views: 900 });
  assert.equal(lag.label, 'pending', 'Apple\'s lag is waited out');
  assert.match(lag.why, /not in yet for 2026-11-11/);
  const never = downloadVerdict(pub('f', 'fud', '2026-11-09T01:00:00Z'), data.fud, rule, { now: new Date('2026-11-20T00:00:00Z'), views: 900 });
  assert.equal(never.label, 'kept-on-views', 'after the grace days, a Short with 500+ views is judged on views');
  assert.equal(downloadVerdict(pub('g', 'fud', '2026-10-20T01:00:00Z'), data.fud, rule, { now: AFTER, views: 900 }).label, 'kept-on-views');
  assert.match(downloadVerdict(pub('h', 'fud', '2026-11-02T01:00:00Z'), data.fud, rule, { now: AFTER, views: 900 }).why, /unknown for 2026-10-26/);
  assert.equal(downloadVerdict(pub('i', 'rhythm', '2026-11-02T01:00:00Z'), undefined, rule, { now: AFTER, views: 900 }).label, 'kept-on-views');
  const prelaunch = downloadDays([{ at: '2026-11-20T00:00:00Z', app: 'g', source: 'asc-snapshot', days: { '2026-11-10': { first: 2 } } },
    { at: '2026-11-20T00:00:00Z', app: 'g', source: 'asc-analytics', processedThrough: '2026-11-20', days: { '2026-11-11': { first: 1 } } }]).g;
  assert.equal(downloadVerdict(pub('k', 'g', '2026-11-01T01:00:00Z'), prelaunch, rule, { now: AFTER, views: 1300 }).label, 'kept-on-views',
    'a Short before the app\'s first download is judged on views, not on zeros');
  assert.equal(downloadVerdict(pub('l', 'g', '2026-11-10T01:00:00Z'), prelaunch, rule, { now: new Date('2026-11-20T00:00:00Z'), views: 1000 }).label, 'kept-on-views',
    'a launch-day Short has no baseline of sale days');
  assert.equal(downloadVerdict(pub('i', 'rhythm', '2026-11-02T01:00:00Z'), undefined, rule, { now: AFTER, views: 40 }).label, 'weak');
  const all = downloadVerdict(pub('j', 'nametag', '2026-11-05T01:00:00Z'), data.nametag, rule, { now: AFTER, views: 900 });
  assert.match(all.basis, /all first-time/);
  assert.equal(all.label, 'no-effect');
});

test('double-down needs lifted downloads; on views alone it is provisional, and views without downloads iterate', () => {
  const downloads = downloadsBySlug(metrics, profiles);
  const now = new Date('2026-11-30T00:00:00Z');
  const ep = (id, app, format, day, views) => ({ id, app, format, status: 'live', postedAt: `2026-11-${String(day).padStart(2, '0')}T01:00:00Z`,
    metrics: [{ at: `2026-11-${String(day + 7).padStart(2, '0')}T02:00:00Z`, views, engagedViews: views }] });
  const filler = Array.from({ length: 12 }, (_, i) => ep(`q${i}`, 'rhythm', 'quiet', 1 + i, 50));
  const strongNoData = Array.from({ length: 5 }, (_, i) => ep(`s${i}`, 'rhythm', 'loop', 1 + i, 900));
  const strongFlat = Array.from({ length: 5 }, (_, i) => ep(`w${i}`, 'space-worms-2', 'raw', 4 + i % 2, 900));
  const lifted = [ep('l1', 'fud', 'calm', 8, 900), ep('l2', 'fud', 'calm', 8, 600)];
  const result = evaluate({ apps: {}, episodes: [...filler, ...strongNoData, ...strongFlat, ...lifted] }, rules, { now, downloads });
  const by = Object.fromEntries(result.formats.map(f => [f.format, f]));
  assert.equal(by.calm.decision, 'double-down', 'two lifted Shorts double a format down even before five episodes');
  assert.ok(!by.calm.provisional);
  assert.equal(by.loop.decision, 'double-down');
  assert.equal(by.loop.provisional, true);
  assert.equal(by.raw.decision, 'iterate');
  assert.ok(result.actions.some(a => a.kind === 'format-double-down' && a.format === 'loop' && a.provisional));
  assert.ok(result.actions.some(a => a.kind === 'make-next-episode' && /l1: lifted downloads/.test(a.why)));
  assert.ok(result.actions.some(a => a.kind === 'point-to-the-app' && a.app === 'space-worms-2'));
  assert.ok(result.downloads.find(d => d.episode === 'w0').overlaps.includes('w1'));
});

test('a pulled Short does not keep an app off the produce list', () => {
  const registry = { apps: { fud: {} }, episodes: [{ id: 'p', app: 'fud', status: 'pulled', postedAt: '2026-11-28T00:00:00Z' }] };
  assert.deepEqual(evaluate(registry, rules, { now: NOW }).actions.filter(a => a.kind === 'produce').map(a => a.why), ['no live or scheduled Short']);
});

test('an app not on sale gets no produce action, whatever its registry says', () => {
  const registry = { apps: { giraffe: { team: 'T', ascAppId: '1' }, fud: { team: 'T' }, lob: { team: 'T' } }, episodes: [] };
  const profiles = [{ id: 'g', shortsSlug: 'giraffe', stage: 'prelaunch' }, { id: 'fud', stage: 'live' }];
  assert.deepEqual(evaluate(registry, rules, { now: NOW, profiles }).actions.filter(a => a.kind === 'produce').map(a => a.app), ['fud'],
    'giraffe is prelaunch; lob has no profile, so it is unconfirmed');
});

test('heldOrPulled takes an episode off the schedule as held or pulled and keeps its first publish time', () => {
  const now = new Date('2026-11-12T19:00:00Z');
  const scheduled = { id: 'soon', status: 'scheduled', publishAt: '2026-11-13T01:00:00Z' };
  assert.deepEqual(heldOrPulled(scheduled, { hold: true, reason: 'app not on sale', now }),
    { status: 'held', heldAt: '2026-11-12T19:00:00.000Z', wasPublishAt: '2026-11-13T01:00:00Z', wasStatus: 'scheduled', publishAt: null, heldReason: 'app not on sale' });
  const again = heldOrPulled({ ...scheduled, ...heldOrPulled(scheduled, { hold: true, now }) }, { hold: true, now: new Date('2026-11-20T00:00:00Z') });
  assert.deepEqual([again.heldAt, again.wasPublishAt, again.wasStatus], ['2026-11-12T19:00:00.000Z', '2026-11-13T01:00:00Z', 'scheduled']);
  assert.equal(heldOrPulled(scheduled, { now }).status, 'pulled');
});

test('updatedSnippet replaces the description and sends the title, category, tags and languages back', () => {
  const snippet = { title: 'T', categoryId: '28', description: 'old', tags: ['a'], defaultLanguage: 'en', defaultAudioLanguage: 'en',
    publishedAt: 'x', channelId: 'c', thumbnails: {}, localized: {} };
  assert.deepEqual(updatedSnippet(snippet, { description: 'new' }), { title: 'T', categoryId: '28', description: 'new', tags: ['a'], defaultLanguage: 'en', defaultAudioLanguage: 'en' });
  assert.throws(() => updatedSnippet({ description: 'x' }, { description: 'y' }), /title or category/);
});

test('updatedSnippet can replace the title, keep the description, and refuses an empty or over-long title', () => {
  const snippet = { title: 'Old', categoryId: '28', description: 'keep', tags: ['a'] };
  assert.deepEqual(updatedSnippet(snippet, { title: 'New' }), { title: 'New', categoryId: '28', description: 'keep', tags: ['a'] });
  assert.deepEqual(updatedSnippet(snippet, { title: 'New', description: 'd' }), { title: 'New', categoryId: '28', description: 'd', tags: ['a'] });
  assert.throws(() => updatedSnippet(snippet, { title: ' ' }), /1 to 100/);
  assert.throws(() => updatedSnippet(snippet, { title: 'x'.repeat(101) }), /1 to 100/);
});

// Decommissioning (James, 2026-11-12). Fixtures: decommission-metrics.jsonl gives a flat app ("flat"), an app that
// lifts once ("mixed"), and site visits and leads for a business ("vmw").
const dmetrics = readMetrics(fixture('decommission-metrics.jsonl'));
const dprofiles = [{ id: 'flat', stage: 'live' }, { id: 'mixed', stage: 'live' }, { id: 'nodata', stage: 'live' }];
const DNOW = new Date('2026-11-30T00:00:00Z');
const at = day => `2026-11-${String(day).padStart(2, '0')}T01:00:00Z`;
const judgedShort = (id, app, format, day, views = 900) => ({ id, app, format, status: 'live', postedAt: at(day), videoId: id, metrics: [{ at: '2026-11-29T00:00:00Z', views }] });
const dregistry = (episodes, apps = {}) => ({ apps: { flat: { team: 'T', ascAppId: '1' }, mixed: { team: 'T', ascAppId: '2' }, nodata: { team: 'T', ascAppId: '3' }, vmw: { name: 'Vegas Microworks' }, ...apps }, episodes });
const run = (registry, extra = {}) => evaluate(registry, rules, { now: DNOW, downloads: downloadsBySlug(dmetrics, dprofiles), sites: siteDays(dmetrics), profiles: dprofiles, ...extra });

test('every public Short that is weak or had no effect gets a retire-short action; no app is ever retired', () => {
  const result = run(dregistry([judgedShort('f1', 'flat', 'demo', 10), judgedShort('f2', 'flat', 'demo', 14), judgedShort('f3', 'flat', 'demo', 18),
    judgedShort('w1', 'mixed', 'demo2', 6, 40), judgedShort('m2', 'mixed', 'demo2', 14)]));
  assert.deepEqual(result.downloads.map(v => [v.episode, v.label]), [['f1', 'no-effect'], ['f2', 'no-effect'], ['f3', 'no-effect'], ['w1', 'weak'], ['m2', 'lifted']]);
  const retire = result.actions.filter(a => a.kind === 'retire-short');
  assert.deepEqual(retire.map(a => a.episode), ['f1', 'f2', 'f3', 'w1']);
  assert.match(retire[0].run, /^node yt-api\.mjs unschedule --episode f1 --live --reason "Retired \(no-effect\): .+" --confirm$/);
  assert.ok(!result.actions.some(a => a.kind === 'retire-app'));
  assert.equal(result.retired.apps, undefined);
  assert.deepEqual(FAILED, ['weak', 'no-effect']);
  const idle = run(dregistry([judgedShort('f1', 'flat', 'demo', 1)]));
  assert.ok(idle.actions.some(a => a.kind === 'produce' && a.app === 'flat'), 'an app whose Shorts failed still gets new ones');
});

test('a Short a run already retired is not retired again, but still counts against its format', () => {
  const pulled = { ...judgedShort('t3', 'mixed', 'talk', 22), status: 'pulled', pulledReason: 'Retired (no-effect): 15 in 3 days vs 15 expected' };
  const ownerPulled = { ...judgedShort('t4', 'mixed', 'talk', 26), status: 'pulled', pulledReason: 'Owner review: remade' };
  const result = run(dregistry([judgedShort('t1', 'flat', 'talk', 10), judgedShort('t2', 'flat', 'talk', 18), pulled, ownerPulled]));
  assert.deepEqual(result.actions.filter(a => a.kind === 'retire-short').map(a => a.episode), ['t1', 't2']);
  assert.ok(!result.downloads.some(v => v.episode === 't4'), 'a Short the owner pulled is not judged');
  assert.deepEqual(result.retired.formats.map(r => r.format), ['talk']);
});

test('a format with 3 weak or no-effect judgements in a row across apps is retired; a lift or a keep breaks the run', () => {
  const two = run(dregistry([judgedShort('f1', 'flat', 'talk', 10), judgedShort('m1', 'mixed', 'talk', 10), judgedShort('f2', 'flat', 'other', 18)]));
  assert.deepEqual(two.retired.formats, []);
  const three = run(dregistry([judgedShort('f1', 'flat', 'talk', 10), judgedShort('m1', 'mixed', 'talk', 10, 30), judgedShort('m3', 'mixed', 'talk', 18)]));
  assert.deepEqual(three.retired.formats.map(r => r.format), ['talk']);
  assert.match(three.retired.formats[0].why, /weak or had no effect \(f1, m1, m3\)/);
  assert.ok(three.actions.some(a => a.kind === 'retire-format' && a.format === 'talk'));
  const lift = run(dregistry([judgedShort('f1', 'flat', 'talk', 10), judgedShort('m2', 'mixed', 'talk', 14), judgedShort('f3', 'flat', 'talk', 18), judgedShort('f4', 'flat', 'talk', 22)]));
  assert.deepEqual(lift.retired.formats, [], 'the lift on day 14 resets the count');
  const batch = run(dregistry([judgedShort('b1', 'flat', 'talk', 10), judgedShort('b2', 'flat', 'talk', 10), judgedShort('b3', 'flat', 'talk', 11)]));
  assert.deepEqual(batch.retired.formats, [], 'three Shorts public within one 72-hour window are one judgement');
  const returned = evaluate({ ...dregistry([judgedShort('f1', 'flat', 'talk', 10), judgedShort('m1', 'mixed', 'talk', 10), judgedShort('m3', 'mixed', 'talk', 18)]),
    retiredFormats: { talk: { at: '2026-11-19T00:00:00Z', why: 'x', return: { at: '2026-11-20T00:00:00Z', why: 'new hook' } } } }, rules,
    { now: DNOW, downloads: downloadsBySlug(dmetrics, dprofiles), sites: siteDays(dmetrics), profiles: dprofiles });
  assert.deepEqual(returned.retired.formats, [], 'only Shorts public after a recorded return count');
});

test('a format retirement on few expected downloads says too few to tell, with the pooled counts', () => {
  const result = run(dregistry([judgedShort('f1', 'flat', 'talk', 10), judgedShort('f2', 'flat', 'talk', 14), judgedShort('f3', 'flat', 'talk', 18)]));
  const r = result.retired.formats[0];
  assert.ok(Number.isFinite(r.pooled.downloads) && Number.isFinite(r.pooled.expected));
  assert.equal(r.tooFew, r.pooled.expected < rules.decommission.lowPowerExpected);
  const strict = decommission(result.downloads, dregistry([]), { ...rules.decommission, lowPowerExpected: 1e9, windowHours: 72 }, { now: DNOW });
  assert.match(strict.formats[0].why, /too few to tell: \d+ against [\d.]+ expected across the 3 windows/);
  const loose = decommission(result.downloads, dregistry([]), { ...rules.decommission, lowPowerExpected: 0, windowHours: 72 }, { now: DNOW });
  assert.ok(!loose.formats[0].tooFew && !/too few/.test(loose.formats[0].why), 'enough expected downloads: no note');
  assert.deepEqual(decommission([], { apps: {} }, { ...rules.decommission, windowHours: 72 }).formats, []);
});

test('pending verdicts say when they are due and are never retired', () => {
  const result = run(dregistry([judgedShort('n1', 'nodata', 'demo', 28)]));
  assert.equal(result.downloads[0].label, 'pending');
  assert.equal(result.downloads[0].dueAt, '2026-12-01T01:00:00.000Z');
  assert.ok(!result.actions.some(a => a.kind === 'retire-short'));
  const old = run(dregistry([judgedShort('n2', 'nodata', 'demo', 10)]));
  assert.equal(old.downloads[0].label, 'kept-on-views', 'no Apple data at all: judged on views');
});

test('Vegas Microworks Shorts are judged on site visits and leads, and retired the same way', () => {
  const data = siteDays(dmetrics).vmw, rule = rules.downloads;
  assert.equal(siteVerdict(judgedShort('v1', 'vmw', 'tip', 10), data, rule, { now: DNOW, views: 900 }).label, 'no-effect');
  const lead = siteVerdict(judgedShort('v2', 'vmw', 'tip', 22), data, rule, { now: DNOW, views: 900 });
  assert.equal(lead.label, 'lifted');
  assert.equal(lead.basis, 'site leads');
  assert.equal(siteVerdict(judgedShort('v3', 'vmw', 'tip', 10), undefined, rule, { now: DNOW, views: 900 }).label, 'kept-on-views');
  assert.equal(siteVerdict(judgedShort('v3', 'vmw', 'tip', 10), data, rule, { now: DNOW, views: 20 }).label, 'weak');
  const result = run(dregistry([judgedShort('v1', 'vmw', 'tip', 10), judgedShort('v4', 'vmw', 'tip', 14), judgedShort('v5', 'vmw', 'tip', 18)]));
  assert.deepEqual(result.actions.filter(a => a.kind === 'retire-short').map(a => a.episode), ['v1', 'v4', 'v5']);
  assert.deepEqual(result.retired.formats.map(r => r.format), ['tip']);
});

test('commentRequest builds the channel\'s first comment and refuses links, blanks and long text', () => {
  assert.deepEqual(commentRequest('V1', " Search 'Space Worms' on the App Store. "), { snippet: { videoId: 'V1', topLevelComment: { snippet: { textOriginal: "Search 'Space Worms' on the App Store." } } } });
  assert.throws(() => commentRequest('V1', 'Get it https://apps.apple.com/app/id1'), /no links/);
  assert.throws(() => commentRequest('V1', 'www.example.com'), /no links/);
  assert.throws(() => commentRequest('V1', ' '), /--text/);
  assert.throws(() => commentRequest('V1', 'x'.repeat(501)), /500/);
  assert.throws(() => commentRequest(null, 'hi'), /videoId/);
});

test('updatedSnippet replaces tags when given and caps them; tags compare as a set', () => {
  const snippet = { title: 'T', categoryId: '28', description: 'd', tags: ['a'] };
  assert.deepEqual(updatedSnippet(snippet, { tags: ['x', 'y'] }).tags, ['x', 'y']);
  assert.deepEqual(updatedSnippet(snippet, {}).tags, ['a']);
  assert.throws(() => updatedSnippet(snippet, { tags: Array.from({ length: 16 }, (_, i) => `t${i}`) }), /at most 15/);
  assert.ok(sameTags(['Füd', 'fud'], ['fud', 'füd']));
  assert.ok(!sameTags(['a'], ['a', 'b']));
});

test('a re-upload marked sameVideoAs is read and judged once, under the original', () => {
  const registry = { apps: { fud: {} }, episodes: [
    short('a', 'meal', 1, { engagedViews: 100 }), short('b', 'meal', 2, { engagedViews: 100 }),
    { ...short('a2', 'meal', 3, { engagedViews: 100 }), sameVideoAs: 'a' },
  ] };
  const { shorts, downloads } = evaluate(registry, rules, { now: NOW });
  assert.ok(!shorts.some(s => s.episode === 'a2'));
  assert.ok(!downloads.some(v => v.episode === 'a2'));
});

test('review compares first reads, including retired Shorts, without changing actions', () => {
  const base = short('live', 'story', 1, { engagedViews: 999 });
  base.metrics.push({ at: '2026-11-04T00:00:00Z', views: 600, engagedViews: 200, subscribersGained: 1, shares: 0 });
  const retired = { ...base, id: 'retired', status: 'pulled', pulledReason: 'Retired (weak): small audience',
    pulledAt: '2026-11-06T00:00:00Z', metrics: [
      { at: '2026-11-05T00:00:00Z', engagedViews: 55 },
      { at: '2026-11-04T12:00:00Z', views: 25, engagedViews: 0, viewedRate: 0 },
    ] };
  const registry = { episodes: [base, retired, { ...base, id: 'copy', sameVideoAs: 'live' },
    { ...base, id: 'long', kind: 'walkthrough' }, { ...retired, id: 'manual', pulledReason: 'owner' },
    { ...base, id: 'other', app: 'other' }] };
  const result = evaluate(registry, rules, { now: NOW });
  const before = structuredClone(result);
  const review = reviewShorts(registry, result.downloads, rules, NOW, 'fud');
  assert.deepEqual(review.rows.map(r => r.episode), ['live', 'retired']);
  assert.deepEqual(review.summary.engagedViews, { count: 2, median: 100 });
  assert.deepEqual(review.summary.viewedRate, { count: 1, median: 0 });
  assert.equal(review.rows[0].subscribersPer1k, 5);
  assert.equal(review.rows[0].sharesPer1k, 0);
  assert.equal(review.rows[1].subscribersPer1k, null);
  assert.equal(review.rows[1].outcome, 'weak');
  assert.ok(review.rows[1].overlaps.includes('live'));
  assert.deepEqual(result, before);
  assert.ok(!('actions' in review));
});

test('review uses the public time and skips unknown, late, future and private readings', () => {
  const base = { ...short('late', 'demo', 1, {}), publishAt: '2026-11-03T00:00:00Z', metrics: [
    { at: '2026-11-05T23:59:59Z', engagedViews: 1 },
    { at: '2026-11-06T00:00:00Z', views: 100 },
    { at: '2026-11-10T00:00:00Z', engagedViews: 100 },
  ] };
  const registry = { episodes: [base,
    { ...base, id: 'private', status: 'pulled', pulledReason: 'Retired (no-effect)', pulledAt: '2026-11-06T00:00:00Z',
      metrics: [{ at: '2026-11-06T00:00:01Z', engagedViews: 100 }] },
    { ...base, id: 'future', metrics: [{ at: '2026-11-07T00:00:00Z', engagedViews: 42 }] },
    { ...base, id: 'new', publishAt: '2026-11-05T00:00:00Z' },
  ] };
  const now = new Date('2026-11-06T01:00:00Z');
  const report = reviewShorts(registry, evaluate(registry, rules, { now }).downloads, rules, now);
  assert.deepEqual(report.missing, ['late', 'private', 'future']);
  assert.deepEqual(report.summary.engagedViews, { count: 0, median: null });
});

test('upload refuses a file with non-square pixels (YouTube classes it by its display shape)', () => {
  assert.equal(sarProblem('1:1'), null);
  assert.equal(sarProblem('N/A'), null);
  assert.equal(sarProblem('4320:4321'), null);
  assert.match(sarProblem('1994213:30672', 'x.mp4'), /non-square pixels/);
});

test('localize takes translated titles and descriptions only under the default text\'s rules', () => {
  const ok = { es: { title: 'Hanzi Cards: Aprende mandarín | Vocabulario HSK', description: "Busca 'Hanzi Cards: Learn Mandarin' en el App Store.\nhttps://apps.apple.com/app/id1" } };
  const rules = { appName: 'Hanzi Cards', searchPhrase: 'Hanzi Cards: Learn Mandarin' };
  assert.deepEqual(localizationProblems(ok, rules), []);
  assert.match(localizationProblems({}, rules)[0], /No languages/);
  assert.match(localizationProblems({ en: ok.es }, rules)[0], /default language/);
  assert.match(localizationProblems({ 'Spanish!': ok.es }, rules)[0], /language code/);
  assert.match(localizationProblems({ es: { ...ok.es, title: 'Aprende mandarín con tarjetas y cuentos: Hanzi Cards' } }, rules)[0], /first 40/);
  assert.match(localizationProblems({ es: { ...ok.es, title: 'x'.repeat(101) } }, rules)[0], /1 to 100/);
  assert.match(localizationProblems({ es: { ...ok.es, description: 'Aprende mandarín.\nBusca Hanzi Cards: Learn Mandarin' } }, rules)[0], /first line/);
  assert.match(localizationProblems({ es: { ...ok.es, description: ok.es.description + ' <b>' } }, rules)[0], /refuses/);
  assert.match(localizationProblems({ es: { ...ok.es, description: "Busca 'Hanzi Cards: Learn Mandarin'\n" + 'é'.repeat(2600) } }, rules)[0], /5,000 bytes/);
});

test('localizedVideo sends the snippet back whole, sets a default language and merges languages', () => {
  const video = { id: 'V1', snippet: { title: 'T', categoryId: '28', description: 'd', tags: ['a'], channelId: 'C', publishedAt: 'x' }, localizations: { fr: { title: 'F', description: 'f' } } };
  const body = localizedVideo(video, { es: { title: 'E', description: 'e' } });
  assert.equal(body.id, 'V1');
  assert.equal(body.snippet.defaultLanguage, 'en');
  assert.equal(body.snippet.channelId, undefined);
  assert.deepEqual(body.snippet.tags, ['a']);
  assert.deepEqual(Object.keys(body.localizations).sort(), ['es', 'fr']);
  assert.equal(localizedVideo({ ...video, snippet: { ...video.snippet, defaultLanguage: 'en-US' } }, {}).snippet.defaultLanguage, 'en-US');
});

test('upload sets the cover again once the video has been processed', async () => {
  const states = ['uploaded', 'uploaded', 'processed'];
  let reads = 0, sets = 0, waits = 0;
  const done = await coverAfterProcessing({ status: async () => states[reads++], setCover: async () => { sets += 1; return { ok: true, status: 200 }; }, wait: async () => { waits += 1; } });
  assert.deepEqual(done, { set: true, uploadStatus: 'processed', afterProcessing: true });
  assert.equal(sets, 1, 'the cover is set once, and only after processing');
  assert.equal(reads, 3);
  assert.equal(waits, 2);
});

test('upload says the cover must be set again when processing does not finish or the cover is refused', async () => {
  let sets = 0;
  const slow = await coverAfterProcessing({ status: async () => 'uploaded', setCover: async () => { sets += 1; return { ok: true }; }, wait: async () => {}, tries: 3, everyMs: 5000 });
  assert.equal(slow.set, false);
  assert.equal(sets, 0, 'no second set while the video is still processing');
  assert.match(slow.next, /still processing after 15 s.*yt-api\.mjs thumbnail/);
  const refused = await coverAfterProcessing({ status: async () => 'processed', setCover: async () => ({ ok: false, status: 403 }), wait: async () => {} });
  assert.equal(refused.set, false);
  assert.match(refused.next, /refused after processing \(403\).*yt-api\.mjs thumbnail/);
  const failed = await coverAfterProcessing({ status: async () => 'failed', setCover: async () => { sets += 1; return { ok: true }; }, wait: async () => {} });
  assert.deepEqual([failed.set, failed.uploadStatus, sets], [false, 'failed', 0]);
  const flaky = await coverAfterProcessing({ status: async () => { throw new Error('network'); }, setCover: async () => ({ ok: true }), wait: async () => {}, tries: 2 });
  assert.equal(flaky.set, false, 'a failed read never throws: the video is already public');
});

test('upload reads the selected worktree profile before any upload or credential read', t => {
  const dir = mkdtempSync(join(tmpdir(), 'yt-worktree-profile-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const profiles = join(dir, 'profiles');
  mkdirSync(profiles);
  const app = 'worktree-fixture';
  const profile = { id: app, name: 'Fixture Gold', stage: 'live', searchPhrase: { phrase: 'Fixture Gold', rank: 1 } };
  writeFileSync(join(profiles, app + '.json'), JSON.stringify(profile));
  const episode = { id: 'worktree-episode', app, status: 'rendered', title: 'Fixture Gold opens', searchPhrase: 'Fixture',
    description: 'Fixture on the App Store.' };
  const registry = join(dir, 'registry.json');
  writeFileSync(registry, JSON.stringify({ apps: { [app]: { name: 'Fixture Gold', team: 'test' } }, episodes: [episode] }));
  const cli = fileURLToPath(new URL('../../skills/youtube-growth/scripts/yt-api.mjs', import.meta.url));
  const result = spawnSync(process.execPath, [cli, 'upload', '--episode', episode.id, '--profiles', profiles, '--registry', registry], { encoding: 'utf8' });
  assert.equal(result.status, 1);
  assert.match(result.stderr, /Fixture Gold/);
});
