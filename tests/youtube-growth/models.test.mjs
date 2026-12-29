import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { productionRecord, modelReport } from '../../skills/youtube-growth/scripts/models.mjs';
import { uploadRequest } from '../../skills/youtube-growth/scripts/yt-api.mjs';

const hash = b => createHash('sha256').update(b).digest('hex');
function setup(t) {
  const dir = mkdtempSync(join(tmpdir(), 'model-report-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const put = (name, data) => writeFileSync(join(dir, name), JSON.stringify(data));
  const file = join(dir, 'cut.mp4');
  writeFileSync(file, 'first');
  const e = { id: 'one', file, scriptReview: join(dir, 'script.json'), designReview: join(dir, 'design.json') };
  const receipt = { episode: e.id, sha256: hash('first'), model: 'maker-a' };
  return { e, put, receipt };
}

test('match the master and episode, and leave drift or conflicts unattributed', t => {
  const { e, put, receipt } = setup(t);
  assert.equal(productionRecord(e), null);
  put('candidate.json', { ...receipt, episode: 'other' });
  assert.equal(productionRecord(e), null);
  put('candidate.json', receipt);
  assert.equal(productionRecord(e).maker, 'maker-a');
  assert.equal(productionRecord({ ...e, sha256: hash('old') }), null);
  assert.equal(productionRecord(e, Buffer.from('changed')).maker, null);
  put('model-roles.json', { ...receipt, maker: 'different', evidence: 'film log' });
  assert.equal(productionRecord(e).evidence, 'conflicting maker records');
});

test('retain the uploaded roles and final reviews, separate from public metadata', t => {
  const { e, put, receipt } = setup(t);
  put('model-roles.json', { ...receipt, maker: 'visuals-b', script: 'writer-a', sound: 'audio-c',
    reviewer: 'judge-d', trial: 'opening', workflow: 'v2', evidence: 'approved production notes' });
  put('script.json', { rounds: [{}, {}], final: { story: { scores: { hook: 8 } } } });
  put('design.json', { scores: { motion: 9 } });
  const production = productionRecord(e, Buffer.from('first'));
  assert.equal(production.maker, 'visuals-b');
  assert.equal(production.scriptRounds, 2);
  assert.equal(production.designRounds, null);
  assert.equal(production.storyScores.hook, 8);
  assert.equal(production.designScores.motion, 9);
  assert.equal(production.trial, 'opening');
  const video = { ...e, title: 'A demo', description: 'Watch the turn', tags: ['demo'], production };
  assert.deepEqual(uploadRequest(video), uploadRequest({ ...video, production: undefined }));
  writeFileSync(e.file, 'changed');
  const result = modelReport({ episodes: [video] }, { rows: [{ episode: 'one', outcome: 'weak' }] }, () => false);
  assert.equal(result.rows[0].record, 'upload');
  assert.equal(result.byTeam[0].roles.reviewer, 'judge-d');
  assert.equal(result.byTeam[0].roles.sound, 'audio-c');
});

test('group by the full team and workflow, retaining misses, real zeros and missing samples', () => {
  const episodes = ['a', 'b', 'c', 'd', 'e'].map(id => ({ id }));
  for (const e of episodes.slice(0, 4)) e.production = { maker: 'a', reviewer: e.id === 'c' ? 'b' : 'c', workflow: e.id === 'd' ? 'new' : 'old' };
  const rows = episodes.map(({ id }, i) => ({ episode: id, engagedViews: i * 4, viewedRate: i ? null : 0, outcome: i ? 'weak' : 'lifted' }));
  const result = modelReport({ episodes }, { rows, missing: ['other'] }, () => false);
  assert.equal(result.byTeam.length, 4);
  assert.deepEqual(result.byTeam[0].metrics.engagedViews, { n: 2, median: 2 });
  assert.deepEqual(result.byTeam[0].metrics.viewedRate, { n: 1, median: 0 });
  assert.deepEqual(result.byTeam[0].outcomes, { lifted: 1, weak: 1 });
  assert.equal(result.rows.at(-1).record, 'unknown');
  assert.deepEqual(result.missing, ['other']);
});

test('the same production model does not pool site leads with downloads', () => {
  const episodes = ['shop', 'game'].map(app => ({ id: app, app, production: { maker: 'same' } }));
  const rows = episodes.map(e => ({ episode: e.id, outcome: 'weak' }));
  const registry = { apps: { shop: { site: true }, game: { site: false } }, episodes };
  const result = modelReport(registry, { rows }, app => app.site);
  assert.deepEqual(result.byTeam.map(g => [g.goal, g.count]), [['site', 1], ['downloads', 1]]);
});
