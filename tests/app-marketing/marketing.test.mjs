import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lifetimeDownloads, snapshotHistory, historySummary, territoryShare, hnStories, hnAccountStories, hnDeadRun, hnSubmitLink, hnTitleProblems, hnVerdict, processedThrough, downloadRows, discoveryRows, referrerRows, newestPerDay, mergedDays, reportValues, downloadsMismatch, eventProblems, endProblems, itemState, leftOpenProblems, latest, parseLines, profileProblems, rank, renderBoard, shortsResults, guideResults, storeResults, killVerdict, lifted, showHnFile, runnerOf, approachResults, coverageResults, pitchSnapshot, latestPitches, queueProof, youtubeSnapshots, experimentState, experimentItems, ideaProblems, ownerOptions, learnApp, channelOf, productOf, visitTotals, visitSnapshot, latestVisits, excludedVisitProblems, experimentPages, experimentVisits } from '../../skills/app-marketing/scripts/marketing.mjs';
import { readFileSync } from 'node:fs';

const DAY = 86400000;
const NOW = Date.parse('2026-11-05T12:00:00Z');
const ago = days => new Date(NOW - days * DAY).toISOString();
const event = extra => ({ v: 1, ts: ago(0), run_id: 'r', skill: 'app-marketing', agent: 'test', event: 'action', status: 'ok', ...extra });
const item = extra => ({ id: 'a', title: 'A', channel: 'web', runner: 'cloud', impact: 3, effort: 1, ...extra });
const profile = extra => ({ id: 'x', name: 'X', stage: 'live', goal: 'g', audience: 'a', positioning: 'p', searchPhrase: { phrase: 'X app', rank: 1, checked: '2026-11-12' }, backlog: [item()], ...extra });

test('a good event passes and a bad one names every problem', () => {
  assert.deepEqual(eventProblems(event()), []);
  const problems = eventProblems({ v: 2, event: 'nope', status: 'nope', ts: 'nope' });
  assert.ok(problems.includes('v must be 1') && problems.includes('unknown event nope') && problems.includes('ts is not a date'));
  assert.ok(problems.some(p => p === 'missing run_id'));
});

test('secrets and oversized events are refused', () => {
  assert.ok(eventProblems(event({ evidence: '-----BEGIN PRIVATE KEY-----' })).some(p => p.includes('secret')));
  assert.ok(eventProblems(event({ evidence: 'ops_' + 'a'.repeat(40) })).some(p => p.includes('secret')));
  assert.ok(eventProblems(event({ evidence: 'x'.repeat(17000) })).some(p => p.includes('16 KiB')));
});

test('profiles need their fields, valid scores and unique ids', () => {
  assert.deepEqual(profileProblems(profile()), []);
  assert.ok(profileProblems(profile({ stage: 'soon' }))[0].includes('unknown stage'));
  assert.ok(profileProblems(profile({ backlog: [item(), item()] }))[0].includes('duplicate'));
  assert.ok(profileProblems(profile({ backlog: [item({ impact: 9 })] }))[0].includes('1 to 5'));
});

test('item state comes from the newest event', () => {
  const i = item();
  assert.equal(itemState(i, [], 'x', NOW).state, 'open');
  assert.equal(itemState(i, [event({ app: 'x', item: 'a' })], 'x', NOW).state, 'done');
  assert.equal(itemState(i, [event({ app: 'y', item: 'a' })], 'x', NOW).state, 'open');
  assert.equal(itemState(i, [event({ app: 'x', item: 'a', status: 'running' })], 'x', NOW).state, 'open');
  assert.equal(itemState(i, [event({ app: 'x', item: 'a', status: 'skipped', dropped: true })], 'x', NOW).state, 'dropped');
});

test('a finding that mentions an item does not finish it', () => {
  const passedOver = event({ event: 'finding', app: 'x', item: 'a', operation: 'Passed over: budget spent' });
  assert.equal(itemState(item(), [passedOver], 'x', NOW).state, 'open');
  assert.equal(itemState(item(), [event({ app: 'x', item: 'a', ts: ago(1) }), passedOver], 'x', NOW).state, 'done');
});

test('a blocked item parks and then comes back by itself, so nothing waits on a person', () => {
  const blocked = event({ app: 'x', item: 'a', status: 'deferred', ts: ago(1) });
  assert.equal(itemState(item(), [blocked], 'x', NOW).state, 'parked');
  assert.equal(itemState(item(), [{ ...blocked, ts: ago(4) }], 'x', NOW).state, 'open');
  assert.equal(itemState(item(), [{ ...blocked, retry_after: ago(0.5) }], 'x', NOW).state, 'open');
});

test('recurring work rests and returns', () => {
  const i = item({ repeat_days: 7 });
  assert.equal(itemState(i, [event({ app: 'x', item: 'a', ts: ago(2) })], 'x', NOW).state, 'resting');
  assert.equal(itemState(i, [event({ app: 'x', item: 'a', ts: ago(8) })], 'x', NOW).state, 'open');
});

test('daily work comes back on the next daily run, even one that starts a little early', () => {
  const i = item({ repeat_days: 1 });
  assert.equal(itemState(i, [event({ app: 'x', item: 'a', ts: ago(0.98) })], 'x', NOW).state, 'open');
  assert.equal(itemState(i, [event({ app: 'x', item: 'a', ts: ago(0.2) })], 'x', NOW).state, 'resting');
});

test('a repeat shorter than a day still rests right after it is done', () => {
  const i = item({ repeat_days: 0.5 });
  assert.equal(itemState(i, [event({ app: 'x', item: 'a', ts: ago(0) })], 'x', NOW).state, 'resting');
  assert.equal(itemState(i, [event({ app: 'x', item: 'a', ts: ago(0.5) })], 'x', NOW).state, 'open');
});

test('a rest longer than a day must say why', () => {
  assert.deepEqual(profileProblems(profile({ backlog: [item({ repeat_days: 1 })] })), []);
  assert.ok(profileProblems(profile({ backlog: [item({ repeat_days: 7 })] }))[0].includes('pace_reason'));
  assert.deepEqual(profileProblems(profile({ backlog: [item({ repeat_days: 7, pace_reason: 'Shorts: the Mac pass makes every due Short' })] })), []);
});

test('an item with a start date stays off the list until that Pacific day, and must say why', () => {
  const p = profile({ backlog: [item({ id: 'later', not_before: '2026-12-28', pace_reason: 'the search image is read that day' })] });
  const ids = at => rank([p], [], { runner: item().runner, now: Date.parse(at) }).map(i => i.id);
  assert.deepEqual(ids('2026-12-28T07:59:00Z').filter(i => i === 'later'), []);
  assert.deepEqual(ids('2026-12-28T08:01:00Z').filter(i => i === 'later'), ['later']);
  assert.deepEqual(profileProblems(p), []);
  assert.ok(profileProblems(profile({ backlog: [item({ not_before: '2026-12-28' })] }))[0].includes('pace_reason'));
  assert.ok(profileProblems(profile({ backlog: [item({ not_before: 'soon', pace_reason: 'x' })] }))[0].includes('YYYY-MM-DD'));
});

test('rank filters by runner, stage and prerequisites, and favours the best ratio', () => {
  const p = profile({ backlog: [
    item({ id: 'big', impact: 5, effort: 1 }), item({ id: 'small', impact: 1, effort: 5 }),
    item({ id: 'mac', runner: 'mac' }), item({ id: 'before-launch', requires: 'prelaunch' }), item({ id: 'second', after: ['big'] })
  ] });
  const ids = rank([p], [], { runner: 'cloud', now: NOW }).filter(i => i.channel !== 'invent').map(i => i.id);
  assert.deepEqual(ids, ['big', 'discover', 'small']);
  assert.deepEqual(rank([{ ...p, stage: 'prelaunch' }], [], { runner: 'cloud', now: NOW }), [], 'a product not live gets nothing');
  for (const stage of ['hold', 'unfinished', 'not-marketed']) {
    assert.deepEqual(rank([{ ...p, stage }], [], { runner: 'cloud', now: NOW }), [], stage);
    assert.deepEqual(rank([{ ...p, stage }], [], { runner: 'mac', now: NOW }), [], stage);
    assert.deepEqual(profileProblems({ ...p, stage }).filter(x => /stage/.test(x)), [], `${stage} is a known stage`);
  }
  const done = [event({ app: 'x', item: 'big' })];
  assert.ok(rank([p], done, { runner: 'cloud', now: NOW }).some(i => i.id === 'second'));
});

test('an idle app outranks one just worked on', () => {
  const a = profile({ id: 'a' }), b = profile({ id: 'b', backlog: [item({ id: 'b1' }), item({ id: 'b2' })] });
  const events = [event({ app: 'b', item: 'b1', ts: ago(0) })];
  assert.equal(rank([a, b], events, { runner: 'cloud', now: NOW })[0].app, 'a');
});

test('Apple downloads reports total first-time downloads by day and source', () => {
  const tsv = ['Date\tApp Name\tDownload Type\tSource Type\tCounts', '2026-11-03\tS\tFirst-time download\tApp Store search\t3', '2026-11-03\tS\tFirst-time download\tWeb referrer\t2', '2026-11-03\tS\tRedownload\tApp Store search\t4', '2026-11-04\tS\tAuto-update\tUnavailable\t9'].join('\n');
  const out = downloadRows(tsv);
  assert.deepEqual(out.days['2026-11-03'], { first: 5, re: 4, sources: { 'App Store search': 3, 'Web referrer': 2 } });
  assert.deepEqual(out.days['2026-11-04'], { first: 0, re: 0 });
  assert.deepEqual(out.sources, { 'App Store search': 3, 'Web referrer': 2 });
});

test('first-time downloads and impressions are kept by territory when Apple names one', () => {
  const tsv = ['Date\tApp Name\tDownload Type\tSource Type\tTerritory\tCounts', '2026-11-12\tH\tFirst-time download\tApp Store search\tID\t2', '2026-11-12\tH\tFirst-time download\tApp Store search\tUS\t1',
    '2026-11-12\tH\tRedownload\tApp Store search\tUS\t4', '2026-11-13\tH\tFirst-time download\tApp Store browse\tIL\t2', '2026-11-13\tH\tFirst-time download\tApp Store browse\tID\t1'].join('\n');
  const out = downloadRows(tsv);
  assert.deepEqual(out.days['2026-11-12'].territories, { ID: 2, US: 1 }, 'redownloads are not counted by territory');
  assert.deepEqual(reportValues('asc-analytics', out.days).territories, { ID: 3, US: 1, IL: 2 });
  assert.deepEqual(territoryShare(out.days, '2026-11-12', '2026-11-13'), { named: 6, home: 1, abroad: 5, byTerritory: { ID: 3, IL: 2 } });
  assert.deepEqual(territoryShare(out.days, '2026-11-13', '2026-11-13'), { named: 3, home: 0, abroad: 3, byTerritory: { IL: 2, ID: 1 } });
  assert.equal('territories' in reportValues('asc-analytics', { '2026-11-01': { first: 2, re: 0 } }), false, 'older lines without a territory add no key');
  const seen = ['Date\tEvent\tPage Type\tSource Type\tTerritory\tCounts\tUnique Counts', '2026-11-12\tImpression\tNo page\tApp Store search\tVN\t8\t8', '2026-11-12\tPage view\tProduct page\tApp Store search\tVN\t3\t3'].join('\n');
  assert.deepEqual(reportValues('asc-discovery', discoveryRows(seen).days).impressionTerritories, { VN: 8 });
});

test('a report without the expected columns is an error, not a zero', () => {
  assert.throws(() => downloadRows('a\tb\n1\t2'), /no Date or Counts/);
});

test('latest keeps the newest value of each metric', () => {
  const metrics = [{ app: 'x', values: { a: 1, b: 1 } }, { app: 'x', values: { b: 2 } }, { app: 'y', values: { a: 9 } }];
  assert.deepEqual(latest(metrics, 'x'), { a: 1, b: 2 });
});

test('parseLines reports unreadable lines instead of dropping them silently', () => {
  const { records, problems } = parseLines('{"a":1}\nnope\n');
  assert.equal(records.length, 1);
  assert.deepEqual(problems, ['ledger line 2 is not JSON']);
});

test('the board says "not yet read" rather than inventing a zero', () => {
  const board = renderBoard([profile()], [event({ app: 'x', item: 'a', operation: 'did | it', channel: 'web' })], []);
  assert.ok(board.includes('not yet read'));
  assert.ok(board.includes('did / it'));
});

test('processedThrough tracks report instances, not the days inside them', () => {
  const metrics = [
    { app: 'a', source: 'asc-analytics', throughDay: '2026-11-04' },
    { app: 'a', source: 'asc-analytics', throughDay: '2026-11-05', processedThrough: '2026-11-07' },
    { app: 'a', source: 'itunes-lookup', processedThrough: '2026-12-01' },
    { app: 'b', source: 'asc-analytics', throughDay: '2026-11-02' }
  ];
  assert.equal(processedThrough(metrics, 'a'), '2026-11-07');
  assert.equal(processedThrough(metrics, 'b'), '2026-11-02');
  assert.equal(processedThrough(metrics, 'c'), undefined);
});

const hn = { url: 'https://example.com/tool', title: 'Show HN: Tool – a log viewer for the terminal', tryIt: 'Free download' };
const story = (days, extra) => ({ objectID: String(days), created_at: ago(days), title: 'Show HN: Tool', url: 'https://example.com/tool', points: 2, num_comments: 0, ...extra });

test('a hackerNews profile needs a plain Show HN title, an https URL and a way to try it', () => {
  assert.deepEqual(profileProblems(profile({ hackerNews: hn })), []);
  assert.deepEqual(profileProblems(profile()), []);
  const problems = profileProblems(profile({ hackerNews: { url: 'http://x', title: 'The best FASTER tool ever!' } }));
  for (const bit of ['https', 'tryIt', 'Show HN', 'exclamation', 'capitals', 'hype']) assert.ok(problems.some(p => p.includes(bit)), bit);
  assert.ok(hnTitleProblems('Show HN: ' + 'x'.repeat(80)).some(p => p.includes('80')));
});

test('only Show HN stories naming the app, or its URL, count as its stories', () => {
  const hits = [
    story(3), story(3),
    { objectID: 'b', created_at: ago(1), title: 'Tool time in the garden', url: 'https://other.org', points: 50, num_comments: 9 },
    { objectID: 'c', created_at: ago(2), title: 'Something', url: 'http://www.example.com/tool/', points: 1, num_comments: 0 }
  ];
  assert.deepEqual(hnStories(profile({ name: 'Tool', hackerNews: hn }), hits).map(s => s.objectID), ['3', 'c']);
});

test('Show HN is due once for a live developer tool, and never spammed', () => {
  const app = profile({ hackerNews: hn });
  assert.equal(hnVerdict(profile(), [], [], NOW).due, false);
  assert.equal(hnVerdict(profile({ hackerNews: hn, stage: 'prelaunch' }), [], [], NOW).due, false);
  assert.deepEqual(hnVerdict(app, [], [], NOW), { due: true, repost: false, reason: 'never submitted' });
  // one post a month across every app
  assert.match(hnVerdict(app, [], [event({ app: 'other', channel: 'hacker-news', ts: ago(10) })], NOW).reason, /one a month/);
  assert.equal(hnVerdict(app, [], [event({ app: 'other', channel: 'hacker-news', ts: ago(31) })], NOW).due, true);
  // a story the owner's account posted by hand counts too (2026-11-18: Data Center by hand, 15 days before Plenty)
  assert.match(hnVerdict(app, [], [], NOW, [{ objectID: '9', created_at: ago(15) }]).reason, /owner's account posted .* 15 days ago; one a month/);
  assert.equal(hnVerdict(app, [], [], NOW, [{ objectID: '9', created_at: ago(31) }]).due, true);
  // an account whose newest stories are dead posts to no one (2026-11-18: all 3 of the owner's stories were dead)
  const mine = hnAccountStories([
    { id: 3, type: 'story', time: Date.parse(ago(40)) / 1000, dead: true, score: 1 },
    { id: 4, type: 'story', time: Date.parse(ago(35)) / 1000, dead: true, score: 1 },
    { id: 5, type: 'comment', time: Date.parse(ago(34)) / 1000, dead: true },
    { id: 6, type: 'story', time: Date.parse(ago(33)) / 1000, deleted: true }
  ]);
  assert.deepEqual(mine.map(s => s.objectID), ['4', '3'], 'stories only, newest first, deleted ones left out');
  assert.equal(hnDeadRun(mine), 2);
  const deadVerdict = hnVerdict(app, [], [], NOW, mine);
  assert.equal(deadVerdict.due, false);
  assert.equal(deadVerdict.dead, true);
  assert.match(deadVerdict.reason, /2 newest stories are dead .*item\?id=4.*hn-posts-dead/);
  const revived = hnAccountStories([{ id: 3, type: 'story', time: Date.parse(ago(40)) / 1000, dead: true }, { id: 7, type: 'story', time: Date.parse(ago(32)) / 1000, score: 4 }]);
  assert.equal(hnDeadRun(revived), 0, 'an alive newest story ends the run');
  assert.equal(hnVerdict(app, [], [], NOW, revived).due, true);
  assert.equal(hnVerdict(app, [], [], NOW, hnAccountStories([{ id: 8, type: 'story', time: Date.parse(ago(40)) / 1000, dead: true }])).due, true, 'one dead story alone is not a pattern');
  // a story with real attention ends it for a year; a quiet one allows one repost after two weeks
  assert.match(hnVerdict(app, [story(100, { points: 40 })], [], NOW).reason, /already discussed/);
  assert.equal(hnVerdict(app, [story(400, { points: 40 })], [], NOW).due, true);
  assert.match(hnVerdict(app, [story(5)], [], NOW).reason, /waits 14 days/);
  assert.deepEqual(hnVerdict(app, [story(20)], [], NOW).repost, true);
  assert.match(hnVerdict(app, [story(200), story(20)], [], NOW).reason, /no more reposts/);
});

test('the submit link is Hacker News\'s own pre-filled form', () => {
  assert.equal(hnSubmitLink('https://a.b/c?d=1', 'Show HN: A & B'), 'https://news.ycombinator.com/submitlink?u=https%3A%2F%2Fa.b%2Fc%3Fd%3D1&t=Show%20HN%3A%20A%20%26%20B');
});

test('from 2026-11-11 a run cannot leave an issue open without naming what blocks it', () => {
  const after = '2026-11-12T12:00:00Z';
  assert.deepEqual(leftOpenProblems(event({ ts: ago(0), status: 'deferred' })), [], 'older events are not checked');
  assert.ok(leftOpenProblems(event({ ts: after, status: 'deferred' })).length > 0, 'a deferral without a blocker is refused');
  assert.ok(leftOpenProblems(event({ ts: after, status: 'skipped', blocked_by: 'later', reason: 'x' })).length > 0, 'an unknown blocker is refused');
  assert.deepEqual(leftOpenProblems(event({ ts: after, status: 'failed', blocked_by: 'owner', reason: 'needs a sign-in' })), []);
  assert.deepEqual(leftOpenProblems(event({ ts: after, status: 'ok' })), []);
  assert.ok(leftOpenProblems(event({ ts: after, status: 'deferred', item: 'fud/shorts', blocked_by: 'pacing', reason: 'slots taken' })).length > 0, 'a taken slot never defers a Short');
  assert.ok(leftOpenProblems(event({ ts: after, event: 'end' })).length > 0, 'an end must list what is left open');
  assert.deepEqual(leftOpenProblems(event({ ts: after, event: 'end', left_open: [] })), []);
  assert.ok(leftOpenProblems(event({ ts: after, event: 'end', left_open: [{ issue: 'x' }] })).length > 0);
  assert.deepEqual(leftOpenProblems(event({ ts: after, event: 'end', left_open: [{ issue: 'Fud Short', blocked_by: 'owner', needs: 'App Store sign-in' }] })), []);
  assert.ok(eventProblems(event({ ts: after, status: 'deferred' })).some(p => /blocked_by/.test(p)), 'eventProblems carries the rule');
});

// ---- 1.14.0: downloads counted once, more of Apple's reports, Shorts state from the registry, autonomy ----

const AFTER = '2026-11-13T12:00:00Z';

test('a date Apple repeats in a later instance is counted once, from the newest instance', () => {
  // Füd on 2026-11-11 and 11-12: the 11-10 downloads came in both instances, and a pull added them twice (5, true 3).
  const day = (first, search = first) => ({ first, re: 0, sources: { 'App Store search': search } });
  const merged = newestPerDay([
    { processingDate: '2026-11-12', days: { '2026-11-10': day(2), '2026-11-11': day(1) } },
    { processingDate: '2026-11-11', days: { '2026-11-09': day(0), '2026-11-10': day(2) } },
    { processingDate: '2026-11-12', days: { '2026-11-11': { first: 0, re: 1 } } }
  ]);
  assert.deepEqual(merged['2026-11-10'], day(2), 'the newer instance replaces the date, never adds to it');
  assert.equal(merged['2026-11-11'].re, 1, 'segments of one instance add up');
  assert.equal(reportValues('asc-analytics', merged).downloads, 3);
});

test('stored lines merge by date, so totals come from unique days and a wrong total is caught', () => {
  const metrics = [
    { app: 'fud', source: 'asc-analytics', days: { '2026-11-09': { first: 0, re: 0 }, '2026-11-10': { first: 2, re: 0 } }, values: { downloads: 2 } },
    { app: 'fud', source: 'asc-analytics', days: { '2026-11-10': { first: 2, re: 0 }, '2026-11-11': { first: 1, re: 0 } }, values: { downloads: 5 } },
    { app: 'fud', source: 'itunes-lookup', values: { ratingCount: 11 } }
  ];
  assert.equal(Object.keys(mergedDays(metrics, 'fud')).length, 3);
  assert.deepEqual(downloadsMismatch(metrics, 'fud'), { shown: 5, unique: 3 });
  const corrected = [...metrics, { app: 'fud', source: 'asc-analytics', recount: true, days: {}, values: { downloads: 3 } }];
  assert.equal(downloadsMismatch(corrected, 'fud'), null, 'an appended correcting line fixes it without rewriting history');
  assert.equal(downloadsMismatch([], 'fud'), null);
});

test('processedThrough is kept per report', () => {
  const metrics = [{ app: 'a', source: 'asc-analytics', processedThrough: '2026-11-12' }, { app: 'a', source: 'asc-discovery', processedThrough: '2026-11-10' }];
  assert.equal(processedThrough(metrics, 'a', 'asc-discovery'), '2026-11-10');
  assert.equal(processedThrough(metrics, 'a'), '2026-11-12');
});

test('the discovery report gives impressions, page views and page views by source', () => {
  const tsv = ['Date\tEvent\tPage Type\tSource Type\tCounts\tUnique Counts', '2026-11-10\tImpression\tNo page\tApp Store search\t8\t8',
    '2026-11-10\tPage view\tProduct page\tApp Store search\t3\t3', '2026-11-10\tPage view\tProduct page\tWeb referrer\t2\t2', '2026-11-10\tTap\tNo page\tApp Store search\t1\t1'].join('\n');
  assert.deepEqual(discoveryRows(tsv).days['2026-11-10'], { impressions: 8, pageViews: 5, taps: 1, pageViewSources: { 'App Store search': 3, 'Web referrer': 2 } });
});

test('Detailed reports name the web or app referrer behind a download', () => {
  const tsv = ['Date\tDownload Type\tSource Type\tSource Info\tCounts', '2026-11-10\tFirst-time download\tWeb referrer\touro-apps.vercel.app\t5',
    '2026-11-10\tFirst-time download\tApp referrer\tcom.google.ios.youtube\t6', '2026-11-10\tFirst-time download\tApp Store search\t\t9', '2026-11-10\tAuto-update\tWeb referrer\tx.com\t7'].join('\n');
  assert.deepEqual(referrerRows(tsv).days['2026-11-10'].referrers, { 'Web referrer: ouro-apps.vercel.app': 5, 'App referrer: com.google.ios.youtube': 6 });
});

test('a Shorts item is done only while its Short is live or scheduled in the registry', () => {
  const i = item({ id: 'shorts', channel: 'youtube-shorts', runner: 'mac' });
  const made = event({ app: 'x', item: 'shorts', ts: ago(1), operation: 'Made x-cereal, scheduled' });
  const ep = extra => ({ id: 'x-cereal', app: 'x', videoId: 'abc', status: 'scheduled', publishAt: ago(-4), ...extra });
  assert.equal(itemState(i, [made], 'x', NOW, [ep()]).state, 'done');
  assert.equal(itemState(i, [made], 'x', NOW, [ep({ status: 'pulled' })]).state, 'open', 'a pulled Short reopens the item');
  assert.equal(itemState(i, [made], 'x', NOW, [ep({ id: 'old', status: 'live', publishAt: undefined, postedAt: ago(30) })]).state, 'open', 'an old live Short does not count');
  assert.equal(itemState(i, [made], 'x', NOW, []).state, 'open', 'nothing uploaded');
  assert.equal(itemState(i, [made], 'x', NOW).state, 'done', 'without the registry (the cloud) the ledger decides');
  const p = profile({ shortsSlug: 'x-2', backlog: [i] });
  assert.equal(rank([p], [made], { runner: 'mac', now: NOW, registry: { episodes: [ep({ app: 'x-2', status: 'pulled' })] } }).length, 1);
  assert.equal(rank([p], [made], { runner: 'mac', now: NOW, registry: { episodes: [ep({ app: 'x-2' })] } }).length, 0);
});

test('an end that leaves due work undone is refused', () => {
  const p = profile({ backlog: [item({ runner: 'mac' })] });
  const end = extra => ({ v: 1, ts: AFTER, run_id: 'mkt-mac-20261113T133500Z', skill: 'app-marketing', agent: 't', event: 'end', status: 'ok', left_open: [], ...extra });
  const nowEnd = Date.parse(AFTER);
  assert.equal(runnerOf(end()), 'mac');
  assert.match(endProblems(end(), [p], [], { now: nowEnd })[0], /x\/a/);
  assert.deepEqual(endProblems(end(), [p], [event({ ts: AFTER, app: 'x', item: 'a' })], { now: nowEnd }), [], 'done in this run');
  assert.deepEqual(endProblems(end(), [p], [event({ ts: AFTER, app: 'x', item: 'a', status: 'deferred', blocked_by: 'outside', reason: 'Apple down', retry_after: '2026-11-14T00:00:00Z' })], { now: nowEnd }), [], 'logged with a blocker');
  assert.ok(!endProblems(end({ run_id: 'mkt-cloud-1' }), [p], [], { now: nowEnd }).some(x => /x\/a\b/.test(x)), 'another runner\'s item');
  assert.deepEqual(endProblems(end({ ts: '2026-11-12T14:25:00Z' }), [p], [], { now: nowEnd }), [], 'history is not re-judged');
  assert.ok(eventProblems(end({ operation: 'Not reached this run, and not blocked: two Shorts' })).some(x => /undone/.test(x)));
});

test('the Mac pass core stage and Shorts stage each answer for their own items', () => {
  const p = profile({ backlog: [item({ runner: 'mac' }), item({ id: 's', runner: 'mac', channel: 'youtube-shorts' })] });
  const end = run_id => ({ v: 1, ts: AFTER, run_id, skill: 'app-marketing', agent: 't', event: 'end', status: 'ok', left_open: [] });
  const nowEnd = Date.parse(AFTER);
  assert.deepEqual(endProblems(end('mkt-mac-20261113T133500Z'), [p], [], { now: nowEnd }).map(x => /x\/a/.test(x) && !/x\/s/.test(x)), [true]);
  assert.deepEqual(endProblems(end('mkt-mac-shorts-20261113T150000Z'), [p], [], { now: nowEnd }).map(x => /x\/s/.test(x) && !/x\/a/.test(x)), [true]);
});

test('youtube snapshots come from shorts.mjs views: public Shorts only, one line per app with a profile', () => {
  const registry = { apps: { 'x-2': {}, orphan: {} }, episodes: [
    { id: 'a', app: 'x-2', status: 'live', metrics: [{ at: '2026-11-10T00:00:00Z', views: 40 }] },
    { id: 'b', app: 'x-2', status: 'pulled', metrics: [{ at: '2026-11-10T00:00:00Z', views: 900 }] },
    { id: 'c', app: 'x-2', status: 'scheduled', publishAt: '2026-11-20T00:00:00Z' }] };
  const lines = youtubeSnapshots(registry, [profile({ shortsSlug: 'x-2' })], 'T');
  assert.deepEqual(lines, [{ at: 'T', app: 'x', source: 'youtube', values: { shortsViews: 40, publicShorts: 1, scheduledShorts: 1 } }]);
});

test('from 2026-11-12 nothing waits on the owner: owner-only work is dropped, not left open', () => {
  assert.ok(leftOpenProblems(event({ ts: AFTER, status: 'deferred', blocked_by: 'owner', reason: 'needs a sign-in' }))[0].includes('drop'));
  assert.deepEqual(leftOpenProblems(event({ ts: AFTER, status: 'skipped', dropped: true, reason: 'owner-only claim' })), []);
  assert.ok(leftOpenProblems(event({ ts: AFTER, event: 'end', left_open: [{ issue: 'Business Hub claim', blocked_by: 'owner', needs: 'the owner claims it' }] })).length > 0);
  assert.deepEqual(leftOpenProblems(event({ ts: '2026-11-12T12:00:00Z', status: 'failed', blocked_by: 'owner', reason: 'x' })), [], 'older lines stay valid');
});

const daysOf = (from, counts, source = 'App Store search') => Object.fromEntries(counts.map((n, i) => [new Date(Date.parse(from) + i * DAY).toISOString().slice(0, 10), { first: n, re: 0, sources: { [source]: n } }]));

test('a Short is judged on search and browse downloads in its 72 hours against the 7 days before', () => {
  const days = daysOf('2026-11-01', [0, 0, 1, 0, 0, 0, 1, 4, 3, 2, 0, 0]);   // Short on 11-08: 9 in 3 days vs about 0.3 a day
  const [r] = shortsResults([{ id: 's1', status: 'live', postedAt: '2026-11-08T01:00:00Z' }], days, {}, Date.parse('2026-11-13T00:00:00Z'));
  assert.equal(r.judged, true);
  assert.equal(r.after, 9);
  assert.ok(r.effect);
  const flat = shortsResults([{ id: 's2', status: 'live', postedAt: '2026-11-08T01:00:00Z' }], daysOf('2026-11-01', [1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1]), {}, Date.parse('2026-11-13T00:00:00Z'));
  assert.equal(flat[0].effect, false);
  const young = shortsResults([{ id: 's3', status: 'scheduled', publishAt: '2026-11-11T01:00:00Z' }], days, {}, Date.parse('2026-11-13T00:00:00Z'));
  assert.equal(young[0].judged, false, 'its 72 hours are not in the data yet');
  const pulledEarly = shortsResults([{ id: 's4', status: 'pulled', publishAt: '2026-11-11T01:00:00Z', pulledAt: '2026-11-10T00:00:00Z' }], days, {}, Date.parse('2026-11-13T00:00:00Z'));
  assert.equal(pulledEarly.length, 0, 'a Short pulled before it went public is not a result');
  const burst = shortsResults([{ id: 'a', status: 'live', postedAt: '2026-11-05T01:00:00Z' }, { id: 'b', status: 'live', postedAt: '2026-11-06T01:00:00Z' }], days, {}, Date.parse('2026-11-13T00:00:00Z'));
  assert.deepEqual(burst[0].shorts, ['a', 'b'], 'Shorts inside each other\'s 72 hours are one result');
  const viaYouTube = shortsResults([{ id: 's5', status: 'live', postedAt: '2026-11-08T01:00:00Z' }], daysOf('2026-11-01', Array(12).fill(1)), { '2026-11-09': { referrers: { 'App referrer: com.google.ios.youtube': 5 } } }, Date.parse('2026-11-13T00:00:00Z'));
  assert.equal(viaYouTube[0].effect, true, 'a YouTube referrer download counts');
});

test('three mature results with no download effect stop the channel, and rank then skips it', () => {
  const r = effect => ({ judged: true, effect, start: '2026-11-01', after: 0, expected: 1 });
  assert.equal(killVerdict([r(true), r(false), r(false), r(false)]).verdict, 'stop');
  assert.equal(killVerdict([r(false), r(false), r(true)]).verdict, 'working');
  assert.equal(killVerdict([r(false), r(false), { judged: false }]).verdict, 'keep');
  assert.ok(lifted(3, 0) && !lifted(1, 0) && !lifted(4, 3) && lifted(6, 3));
  const p = profile({ backlog: [item({ id: 's', channel: 'youtube-shorts' }), item({ id: 'g' })], stopped: { 'youtube-shorts': { since: '2026-11-20', evidence: 'three flat reads' } } });
  assert.deepEqual(rank([p], [], { runner: 'cloud', now: NOW }).filter(i => i.channel !== 'invent').map(i => i.id), ['g', 'discover']);
  assert.deepEqual(profileProblems(p), []);
  assert.ok(profileProblems(profile({ stopped: { seo: {} } }))[0].includes('stopped.seo'));
});

test('guides are judged on web-referrer downloads from eight weeks on; store text on the week after a change', () => {
  const days = daysOf('2026-09-01', Array(150).fill(0), 'Web referrer');
  days['2026-12-01'].sources['Web referrer'] = 2;
  const g = guideResults('2026-09-01T15:00:00Z', days);
  assert.equal(g[0].start, '2026-10-27');
  assert.equal(g.length, 3);
  assert.deepEqual(g.map(b => b.effect), [false, true, false]);
  assert.equal(guideResults(undefined, days).length, 0);
  const sdays = daysOf('2026-11-01', [1, 1, 1, 1, 1, 1, 1, 1, 3, 3, 3, 3, 3, 3, 3, 3]);
  const [c] = storeResults([{ ts: '2026-11-08T10:00:00Z', item: 'keywords', changed: 'subtitle' }], sdays, {});
  assert.equal(c.judged, true);
  assert.equal(c.before.downloads, 7);
  assert.equal(c.after.downloads, 21);
  assert.ok(c.effect);
});

test('the Show HN file says "none" unless a booking is ahead', () => {
  const dev = profile({ id: 'tool', hackerNews: hn });
  assert.match(showHnFile([dev, profile()], [], NOW), /booked: none/);
  const booked = event({ app: 'tool', channel: 'hacker-news', item: 'show-hn', status: 'deferred', blocked_by: 'pacing', operation: 'Show HN booked for 2026-11-07', retry_after: '2026-11-07T17:00:00Z' });
  assert.match(showHnFile([dev], [booked], NOW), /booked: 2026-11-07 tool/);
  assert.match(showHnFile([dev], [booked, event({ app: 'tool', channel: 'hacker-news', status: 'deferred', blocked_by: 'pacing', operation: 'Cancelled: not free', retry_after: '2026-11-08T17:00:00Z' })], NOW), /booked: none/);
});

test('a live app needs a checked search phrase; a retired Short still stands', () => {
  assert.ok(profileProblems(profile({ searchPhrase: undefined }))[0].includes('searchPhrase'));
  assert.deepEqual(profileProblems(profile({ stage: 'prelaunch', searchPhrase: undefined })), []);
  // A web product needs no App Store search phrase, but does need the https address people open.
  assert.deepEqual(profileProblems(profile({ platform: 'web', webUrl: 'https://x.example', searchPhrase: undefined })), []);
  assert.ok(profileProblems(profile({ platform: 'web', searchPhrase: undefined }))[0].includes('webUrl'));
  assert.ok(profileProblems(profile({ platform: 'web', webUrl: 'https://x.example', appStoreId: '1' })).some(p => p.includes('appStoreId')));
  assert.ok(profileProblems(profile({ platform: 'android' }))[0].includes('platform'));
  assert.deepEqual(profileProblems(profile({ searchPhrase: { phrase: 'Data Center: AI Frontier', rank: null, checked: '2026-11-12' } })), []);
  const made = event({ app: 'x', item: 'shorts', ts: ago(1) });
  assert.equal(itemState(item({ id: 'shorts', channel: 'youtube-shorts' }), [made], 'x', NOW, [{ id: 'e', status: 'retired', postedAt: ago(0.5) }]).state, 'done');
});

test('a Shorts item rests for the registry\'s cadence, which youtube-growth owns', () => {
  const i = item({ id: 'shorts', channel: 'youtube-shorts', runner: 'mac' });
  const made = event({ app: 'x', item: 'shorts', ts: ago(3) });
  const live = [{ id: 'e', status: 'live', postedAt: ago(2.9) }];
  assert.equal(itemState(i, [made], 'x', NOW, { episodes: live, cadenceDays: 7 }).state, 'resting');
  assert.equal(itemState(i, [made], 'x', NOW, { episodes: live, cadenceDays: 2 }).state, 'open', 'a doubled-down app comes back sooner');
  assert.equal(itemState(i, [made], 'x', NOW, { episodes: [], cadenceDays: 7 }).state, 'open');
  // A Short logged under another item still rests it (Newsworthy, 2026-11-16); an older one does not.
  const deferred = event({ app: 'x', item: 'shorts', ts: ago(6), status: 'deferred', blocked_by: 'outside', reason: 'r', retry_after: new Date(NOW - 3 * 86400000).toISOString() });
  assert.equal(itemState(i, [deferred], 'x', NOW, { episodes: [{ id: 'other', status: 'live', postedAt: ago(3) }], cadenceDays: 7 }).state, 'resting');
  assert.equal(itemState(i, [], 'x', NOW, { episodes: [{ id: 'other', status: 'live', postedAt: ago(3) }], cadenceDays: 7 }).state, 'resting');
  assert.equal(itemState(i, [deferred], 'x', NOW, { episodes: [{ id: 'other', status: 'live', postedAt: ago(8) }], cadenceDays: 7 }).state, 'open');
  assert.equal(itemState(i, [deferred], 'x', NOW, { episodes: [{ id: 'other', status: 'pulled', postedAt: ago(3) }], cadenceDays: 7 }).state, 'open');
  // A one-off Shorts item stays done while its Short stands, whatever the cadence (LOB short-title-address, 2026-11-27).
  const once = item({ id: 'short-title-address', channel: 'youtube-shorts', runner: 'mac' });
  const fixed = event({ app: 'x', item: 'short-title-address', ts: ago(13), operation: 'retitled lob-rings-01' });
  const rings = [{ id: 'lob-rings-01', status: 'live', postedAt: ago(14) }];
  assert.equal(itemState(once, [fixed], 'x', NOW, { episodes: rings, cadenceDays: 7 }).state, 'done');
  assert.equal(itemState(once, [fixed], 'x', NOW, { episodes: [{ ...rings[0], status: 'pulled' }], cadenceDays: 7 }).state, 'open', 'its Short gone reopens it');
});

test('a pitch approach with 30 sent and no positive reply is retired; one positive keeps it working', () => {
  const queue = [{ type: 'approach', id: 'a1' }, { type: 'approach', id: 'a2' }];
  const snapshot = [];
  for (let i = 0; i < 30; i += 1) {
    queue.push({ type: 'pitch', id: `p${i}`, app: 'x', approach: 'a1' }, { type: 'pitch', id: `q${i}`, app: 'x', approach: 'a2' });
    snapshot.push({ id: `p${i}`, first: { status: 'sent' }, replies: i === 0 ? [{ kind: 'no' }] : [], visits: 1 });
    snapshot.push({ id: `q${i}`, first: { status: i < 29 ? 'sent' : 'failed' }, replies: [], visits: 0 });
  }
  const [a1, a2] = approachResults(queue, snapshot);
  assert.deepEqual([a1.verdict, a1.sent, a1.optOuts, a1.visits], ['retire', 30, 1, 30]);
  assert.deepEqual([a2.verdict, a2.sent], ['keep', 29]);
  queue.push({ type: 'outcome', pitch: 'p3', kind: 'positive' });
  assert.equal(approachResults(queue, snapshot)[0].verdict, 'working');
  queue.push({ type: 'retire', approach: 'a2' });
  assert.equal(approachResults(queue, snapshot)[1].verdict, 'retired');
});

test('coverage is judged on web-referrer downloads and on search and browse against the week before', () => {
  const days = {};
  for (let d = 1; d <= 30; d += 1) days[`2026-11-${String(d).padStart(2, '0')}`] = { first: 1, sources: { 'App Store search': 1 } };
  const flat = coverageResults([{ pitch: 'p', kind: 'coverage', at: '2026-11-10T12:00:00Z', url: 'https://x' }], days)[0];
  assert.deepEqual([flat.judged, flat.effect, flat.web], [true, false, 0]);
  days['2026-11-12'].sources['Web referrer'] = 1;
  assert.equal(coverageResults([{ pitch: 'p', kind: 'coverage', at: '2026-11-10T12:00:00Z' }], days)[0].effect, true);
  assert.equal(coverageResults([{ pitch: 'p', kind: 'coverage', ts: '2026-11-28T00:00:00Z' }], days)[0].judged, false);
});

test('a pitch snapshot keeps states and counts per app, never text', () => {
  const lines = pitchSnapshot({ pitches: [
    { id: 'p1', app: 'fud', approach: 'a', first: { status: 'sent', at: 't' }, followUp: null, replies: [{ id: 'r', kind: 'other', at: 't', answered: false, body: 'secret words', fromDomain: 'x.example' }], visits: 2 },
    { id: 'p2', app: 'space-worms', approach: 'a', first: { status: 'refused', at: null, error: 'refused: x' }, followUp: null, replies: [], visits: 0 }] }, 'now');
  assert.equal(lines.length, 2);
  assert.deepEqual(lines[0].values, { pitchesSent: 1, pitchFollowUps: 0, pitchReplies: 1, pitchOptOuts: 0, pitchVisits: 2 });
  assert.doesNotMatch(JSON.stringify(lines), /secret words|x\.example/);
  assert.equal(latestPitches([...lines, { source: 'pitches', pitches: [{ id: 'p1', first: { status: 'sent' }, replies: [], visits: 5 }] }]).find(p => p.id === 'p1').visits, 5);
});

test('pitches only reads, and proves access with the deployed queue digest, which needs no token', () => {
  assert.equal(queueProof(Buffer.from('abc')), 'Queue ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad');
  const src = readFileSync(new URL('../../skills/app-marketing/scripts/marketing.mjs', import.meta.url), 'utf8');
  assert.doesNotMatch(src, /args\.send/, 'no flag makes a run send');
  const calls = [...src.matchAll(/fetch\(`\$\{base\}\?[^`]*`|const url = `\$\{base\}\?[^`]*`/g)].map(m => m[0]);
  assert.ok(calls.length >= 2);
  for (const c of calls) assert.match(c, /dry=1/, c);
});

test('a ledger line is corrected by a later one with the same run and event that names its ts', async () => {
  const { correctedLines } = await import('../../skills/app-marketing/scripts/marketing.mjs');
  const end = { run_id: 'mkt-tick-1', event: 'end', ts: '2026-11-12T20:24:27.875Z' };
  const records = [{ ...end, event: 'action' }, end, { ...end, ts: '2026-11-12T21:00:00Z', corrects: end.ts, left_open: [] }];
  assert.deepEqual([...correctedLines(records).fixed], [1]);
  assert.deepEqual(correctedLines(records).problems, []);
  const stray = correctedLines([{ run_id: 'x', event: 'end', ts: 't2', corrects: 't1' }]);
  assert.match(stray.problems[0], /names no earlier end of x/);
});

// ---- the App Store funnel ----
import { funnelStage, listingTestResults, rescoreFunnel, FUNNEL_REF, promoVersions, promoLocalization } from '../../skills/app-marketing/scripts/marketing.mjs';

const fdays = (from, n, make) => Object.fromEntries(Array.from({ length: n }, (_, i) => { const d = new Date(Date.parse(`${from}T00:00:00Z`) + i * DAY).toISOString().slice(0, 10); return [d, make(i)]; }));
const view = (imp, search, other = 0) => ({ impressions: imp, pageViews: search + other, taps: 0, pageViewSources: { 'App Store search': search, ...(other ? { Unavailable: other } : {}) } });
const dl = n => ({ first: n, re: 0, sources: { 'App Store search': n } });

test('funnel: low tap-through is named, and only App Store page views count against impressions', () => {
  const s = funnelStage(fdays('2026-11-01', 7, () => dl(2)), fdays('2026-11-01', 7, () => view(100, 2, 20)));
  assert.equal(s.stage, 'tap-through');
  assert.equal(s.storePageViews, 14);
  assert.equal(s.otherPageViews, 140);
  assert.equal(s.next.field, 'subtitle');
});

test('funnel: too few impressions are not judged further, and in-range stages leave reach as the limit', () => {
  assert.equal(funnelStage(fdays('2026-11-01', 5, () => dl(1)), fdays('2026-11-01', 5, () => view(15, 3))).stage, 'impressions');
  const ok = funnelStage(fdays('2026-11-01', 7, () => dl(2)), fdays('2026-11-01', 7, () => view(50, 5)));
  assert.equal(ok.stage, 'impressions');
  assert.match(ok.why, /reach limits/);
});

test('funnel: low conversion is named once tap-through is in range and the sample is big enough', () => {
  const s = funnelStage(fdays('2026-11-01', 7, () => dl(0)), fdays('2026-11-01', 7, () => view(50, 5)));
  assert.equal(s.stage, 'conversion');
  assert.equal(s.next.live, 'today');
  const small = funnelStage(fdays('2026-11-01', 7, () => dl(0)), fdays('2026-11-01', 7, () => view(50, 2)));
  assert.equal(small.judged.conversion, false);
  assert.notEqual(small.stage, 'conversion');
});

test('funnel: the window is the days both reports cover, at most 14', () => {
  const s = funnelStage(fdays('2026-11-03', 30, () => dl(1)), fdays('2026-11-01', 30, () => view(20, 2)));
  assert.equal(s.from, '2026-11-17');
  assert.equal(s.to, '2026-11-30');
  assert.equal(FUNNEL_REF.windowDays, 14);
});

test('listing tests wait for their version, then read the stage 7 days after against 7 before', () => {
  const days = fdays('2026-11-01', 20, () => dl(1));
  const disc = fdays('2026-11-01', 20, i => view(100, i < 10 ? 2 : 8));
  const test1 = { stage: 'tap-through', field: 'subtitle', prepared: '2026-11-05', version: '1.0.2', before: {} };
  assert.match(listingTestResults([test1], days, disc, [], Date.parse('2026-11-06T12:00:00Z'))[0].why, /queued 2026-11-05, not submitted after 1 days/);
  const lookups = [{ at: '2026-11-11T05:00:00Z', app: 'x', source: 'itunes-lookup', values: { version: '1.0.2' } }];
  const [r] = listingTestResults([test1], days, disc, lookups);
  assert.equal(r.live, '2026-11-11');
  assert.equal(r.firstRead, '2026-11-19');
  assert.equal(r.judged, true);
  assert.equal(r.effect, true);
});

test('rescoreFunnel adds the weak stage item at impact 5 and lowers other stages', () => {
  const p = profile({ backlog: [item({ id: 'funnel-impressions', impact: 5 })] });
  const s = funnelStage(fdays('2026-11-01', 7, () => dl(2)), fdays('2026-11-01', 7, () => view(100, 2)));
  const out = rescoreFunnel(p, s);
  assert.equal(out.backlog.find(b => b.id === 'funnel-tap-through').impact, 5);
  assert.equal(out.backlog.find(b => b.id === 'funnel-impressions').impact, 2);
  assert.deepEqual(profileProblems(out), []);
});

test('listingTests in a profile need a date, a snapshot and a live date or version', () => {
  assert.ok(profileProblems(profile({ listingTests: [{ stage: 'reach', field: 'keywords' }] })).some(p => p.includes('listingTests[0]')));
  assert.deepEqual(profileProblems(profile({ listingTests: [{ stage: 'impressions', field: 'keywords', prepared: '2026-11-12', version: '1.3.1', before: { impressions: 1 } }] })), []);
});

test('a listing test for the next version goes live with the first lookup showing a newer version', () => {
  const t = { stage: 'impressions', field: 'keywords', prepared: '2026-11-12', version: 'next', before: { listing: { version: '1.3.0' } } };
  const lookups = [['2026-11-11', '1.4.0'], ['2026-11-12', '1.3.0'], ['2026-11-15', '1.3.1']].map(([d, v]) => ({ at: `${d}T05:00:00Z`, values: { version: v } }));
  assert.equal(listingTestResults([t], {}, {}, lookups)[0].live, '2026-11-15');
});

test('a next-version listing test with no known before version is never read as live, and check refuses it', () => {
  const t = { stage: 'impressions', field: 'keywords', prepared: '2026-11-20', version: 'next', before: { impressions: 9, listing: { keywords: 'a,b' } } };
  const lookups = [{ at: '2026-11-20T13:36:00Z', values: { version: '1.0.4' } }];
  const [r] = listingTestResults([t], {}, {}, lookups, Date.parse('2026-11-20T14:00:00Z'));
  assert.equal(r.live, null);
  assert.match(r.why, /queued 2026-11-20, not submitted/);
  assert.ok(profileProblems(profile({ listingTests: [t] })).some(p => p.includes('before.listing.version')));
  assert.deepEqual(profileProblems(profile({ listingTests: [{ ...t, before: { ...t.before, listing: { version: '1.0.4' } } }] })), []);
  assert.deepEqual(profileProblems(profile({ listingTests: [{ ...t, live: '2026-11-21' }] })), []);
});

test('promo text goes to the version on sale and versions on their way, not to replaced versions', () => {
  const v = (versionString, state, createdDate) => ({ attributes: { versionString, appVersionState: state, createdDate } });
  const picked = promoVersions([v('1.3.2', 'WAITING_FOR_REVIEW', '2026-11-20'), v('1.3.0', 'READY_FOR_DISTRIBUTION', '2026-11-01'),
    v('1.3.1', 'READY_FOR_DISTRIBUTION', '2026-11-14'), v('1.2.0', 'READY_FOR_DISTRIBUTION', '2026-10-30'), v('0.9', 'REJECTED', '2026-10-01')]);
  assert.deepEqual(picked.map(x => x.attributes.versionString), ['1.3.2', '1.3.1']);
});

test('promo text goes to the named listing language, English by default, and never falls back', () => {
  const locs = ['th', 'en-US', 'de-DE'].map(locale => ({ id: locale, attributes: { locale } }));
  assert.equal(promoLocalization(locs).id, 'en-US');
  assert.equal(promoLocalization(locs, 'th').id, 'th');
  assert.throws(() => promoLocalization(locs, 'de'), /no de localization/);
});

test('a queued listing test shows its queue date and is stale after 3 days unsubmitted', () => {
  const t = { stage: 'tap-through', field: 'subtitle', prepared: '2026-11-12', version: 'next', before: { listing: { version: '1.3.0' } } };
  const at = d => Date.parse(`${d}T17:00:00Z`);
  assert.equal(listingTestResults([t], {}, {}, [], at('2026-11-15'))[0].stale, false);
  const late = listingTestResults([t], {}, {}, [], at('2026-11-16'))[0];
  assert.equal(late.stale, true);
  assert.match(late.why, /queued 2026-11-12, not submitted after 4 days: STALE/);
  const sent = listingTestResults([{ ...t, submitted: '2026-11-13' }], {}, {}, [], at('2026-11-16'))[0];
  assert.equal(sent.stale, false);
  assert.match(sent.why, /submitted 2026-11-13/);
});

test('site-visits turns the Neon aggregate into the row youtube-growth reads', async () => {
  const { siteVisitsRow, SITE_VISITS_SQL } = await import('../../skills/app-marketing/scripts/marketing.mjs');
  const { siteDays } = await import('../../skills/youtube-growth/scripts/evaluate.mjs');
  const row = siteVisitsRow('vegas-microworks', [{ day: '2026-11-11', visits: '7', leads: 0 }, { day: '2026-11-12', visits: 3, leads: 1 }], '2026-11-12T23:00:00Z');
  assert.deepEqual(row, { at: '2026-11-12T23:00:00Z', app: 'vegas-microworks', source: 'site-visits', days: { '2026-11-11': { visits: 7, leads: 0 }, '2026-11-12': { visits: 3, leads: 1 } } });
  assert.deepEqual(Object.keys(siteDays([row])['vegas-microworks'].days), ['2026-11-11', '2026-11-12']);
  assert.throws(() => siteVisitsRow('x', []), /query rows/);
  assert.throws(() => siteVisitsRow('x', [{ day: 'today', visits: 1, leads: 0 }]), /bad row/);
  assert.match(SITE_VISITS_SQL, /from site_visits/);
  assert.match(SITE_VISITS_SQL, /from interest i where i.id > 1/);
  assert.doesNotMatch(SITE_VISITS_SQL, /contact|name|problem|path/);
});

const idea = extra => ({ id: 'i1', title: 'Report card', pattern: 'public data story', reaches: 'reporters', size: 'about 40 desks', effort: 2, moves: 'page visits', ...extra });
const experiment = extra => ({ id: 'e1', idea: 'Report card', pattern: 'public data story', url: 'https://example.com/card/', measure: 'page visits (site-visits)', shipped: '2026-11-01', judge: '2026-11-15', ...extra });
const inventOf = (p, events = [], now = NOW) => rank([p], events, { runner: 'cloud', now }).filter(i => i.channel === 'invent').map(i => i.id);

test('invent is offered for every profile, web products included, and comes back weekly', () => {
  const web = profile({ id: 'w', platform: 'web', webUrl: 'https://w.example.com', searchPhrase: undefined, backlog: [], experiments: [experiment()] });
  assert.deepEqual(inventOf(web), ['invent'], 'never invented');
  const invented = [event({ app: 'w', item: 'invent', experiment: 'e1', ts: ago(2) })];
  assert.deepEqual(inventOf(web, invented), [], 'invented 2 days ago with an experiment in flight');
  assert.deepEqual(inventOf(web, [{ ...invented[0], ts: ago(7) }]), ['invent'], 'a week on');
  assert.equal(rank([web], [], { runner: 'mac', now: NOW }).filter(i => i.channel === 'invent').length, 0, 'the cloud runs it');
});

test('with no experiment in flight, invent comes back the next day', () => {
  const p = profile({ experiments: [experiment({ verdicts: [{ on: '2026-11-04', verdict: 'retire', evidence: '3 visits' }] })] });
  const invented = [event({ app: 'x', item: 'invent', experiment: 'e0', ts: ago(1) })];
  assert.deepEqual(inventOf(p, invented), ['invent']);
  assert.deepEqual(inventOf(p, [{ ...invented[0], ts: ago(0.1) }]), [], 'not twice in one run');
});

test('an experiment is judged when its date comes: keep, change once, or retire', () => {
  const now = Date.parse('2026-11-16T12:00:00Z');
  assert.equal(experimentState(experiment(), NOW).state, 'in flight');
  assert.equal(experimentState(experiment(), now).state, 'due');
  assert.ok(inventOf(profile({ experiments: [experiment()] }), [], now).includes('judge-e1'));
  const kept = experiment({ verdicts: [{ on: '2026-11-15', verdict: 'keep', evidence: '120 visits, 3 links in' }] });
  assert.equal(experimentState(kept, now).state, 'keep');
  assert.deepEqual(inventOf(profile({ experiments: [kept] }), [], now).filter(i => i.startsWith('judge-')), []);
  const changed = experiment({ judge: '2026-11-29', verdicts: [{ on: '2026-11-15', verdict: 'change', evidence: 'few visits; new headline' }] });
  assert.equal(experimentState(changed, now).state, 'in flight');
  assert.deepEqual(ideaProblems(profile({ experiments: [changed] })), []);
  const twice = experiment({ judge: '2026-12-13', verdicts: [changed.verdicts[0], { on: '2026-11-29', verdict: 'change', evidence: 'again' }] });
  assert.ok(ideaProblems(profile({ experiments: [twice] })).some(p => /changes once/.test(p)));
  assert.ok(ideaProblems(profile({ experiments: [experiment({ verdicts: changed.verdicts })] })).some(p => /new judge date/.test(p)));
});

test('a judge date past 14 days needs a reason, and ideas need honest scores', () => {
  assert.deepEqual(profileProblems(profile({ ideas: [idea()], experiments: [experiment()] })), []);
  assert.ok(ideaProblems(profile({ experiments: [experiment({ judge: '2026-12-30' })] })).some(p => /judge_reason/.test(p)));
  assert.deepEqual(ideaProblems(profile({ experiments: [experiment({ judge: '2026-12-30', judge_reason: 'search pages take 8 weeks to rank' })] })), []);
  assert.ok(ideaProblems(profile({ ideas: [idea({ moves: undefined })] })).some(p => /missing moves/.test(p)));
  assert.ok(ideaProblems(profile({ ideas: [idea({ needs: 'money' })] })).some(p => /cost and returns/.test(p)));
});

test('ideas that need a person or money are the owner\'s options; an ok invent names its experiment', () => {
  const p = profile({ ideas: [idea(), idea({ id: 'i2', title: 'Door hangers', needs: 'person', cost: 'two crew hours', returns: 'about 5 patrons from 500 doors' })] });
  assert.deepEqual(ownerOptions(p).map(i => i.id), ['i2']);
  assert.ok(eventProblems(event({ app: 'x', item: 'invent' })).some(x => /needs experiment/.test(x)));
  assert.deepEqual(eventProblems(event({ app: 'x', item: 'invent', experiment: 'e1' })), []);
  const learned = learnApp({ ...p, experiments: [experiment()] }, [], [], undefined, NOW);
  assert.deepEqual(learned.experiments.map(x => x.state), ['in flight']);
  assert.deepEqual(learned.options.map(i => i.id), ['i2']);
});

test('visits: each source has a channel, each view a product, and totals leave agent test loads out', () => {
  assert.deepEqual(channelOf('p:xp-astrojams-lob'), { channel: 'cross-promo', tag: 'xp-astrojams-lob' });
  assert.deepEqual(channelOf('p:fud-parentmap-1'), { channel: 'pitch', tag: 'fud-parentmap-1' });
  assert.deepEqual(channelOf('ref:google.co.uk'), { channel: 'search', tag: 'google.co.uk' });
  assert.deepEqual(channelOf('ref:reddit.com'), { channel: 'referral', tag: 'reddit.com' });
  assert.deepEqual(channelOf('direct'), { channel: 'direct', tag: 'direct' });
  assert.deepEqual(channelOf('agent:claude'), { channel: 'agent', tag: 'claude' });
  const profiles = [profile({ id: 'hanzi-cards', site: 'ouro', siteSlug: 'hanzi-cards' }), profile({ id: 'lob', site: 'astrojams', siteSlug: 'lob', platform: 'web' })];
  assert.equal(productOf(profiles, 'ouro', 'hanzi-cards'), 'hanzi-cards');
  assert.equal(productOf(profiles, 'ouro', ''), 'ouro-site');
  assert.equal(productOf(profiles, 'lob', ''), 'lob');
  assert.equal(productOf(profiles, 'astrojams', 'lob'), 'lob');
  const report = { today: '2026-11-30', first: '2026-11-12', rows: [
    { day: '2026-11-30', site: 'ouro', section: 'hanzi-cards', source: 'ref:google.com', n: 3 },
    { day: '2026-11-20', site: 'ouro', section: 'hanzi-cards', source: 'p:xp-astrojams-lob', n: 2 },
    { day: '2026-11-30', site: 'ouro', section: 'hanzi-cards', source: 'internal', n: 5 },
    { day: '2026-11-30', site: 'ouro', section: 'hanzi-cards', source: 'utm:agent-test', n: 9 },
    { day: '2026-10-01', site: 'ouro', section: 'hanzi-cards', source: 'direct', n: 7 },
    { day: '2026-11-29', site: 'lob', section: '', source: 'direct', n: 1 },
    { day: '2026-11-29', site: 'astrojams', section: 'lob', source: 'p:lob-pitch-1', n: 1 },
  ] };
  const [hanzi, lob, quiet] = visitTotals(report, [...profiles, profile({ id: 'quiet' }), profile({ id: 'soon', stage: 'prelaunch' })]);
  assert.deepEqual(quiet, { app: 'quiet', visits: { d7: 0, d28: 0 }, pageViews: { d7: 0, d28: 0 }, surfaces: {}, channels: {} });
  assert.ok(!visitTotals(report, [...profiles, profile({ id: 'soon', stage: 'prelaunch' })]).some(t => t.app === 'soon'));
  assert.deepEqual(hanzi.visits, { d7: 3, d28: 5 });
  assert.deepEqual(hanzi.pageViews, { d7: 8, d28: 10 });
  assert.deepEqual(hanzi.channels, { 'search google.com': { d7: 3, d28: 3 }, 'cross-promo xp-astrojams-lob': { d7: 0, d28: 2 } });
  assert.deepEqual(lob.surfaces, { lob: { d7: 1, d28: 1 }, astrojams: { d7: 1, d28: 1 } });
  const lines = visitSnapshot([hanzi, lob], report, '2026-11-30T20:00:00Z');
  assert.deepEqual(lines[0].values, { siteVisits7: 3, siteVisits28: 5, sitePageViews7: 8, sitePageViews28: 10 });
  assert.equal(latestVisits([...lines, { ...lines[0], through: '2026-12-01' }], 'hanzi-cards').through, '2026-12-01');
});

test('visits subtracts untagged agent test loads recorded in visits-excluded.jsonl', () => {
  const profiles = [profile({ id: 'lob', site: 'astrojams', siteSlug: 'lob', platform: 'web' }), profile({ id: 'eggaduppa', platform: 'web' })];
  const report = { today: '2026-11-13', first: '2026-11-12', rows: [
    { day: '2026-11-12', site: 'lob', section: '', source: 'direct', n: 2 },
    { day: '2026-11-12', site: 'eggaduppa', section: '', source: 'direct', n: 1 },
    { day: '2026-11-13', site: 'lob', section: '', source: 'direct', n: 2 },
  ] };
  const excluded = [
    { day: '2026-11-12', site: 'lob', section: '', source: 'direct', n: 1, reason: 'counter check', run_id: 'r' },
    { day: '2026-11-12', site: 'eggaduppa', section: '', source: 'direct', n: 1, reason: 'counter check', run_id: 'r' },
  ];
  const totals = Object.fromEntries(visitTotals(report, profiles, excluded).map(t => [t.app, t]));
  assert.deepEqual(totals.lob.visits, { d7: 3, d28: 3 }, 'one of the 11-12 loads was the agent');
  assert.deepEqual(totals.eggaduppa.visits, { d7: 0, d28: 0 }, 'a fully excluded product still gets its zero line');
  assert.deepEqual(visitTotals(report, profiles).find(t => t.app === 'lob').visits, { d7: 4, d28: 4 }, 'nothing subtracted without the file');
  assert.deepEqual(excludedVisitProblems(excluded), []);
  assert.match(excludedVisitProblems([{ day: '11/12', site: 'lob', source: 'direct', n: 0 }])[0], /day .*section .*n .*reason and run_id/);
});

test('log refuses an app with no profile, which check would fail', async () => {
  const { appendEvent } = await import('../../skills/app-marketing/scripts/marketing.mjs');
  const { mkdtempSync, mkdirSync, writeFileSync, readFileSync: read } = await import('node:fs');
  const { tmpdir } = await import('node:os');
  const root = mkdtempSync(`${tmpdir()}/mkt-`);
  mkdirSync(`${root}/marketing/apps`, { recursive: true });
  writeFileSync(`${root}/marketing/apps/x.json`, JSON.stringify(profile()));
  writeFileSync(`${root}/marketing/ledger.jsonl`, '');
  const base = { run_id: 'r', agent: 't', event: 'finding', status: 'ok' };
  assert.throws(() => appendEvent(root, { ...base, app: 'elsewhere' }), /unknown app elsewhere/);
  appendEvent(root, { ...base, app: 'x' });
  appendEvent(root, { ...base, targets: ['elsewhere'] });
  assert.equal(read(`${root}/marketing/ledger.jsonl`, 'utf8').trim().split('\n').length, 2);
});

test('experiment pages are counted on their own, and a top-level one belongs to its product', () => {
  const profiles = [
    profile({ id: 'room-planner', platform: 'web', webUrl: 'https://room-planner-silk.vercel.app', experiments: [{ id: 'winter', url: 'https://astrojamsone.com/winter-sun/', judge: '2026-11-27' }] }),
    profile({ id: 'lob', site: 'astrojams', siteSlug: 'lob', platform: 'web', webUrl: 'https://lob-game.vercel.app', experiments: [{ id: 'rings', url: 'https://astrojams-apps.vercel.app/lob/rings/', judge: '2026-12-11' }] }),
  ];
  assert.deepEqual(experimentPages(profiles).map(e => [e.app, e.site, e.section, e.depth]), [['room-planner', 'astrojams', 'winter-sun', 1], ['lob', 'astrojams', 'lob', 2]]);
  assert.equal(productOf(profiles, 'astrojams', 'winter-sun'), 'room-planner');
  const report = { today: '2026-11-20', rows: [
    { day: '2026-11-19', site: 'astrojams', section: 'winter-sun', source: 'ref:google.com', n: 4 },
    { day: '2026-11-19', site: 'astrojams', section: 'winter-sun', source: 'utm:agent-test', n: 9 },
    { day: '2026-11-10', site: 'astrojams', section: 'winter-sun', source: 'direct', n: 2 },
  ], paths: [{ site: 'astrojams', path: '/lob/rings/', n: 3 }, { site: 'astrojams', path: '/lob/rings', n: 2 }, { site: 'ouro', path: '/lob/rings/', n: 7 }] };
  const [winter, rings] = experimentVisits(report, profiles, [{ day: '2026-11-10', site: 'astrojams', section: 'winter-sun', source: 'direct', n: 1 }]);
  assert.deepEqual(winter.visits, { d7: 4, d28: 5 });
  assert.equal(rings.pageViews28, 5, 'the page with and without its trailing slash is one page');
  const gone = profile({ id: 'uos', experiments: [{ id: 'recap', url: 'https://astrojams-apps.vercel.app/what-genre-is-that/', verdicts: [{ on: '2026-11-13', verdict: 'retire', evidence: 'removed' }] }] });
  assert.deepEqual(experimentPages([gone]), [], 'a retired experiment page is not counted');
});

test('the catalog search experiment counts answered agent queries from the daily rows, test loads out', () => {
  const profiles = [profile({ id: 'nametag', site: 'ouro', experiments: [{ id: 'agent-search', url: 'https://ouro.llc/.well-known/search', judge: '2026-12-28' }] })];
  const report = { today: '2026-11-20', rows: [
    { day: '2026-11-19', site: 'ouro', section: '.well-known', source: 'agent:claude', n: 2 },
    { day: '2026-11-12', site: 'ouro', section: '.well-known', source: 'agent:tool', n: 1 },
    { day: '2026-11-19', site: 'ouro', section: '.well-known', source: 'utm:agent-test', n: 5 },
    { day: '2026-11-19', site: 'astrojams', section: '.well-known', source: 'agent:claude', n: 7 },
  ], paths: [] };
  const [search] = experimentVisits(report, profiles);
  assert.equal(search.depth, 2);
  assert.deepEqual(search.visits, { d7: 2, d28: 3 });
});

test('only live products get work: next lists nothing for a prelaunch profile, and log refuses an item action for one', async () => {
  const live = profile({ id: 'live-one' });
  const soon = profile({ id: 'soon', stage: 'prelaunch', backlog: [{ id: 'guides', title: 'g', channel: 'seo', runner: 'cloud', impact: 5, effort: 1, how: 'h' }] });
  const items = rank([live, soon], [], { runner: 'cloud', now: Date.parse('2026-11-13T15:00:00Z') });
  assert.ok(items.length > 0 && items.every(i => i.app === 'live-one'), 'no item, invent included, for the prelaunch app');
  const { appendEvent } = await import('../../skills/app-marketing/scripts/marketing.mjs');
  const { mkdtempSync, mkdirSync, writeFileSync, rmSync, existsSync } = await import('node:fs');
  const { tmpdir } = await import('node:os');
  const base0 = existsSync('/Volumes/ssd') ? '/Volumes/ssd/projects/app-marketing/run' : tmpdir();
  mkdirSync(base0, { recursive: true });
  const root = mkdtempSync(`${base0}/test-`);
  mkdirSync(`${root}/marketing/apps`, { recursive: true });
  writeFileSync(`${root}/marketing/apps/soon.json`, JSON.stringify(soon));
  writeFileSync(`${root}/marketing/ledger.jsonl`, '');
  const base = { run_id: 'r', agent: 't', app: 'soon' };
  assert.throws(() => appendEvent(root, { ...base, event: 'action', status: 'ok', item: 'guides', channel: 'seo', operation: 'x', evidence: 'y' }), /not live/);
  appendEvent(root, { ...base, event: 'finding', status: 'ok', operation: 'measured' });
  rmSync(root, { recursive: true, force: true });
});

test('three cloud runs a day: the Pacific hour sets the pass (James, 2026-11-13)', async () => {
  const { passForHour, pacificHour, cloudPass, passOf } = await import('../../skills/app-marketing/scripts/marketing.mjs');
  assert.deepEqual([0, 9, 10, 14, 15, 23].map(passForHour), ['full', 'full', 'midday', 'midday', 'reply', 'reply']);
  // The routine's times on 2026-11-13 (PST): 7:10, 13:10, 17:10.
  assert.deepEqual(['2026-11-13T15:10:00Z', '2026-11-13T21:10:00Z', '2026-11-14T01:10:00Z'].map(t => cloudPass(Date.parse(t))), ['full', 'midday', 'reply']);
  assert.equal(pacificHour(Date.parse('2026-07-01T20:10:00Z')), 13, 'daylight saving');
  assert.equal(passOf({ run_id: 'mkt-cloud-20261113T150101Z' }), 'full');
  assert.equal(passOf({ run_id: 'mkt-cloud-midday-20261113T211000Z' }), 'midday');
  assert.equal(passOf({ run_id: 'mkt-cloud-reply-20261114T011000Z' }), 'reply');
  assert.equal(passOf({ run_id: 'mkt-mac-20261113T133500Z' }), 'full');
});

test('a midday or reply pass lists only today\'s deferred items and its own work, never full-run items', async () => {
  const { passProblems } = await import('../../skills/app-marketing/scripts/marketing.mjs');
  const MIDDAY = Date.parse('2026-11-13T21:10:00Z'); // 13:10 Pacific
  const p = profile({ backlog: [item({ id: 'guides', channel: 'seo' }), item({ id: 'pitches', channel: 'pitches', repeat_days: 1 }), item({ id: 'press', channel: 'web' })] });
  const at = (ts, extra) => event({ ts, app: 'x', ...extra });
  const events = [
    at('2026-11-13T15:20:00Z', { item: 'pitches', run_id: 'mkt-cloud-20261113T150101Z' }),
    at('2026-11-13T15:30:00Z', { item: 'press', status: 'deferred', blocked_by: 'outside', reason: 'site down', run_id: 'mkt-cloud-20261113T150101Z' })
  ];
  const ids = items => items.map(i => `${i.app}/${i.id}`).sort();
  // The full run sees what is open for it: guides never done, and Invent.
  assert.deepEqual(ids(rank([p], events, { runner: 'cloud', now: MIDDAY })), ['x/discover', 'x/guides', 'x/invent']);
  // Midday: the deferred step and the pass's work; guides (and Invent) wait for tomorrow's full run.
  assert.deepEqual(ids(rank([p], events, { runner: 'cloud', now: MIDDAY, pass: 'midday' })), ['all/pitch-replies', 'all/pitch-top-up', 'x/press']);
  assert.deepEqual(ids(rank([p], events, { runner: 'cloud', now: MIDDAY + 4 * 3600000, pass: 'reply' })), ['all/pitch-replies', 'x/press']);
  // A deferral from yesterday is the full run's, not a pass's.
  const yesterday = [at('2026-11-12T15:30:00Z', { item: 'press', status: 'deferred', blocked_by: 'outside', reason: 'site down' })];
  assert.deepEqual(ids(rank([p], yesterday, { runner: 'cloud', now: MIDDAY, pass: 'midday' })), ['all/pitch-replies', 'all/pitch-top-up']);
  // The Mac is always a full run.
  const mac = profile({ backlog: [item({ runner: 'mac' })] });
  assert.equal(rank([mac], [], { runner: 'mac', now: MIDDAY, pass: 'midday' }).length, 1);

  // The end answers for the pass's work only.
  const run_id = 'mkt-cloud-midday-20261113T211000Z';
  const end = { v: 1, ts: '2026-11-13T21:30:00Z', run_id, skill: 'app-marketing', agent: 't', event: 'end', status: 'ok', left_open: [] };
  assert.match(endProblems(end, [p], events, { now: MIDDAY })[0], /all\/pitch-replies.*all\/pitch-top-up.*x\/press|x\/press.*all\/pitch/);
  const done = [...events,
    event({ ts: '2026-11-13T21:15:00Z', run_id, app: 'all', item: 'pitch-replies' }),
    event({ ts: '2026-11-13T21:20:00Z', run_id, app: 'all', item: 'pitch-top-up' }),
    at('2026-11-13T21:25:00Z', { run_id, item: 'press' })];
  assert.deepEqual(endProblems(end, [p], done, { now: Date.parse(end.ts) }), []);

  // log refuses full-run work in a pass, and takes the pass's work and today's deferred item.
  const act = extra => ({ v: 1, ts: '2026-11-13T21:20:00Z', run_id, skill: 'app-marketing', agent: 't', event: 'action', status: 'ok', ...extra });
  assert.match(passProblems(act({ app: 'x', item: 'guides' }), [p], events, { now: MIDDAY })[0], /full-run work/);
  assert.match(passProblems(act({ app: 'x', item: 'invent', experiment: 'e' }), [p], events, { now: MIDDAY })[0], /full-run work/);
  assert.deepEqual(passProblems(act({ app: 'x', item: 'press' }), [p], events, { now: MIDDAY }), []);
  assert.deepEqual(passProblems(act({ app: 'all', item: 'pitch-top-up' }), [p], events, { now: MIDDAY }), []);
  assert.match(passProblems(act({ run_id: 'mkt-cloud-reply-20261114T011000Z', app: 'all', item: 'pitch-top-up' }), [p], events, { now: MIDDAY })[0], /reply pass/);
  assert.deepEqual(passProblems(act({ run_id: 'mkt-cloud-20261113T150101Z', app: 'x', item: 'guides' }), [p], events, { now: MIDDAY }), [], 'a full run is unchanged');
});

test('lifetime downloads count each day once and earlier months from the monthly rows', () => {
  const daily = { '2026-10-15': { first: 2 }, '2026-10-16': { first: 1 }, '2026-11-01': { first: 4 } };
  const monthly = { '2026-08-01': { first: 10 }, '2026-09-01': { first: 5 }, '2026-10-01': { first: 9 }, '2026-11-01': { first: 4 } };
  const ongoing = { '2026-11-01': { first: 3 }, '2026-11-02': { first: 6 } };
  // days: 2 + 1 + 4 (the snapshot wins 11-01) + 6 = 13; August and September 15; October's monthly 9 holds 6 the days miss
  assert.deepEqual(lifetimeDownloads(daily, monthly, ongoing), { downloads: 13 + 15 + 6, from: '2026-08', through: '2026-11-02', days: 4, monthsBeforeDays: 3 });
  // no snapshot yet: only the days the daily pulls hold
  assert.deepEqual(lifetimeDownloads({}, {}, ongoing), { downloads: 9, from: '2026-11-01', through: '2026-11-02', days: 2, monthsBeforeDays: 0 });
  // a monthly figure smaller than its known days adds nothing (never subtracts)
  assert.equal(lifetimeDownloads({ '2026-10-15': { first: 5 } }, { '2026-10-01': { first: 3 } }).downloads, 5);
  assert.deepEqual(lifetimeDownloads(), { downloads: 0, from: null, through: null, days: 0, monthsBeforeDays: 0 });
});

test('lifetime keeps the saved snapshot once Apple stops serving it', () => {
  const metrics = [
    { app: 'fud', source: 'asc-snapshot', days: { '2025-05-01': { first: 10 }, '2026-11-06': { first: 2 } } },
    { app: 'lob', source: 'asc-snapshot', days: { '2025-05-01': { first: 99 } } },
    { app: 'fud', source: 'asc-analytics', days: { '2026-11-06': { first: 2 }, '2026-12-31': { first: 1 } } },
  ];
  const saved = snapshotHistory(metrics, 'fud', null);
  assert.deepEqual(saved, { '2025-05-01': { first: 10 }, '2026-11-06': { first: 2 } });
  assert.equal(lifetimeDownloads(saved, {}, mergedDays(metrics, 'fud')).downloads, 13);
  // A day Apple still serves wins over the saved copy.
  assert.equal(snapshotHistory(metrics, 'fud', { '2026-11-06': { first: 3 } })['2026-11-06'].first, 3);
  assert.deepEqual(snapshotHistory(metrics, 'pipsqueak', null), {});
});

test('launches sets store first opens beside Apple downloads per day, and judges agreement from the first report', async () => {
  const { launchDays, launchAgreement } = await import('../../skills/app-marketing/scripts/marketing.mjs');
  const profiles = [{ id: 'plenty', stage: 'live', appStoreId: '1' }, { id: 'quiet', stage: 'live', appStoreId: '2' }, { id: 'web', stage: 'live' }];
  const report = { today: '2026-11-25', first: '2026-11-21', rows: [
    { day: '2026-11-21', app: 'plenty', version: '1.1', platform: 'ios', channel: 'store', n: 4 },
    { day: '2026-11-22', app: 'plenty', version: '1.1', platform: 'ipados', channel: 'unknown', n: 3 },
    { day: '2026-11-22', app: 'plenty', version: '1.1', platform: 'ios', channel: 'testflight', n: 2 },
    { day: '2026-11-23', app: 'plenty', version: '1.1', platform: 'ios', channel: 'debug', n: 1 },
    { day: '2026-10-01', app: 'plenty', version: '1.0', platform: 'ios', channel: 'store', n: 50 }] };
  const metrics = [{ app: 'plenty', source: 'asc-analytics', days: { '2026-11-20': { first: 9 }, '2026-11-21': { first: 4 }, '2026-11-22': { first: 4 } } }];
  const [plenty, quiet] = launchDays(report, profiles, metrics, 7);
  assert.deepEqual(plenty.days['2026-11-22'], { firstOpens: 3, testflight: 2, debug: 0, appleDownloads: 4 });
  assert.equal(plenty.days['2026-11-23'].debug, 1);
  assert.equal(plenty.days['2026-11-24'].appleDownloads, undefined, 'a day Apple has not read is not zero');
  const a = launchAgreement(plenty);
  assert.deepEqual([a.since, a.days, a.firstOpens, a.appleDownloads, a.within], ['2026-11-21', 2, 7, 8, true], 'the 20th is before the first report and does not count');
  assert.deepEqual(launchAgreement(quiet), { since: null, days: 0, firstOpens: 0, appleDownloads: 0, ratio: null, within: null });
  assert.equal(launchAgreement({ days: { '2026-11-21': { firstOpens: 1, testflight: 0, debug: 0, appleDownloads: 4 } } }).within, false);
});

test('launches leave out App Review opens and start at the first released version with the count', async () => {
  const { launchDays, launchAgreement } = await import('../../skills/app-marketing/scripts/marketing.mjs');
  const row = (day, version, n) => ({ day, app: 'importron', version, platform: 'ios', channel: 'store', n });
  const report = { today: '2026-12-20', rows: [row('2026-12-11', '1.0.2', 1), row('2026-12-17', '1.0.2', 2), row('2026-12-18', '1.0.2', 3), row('2026-12-18', '1.0.3', 1)] };
  const lookup = (at, version) => ({ at: `${at}T13:36:00.000Z`, app: 'importron', source: 'itunes-lookup', values: { version } });
  const metrics = [lookup('2026-12-11', '1.0.1'), lookup('2026-12-17', '1.0.2'), lookup('2026-12-18', '1.0.2'),
    { app: 'importron', source: 'asc-analytics', days: { '2026-12-14': { first: 4 }, '2026-12-16': { first: 1 }, '2026-12-17': { first: 1 }, '2026-12-18': { first: 3 } } }];
  const [entry] = launchDays(report, [{ id: 'importron', stage: 'live', appStoreId: '1' }], metrics);
  assert.deepEqual([entry.days['2026-12-11'].firstOpens, entry.days['2026-12-11'].prerelease], [0, 1], '1.0.2 was in review on the 11th');
  assert.deepEqual([entry.days['2026-12-18'].firstOpens, entry.days['2026-12-18'].prerelease], [3, 1], '1.0.3 was never seen in the store');
  const a = launchAgreement(entry);
  assert.deepEqual([a.since, a.days, a.firstOpens, a.appleDownloads, a.within], ['2026-12-16', 3, 5, 5, true], 'the 14th, when the live version lacked the count, is left out');
});

test('historySummary groups history by month, source and territory, daily before monthly', () => {
  const days = {
    '2025-05-01': { first: 3, sources: { 'App Store search': 2, 'Web referrer': 1 }, territories: { US: 3 } },
    '2025-05-20': { first: 2, sources: { 'App Store search': 2 }, territories: { GB: 2 } },
    '2026-11-02': { first: 1, sources: { 'App referrer': 1 }, territories: { FR: 1 } }
  };
  const monthly = {
    '2025-04-01': { first: 4, sources: { 'App Store browse': 4 }, territories: { US: 4 } },
    '2025-05-01': { first: 99, sources: { 'App Store search': 99 } } // a month the days cover is not counted twice
  };
  const discovery = { '2025-05-01': { impressions: 1000, pageViews: 30 }, '2025-05-02': { impressions: 500, pageViews: 5 } };
  const h = historySummary(days, monthly, discovery);
  assert.deepEqual(h.months.map(m => [m.month, m.first, m.daily]), [['2025-04', 4, false], ['2025-05', 5, true], ['2026-11', 1, true]]);
  assert.deepEqual(h.months.map(m => m.monthly), [true, false, false]);
  assert.equal(h.total.first, 10);
  assert.deepEqual(h.total.sources, { 'App Store browse': 4, 'App Store search': 4, 'Web referrer': 1, 'App referrer': 1 });
  assert.deepEqual(h.total.territories, { US: 7, GB: 2, FR: 1 });
  assert.equal(h.months[1].impressions, 1500);
  assert.equal(h.total.pageViews, 35);
  assert.deepEqual(historySummary(), { months: [], total: { first: 0, sources: {}, territories: {}, impressions: 0, pageViews: 0 } });
});

test('a page missing from a cut path list is "at most", and 0 only when the list is complete', () => {
  const app = profile({ id: 'lob', experiments: [{ id: 'clock', url: 'https://astrojams-apps.vercel.app/lob/shell-clock/', judge: '2026-12-22' }] });
  const paths = Array.from({ length: 40 }, (_, i) => ({ site: 'astrojams', path: `/p${i}`, n: i < 30 ? 9 : 2 }));
  const report = { today: '2026-12-22', rows: [], paths };
  const [cut] = experimentVisits(report, [app]);
  assert.equal(cut.pageViews28, null);
  assert.equal(cut.pageViews28AtMost, 4, 'two spellings of the page can each hide as many opens as the last row');
  assert.equal(experimentVisits({ ...report, pathsComplete: true }, [app])[0].pageViews28, 0);
  assert.equal(experimentVisits({ ...report, paths: paths.slice(0, 5) }, [app])[0].pageViews28, 0, 'a short list was never cut');
  assert.equal(experimentVisits({ ...report, paths: [...paths, { site: 'astrojams', path: '/lob/shell-clock', n: 3 }] }, [app])[0].pageViews28, 3);
});

test('outside audiences remain due independently of the catalog, mail and experiment clocks', () => {
  const p = profile({ backlog: [], experiments: [experiment()], stopped: {pitches:{since:'2026-11-01',evidence:'paused'}} });
  const events = [event({app:'x',item:'invent',experiment:'e1',ts:ago(1)})];
  const ids = (rows, options={}) => rank([p], rows, {runner:'cloud',now:NOW,...options}).map(i=>i.id);
  assert.deepEqual(ids(events), ['discover']);
  assert.deepEqual(ids(events, {runner:'mac'}), []);
  assert.ok(!ids(events, {pass:'reply'}).includes('discover'));
  const scan = event({app:'x', item:'discover', channel:'discovery', ts:ago(1)});
  assert.deepEqual(ids([...events,scan]), []);
  assert.deepEqual(ids([...events,{...scan,ts:ago(7)}]), ['discover']);
  assert.deepEqual(ids([...events,{...scan,status:'deferred',retry_after:ago(-1)}]), []);
  assert.deepEqual(ids([...events,{...scan,status:'deferred',retry_after:ago(0)}]), ['discover']);
});

test('an outlet name or unsent idea cannot pass as a submitted story', () => {
  const data = { audience:'parents',story:'a test changed the game',proof:'docs/facts.md',fit:'same question for parents',
    example:'https://example.org/review',route:'https://example.org/ideas',alternative:'family workshops',
    next:'check replies on Thursday',decision:'submitted' };
  const scan = (discovery, extra={}) => eventProblems(event({app:'x',item:'discover',discovery,...extra}));
  assert.ok(scan({}).length);
  assert.ok(scan(data).length);
  assert.ok(scan({...data,receipt:'https://example.org/ideas'}, {experiment:'e1'}).length);
  assert.deepEqual(scan({...data,receipt:'marketing/submissions/story-game.jsonl'}, {experiment:'e1'}), []);
  assert.ok(scan({...data,decision:'handoff',reason:'browser'}).length);
  assert.deepEqual(scan({...data,decision:'handoff',reason:'browser',item:'submit-game'}), []);
  assert.ok(scan({...data,decision:'no-fit'}).length);
  assert.deepEqual(scan({...data,decision:'no-fit',reason:'requires a paid listing'}), []);
});

test('discovery checks both ends of a handoff and ties submission to this product and trial', async t => {
  const { appendEvent } = await import('../../skills/app-marketing/scripts/marketing.mjs');
  const { mkdtempSync, mkdirSync, writeFileSync, rmSync } = await import('node:fs');
  const { tmpdir } = await import('node:os');
  const root = mkdtempSync(tmpdir() + '/story-');
  t.after(() => rmSync(root, {recursive:true,force:true}));
  mkdirSync(root + '/marketing/apps', { recursive:true });
  mkdirSync(root + '/marketing/submissions');
  const receipt = 'marketing/submissions/story-x.jsonl';
  const app = profile({ id:'x',appStoreId:'123',experiments:[{id:'trial',receipt}],backlog:[{runner:'mac',id:'desk'}] });
  writeFileSync(root + '/marketing/apps/x.json', JSON.stringify(app));
  const data = { audience:'listeners',story:'a different sound',proof:'maker notes',fit:'audio show',
    example:'https://example.org/show',route:'https://example.org/form',alternative:'radio',
    next:'review in a week',decision:'submitted',receipt };
  const log = (d, experiment='trial') => appendEvent(root, {run_id:'r',agent:'t',event:'action',status:'ok',
    app:'x',item:'discover',channel:'discovery',experiment,discovery:d});
  const hand = { ...data,decision:'handoff',item:'missing',reason:'browser' };
  assert.throws(() => log(hand), /missing Mac handoff/);
  log({...hand,item:'desk'});
  assert.throws(() => log(data,'other'), /missing experiment/);
  assert.throws(() => log(data), /no acknowledged receipt/);
  const id = {job:'job',slot:'slot',effect:'story-x',scope:'desk',host:'example.org'};
  const save = (object,acknowledged) => writeFileSync(root + '/' + receipt, [
    {...id,stage:'prepared',object},{...id,stage:'response',status:200},{...id,stage:'decision',acknowledged}
  ].map(r=>JSON.stringify(r)).join('\n') + '\n');
  save('123',null);
  assert.throws(() => log(data), /no acknowledged receipt/);
  save('456',true);
  assert.throws(() => log(data), /no acknowledged receipt/);
  save('123',true);
  log(data);
});

test('only first downloads contribute to shown campaign counts, even without a web referrer',()=>{
  const header='Date\tDownload Type\tSource Type\tCampaign\tCounts';
  const a='2026-12-31\tFirst-time download\tUnavailable\tweb-fud-meal1-a\t6';
  const b='2026-12-31\tRedownload\tWeb referrer\tweb-fud-meal1-b\t10';
  const noise='2026-12-31\tFirst-time download\tUnavailable\tother\t3';
  assert.deepEqual(referrerRows([header,a,b,noise].join('\n')).days,{'2026-12-31':{campaigns:{'web-fud-meal1-a':6}}});
  assert.deepEqual(referrerRows([header,b,noise].join('\n')).days,{});
});
