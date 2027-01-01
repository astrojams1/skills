import test from 'node:test';
import assert from 'node:assert/strict';
import { commentCounts, retentionCurve, retentionQuery } from '../../skills/youtube-growth/scripts/yt-api.mjs';

test('ask for one watch curve on its own, without metrics that can hide it', () => {
  const q = new URL(retentionQuery('one_video-1', '2026-12-29')).searchParams;
  assert.equal(q.get('ids'), 'channel==MINE');
  assert.equal(q.get('filters'), 'video==one_video-1');
  assert.equal(q.get('dimensions'), 'elapsedVideoTimeRatio');
  assert.equal(q.get('metrics'), 'audienceWatchRatio');
  assert.equal(q.get('endDate'), '2026-12-29');
  assert.throws(() => retentionQuery('a,b'), /one video/);
});

const columnHeaders = [{ name: 'audienceWatchRatio' }, { name: 'elapsedVideoTimeRatio' }];
test('match times to reported intervals, preserving gaps, zeros and replays', () => {
  const report = { columnHeaders, rows: [[0, 1], [1.25, 0.01], [0.83, 0.51]] };
  assert.deepEqual(retentionCurve(report, 8.5).points, [
    { endRatio: 0.01, startSec: 0, endSec: 0.085, watchRatio: 1.25 },
    { endRatio: 0.51, startSec: 4.25, endSec: 4.335, watchRatio: 0.83 },
    { endRatio: 1, startSec: 8.415, endSec: 8.5, watchRatio: 0 },
  ]);
  assert.deepEqual(retentionCurve(report).points[0], {
    endRatio: 0.01, startSec: null, endSec: null, watchRatio: 1.25,
  });
  assert.deepEqual(retentionCurve({ columnHeaders }).points, []);
  assert.throws(() => retentionCurve({ columnHeaders, rows: [[0.6, null]] }), /time/);
  assert.throws(() => retentionCurve({ columnHeaders, rows: [[null, 0.2]] }), /watch ratio/);
});

test('count every page of top-level threads even after a reply, without assuming the author', async () => {
  const thread = value => ({ snippet: { topLevelComment: { snippet: {
    authorChannelId: value ? { value } : undefined,
  } }, totalReplyCount: 3 } });
  let calls = 0;
  const counts = await commentCounts('film', 'us', async url => {
    const q = new URL(url).searchParams;
    assert.equal(q.get('videoId'), 'film');
    assert.equal(q.get('part'), 'snippet');
    if (++calls === 1) return { items: [thread('us'), thread('guest')], nextPageToken: 'A+B' };
    assert.equal(q.get('pageToken'), 'A+B');
    return { items: [thread('guest'), thread()] };
  });
  assert.equal(calls, 2);
  assert.deepEqual(counts, { channel: 1, audience: 2, unknown: 1 });
  await assert.rejects(commentCounts('film', null), /channel ID/);
  await assert.rejects(commentCounts('film', 'us', async () => { throw Error('private'); }), /private/);
});
