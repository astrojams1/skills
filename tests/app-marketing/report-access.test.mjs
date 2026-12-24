import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync, mkdirSync, writeFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
import {fetchReport, queueProof} from '../../skills/app-marketing/scripts/marketing.mjs';

test('reports use the private queue directly and recover from a different deployed revision', async t => {
  const root = mkdtempSync(join(tmpdir(), 'report-'));
  t.after(() => rmSync(root, {recursive: true, force: true}));
  const git = (...args) => execFileSync('git', ['-C', root, ...args], {encoding: 'utf8'}).trim();
  git('init', '-q');
  mkdirSync(join(root, 'marketing'));
  const path = join(root, 'marketing/pitches.jsonl');
  writeFileSync(path, 'deployed');
  git('add', 'marketing/pitches.jsonl');
  git('-c', 'user.name=Test', '-c', 'user.email=test@example.org', '-c', 'commit.gpgsign=false', 'commit', '-qm', 'fixture');
  const commit = git('rev-parse', 'HEAD');
  for (const endpoint of ['launch', 'visit']) {
    const url = 'https://example.org/api/' + endpoint + '?report=1&days=30';
    const calls = [];
    const request = async (requested, {headers}) => {
      assert.equal(requested, url);
      calls.push(headers.Authorization);
      return headers.Authorization === queueProof('deployed')
        ? Response.json({days: 30}) : Response.json({commit}, {status: 401});
    };
    const noToken = () => assert.fail('valid queue proof should suffice');
    writeFileSync(path, 'deployed');
    assert.deepEqual(await fetchReport(root, url, request, noToken), {days: 30});
    assert.deepEqual(calls, [queueProof('deployed')]);
    calls.length = 0;
    writeFileSync(path, 'new');
    assert.deepEqual(await fetchReport(root, url, request, noToken), {days: 30});
    assert.deepEqual(calls, [queueProof('new'), queueProof('deployed')]);
    const fallback = async (_, {headers}) => headers.Authorization === 'Bearer fake'
      ? Response.json({days: 30}) : Response.json({}, {status: 401});
    assert.deepEqual(await fetchReport(root, url, fallback, () => 'fake'), {days: 30});
    await assert.rejects(fetchReport(root, url, async () => Response.json({}, {status: 503}), noToken), /503/);
  }
});
