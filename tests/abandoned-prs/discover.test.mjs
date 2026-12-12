import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { lastActivity, searchQuery, triage } from '../../skills/abandoned-prs/scripts/discover.mjs';

const script = fileURLToPath(new URL('../../skills/abandoned-prs/scripts/discover.mjs', import.meta.url));
const scope = JSON.parse(readFileSync(new URL('../../skills/abandoned-prs/assets/scope.json', import.meta.url)));
const NOW = Date.parse('2026-11-08T12:00:00Z');
const daysAgo = (n) => new Date(NOW - n * 86400000).toISOString();

function pr(over = {}) {
  return {
    number: 1, state: 'OPEN', title: 'Fix it', url: 'https://github.com/astrojams1/app/pull/1', isDraft: false,
    createdAt: daysAgo(20), updatedAt: daysAgo(1), headRefName: 'fix/it', baseRefName: 'main',
    isCrossRepository: false, mergeable: 'MERGEABLE', mergeStateStatus: 'CLEAN', reviewDecision: null,
    author: { login: 'astrojams1', __typename: 'User' },
    repository: { nameWithOwner: 'astrojams1/app', viewerPermission: 'ADMIN', isArchived: false },
    labels: { nodes: [] }, comments: { nodes: [] }, reviews: { nodes: [] }, reviewThreads: { nodes: [] },
    commits: { nodes: [{ commit: { oid: 'abc', committedDate: daysAgo(10), statusCheckRollup: { state: 'SUCCESS' } } }] },
    ...over,
  };
}

const bucketOf = (p, state = {}) => {
  const out = triage([p], scope, state, NOW);
  return Object.keys(out).find((k) => out[k].length);
};

test('a quiet PR by the owner is a candidate', () => {
  assert.equal(bucketOf(pr()), 'candidate');
});

test('bot comments do not count as activity, people do', () => {
  const bot = { createdAt: daysAgo(1), author: { login: 'vercel', __typename: 'Bot' } };
  assert.equal(bucketOf(pr({ comments: { nodes: [bot] } })), 'candidate');
  const person = { createdAt: daysAgo(1), author: { login: 'astrojams1', __typename: 'User' } };
  assert.equal(bucketOf(pr({ comments: { nodes: [person] } })), 'active');
  assert.equal(lastActivity(pr({ comments: { nodes: [person] } })), daysAgo(1));
});

test('a fresh commit makes a PR active', () => {
  const commits = { nodes: [{ commit: { oid: 'abc', committedDate: daysAgo(2), statusCheckRollup: null } }] };
  assert.equal(bucketOf(pr({ commits })), 'active');
});

test('forks and strangers are never candidates', () => {
  assert.equal(bucketOf(pr({ isCrossRepository: true })), 'foreign');
  assert.equal(bucketOf(pr({ author: { login: 'stranger', __typename: 'User' } })), 'foreign');
  assert.equal(bucketOf(pr({ author: null })), 'foreign');
});

test('agent authors are trusted with or without the bot suffix', () => {
  assert.equal(bucketOf(pr({ author: { login: 'copilot-swe-agent[bot]', __typename: 'Bot' } })), 'candidate');
});

test('read-only access beats everything else', () => {
  const repository = { nameWithOwner: 'churnlabs/app', viewerPermission: 'READ', isArchived: false };
  assert.equal(bucketOf(pr({ repository })), 'noAuthority');
});

test('hold labels, titles and staging branches are held', () => {
  assert.equal(bucketOf(pr({ labels: { nodes: [{ name: 'Do-Not-Merge' }] } })), 'held');
  assert.equal(bucketOf(pr({ title: 'Load test, never merge' })), 'held');
  assert.equal(bucketOf(pr({ headRefName: 'staging/rig' })), 'held');
});

test('a draft alone is still a candidate', () => {
  assert.equal(bucketOf(pr({ isDraft: true })), 'candidate');
});

test('a saved decision skips the PR until something changes', () => {
  const saved = { decision: 'held', head: 'abc', reason: 'cost', recordedAt: daysAgo(7) };
  const key = 'astrojams1/app#1';
  assert.equal(bucketOf(pr(), { [key]: saved }), 'unchanged');
  assert.equal(bucketOf(pr(), { [key]: { ...saved, head: 'def' } }), 'candidate');
  assert.equal(bucketOf(pr(), { [key]: { ...saved, recordedAt: daysAgo(15) } }), 'candidate');
  const old = { ...saved, recordedAt: daysAgo(29) };
  const commits = { nodes: [{ commit: { oid: 'abc', committedDate: daysAgo(40), statusCheckRollup: null } }] };
  assert.equal(bucketOf(pr({ commits, createdAt: daysAgo(40) }), { [key]: old }), 'candidate');
});

test('a wait on a parent ends when its base moves or the parent closes', () => {
  const state = { 'astrojams1/app#1': { head: 'abc', baseHead: 'base1', recordedAt: daysAgo(7) } };
  const child = pr({ baseRefName: 'foundation', baseRefOid: 'old', baseRef: { target: { oid: 'base1' } } });
  const parent = pr({ number: 2, url: 'https://github.com/astrojams1/app/pull/2', headRefName: 'foundation' });
  assert.equal(triage([child, parent], scope, state, NOW).unchanged.length, 1);
  assert.equal(triage([{ ...child, baseRef: { target: { oid: 'base2' } } }, parent], scope, state, NOW).unchanged.length, 0);
  assert.equal(triage([child], scope, state, NOW).unchanged.length, 0);
});

test('the quietest PRs come first', () => {
  const older = pr({ number: 2, commits: { nodes: [{ commit: { oid: 'x', committedDate: daysAgo(18), statusCheckRollup: null } }] } });
  const out = triage([pr(), older], scope, {}, NOW);
  assert.deepEqual(out.candidate.map((c) => c.quietDays), [18, 10]);
});

test('record and forget edit the state file', () => {
  const file = join(mkdtempSync(join(tmpdir(), 'abandoned-prs-')), 'state.json');
  const run = (...args) => execFileSync(process.execPath, [script, ...args, '--state', file]);
  run('record', 'astrojams1/app#1', '--decision', 'held', '--head', 'abc', '--reason', 'cost hold');
  assert.equal(JSON.parse(readFileSync(file, 'utf8'))['astrojams1/app#1'].reason, 'cost hold');
  run('record', 'astrojams1/app#1', '--decision', 'blocked', '--head', 'abc', '--base-head', 'base1', '--reason', 'parent');
  assert.equal(JSON.parse(readFileSync(file, 'utf8'))['astrojams1/app#1'].baseHead, 'base1');
  assert.throws(() => run('record', 'nonsense', '--decision', 'merged', '--head', 'abc', '--reason', 'x'), /usage/);
  run('forget', 'astrojams1/app#1');
  assert.deepEqual(JSON.parse(readFileSync(file, 'utf8')), {});
});

test('discovery searches every open PR, however long it has been quiet', () => {
  assert.equal(scope.windowDays, null);
  assert.equal(searchQuery('astrojams1', scope.windowDays, NOW), 'is:pr is:open archived:false user:astrojams1');
  assert.match(searchQuery('astrojams1', 30, NOW), /updated:>=2026-10-09$/);
});

test('the weekly work list preserves decisions and the private snapshot preserves every row', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'abandoned-prs-weekly-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const old = new Date(Date.now() - 40 * 86400000).toISOString();
  const fresh = new Date().toISOString();
  const row = (number, fields = {}) => pr({
    number, url: `https://github.com/astrojams1/app/pull/${number}`, createdAt: old,
    commits: { nodes: [{ commit: { oid: 'abc', committedDate: old } }] }, ...fields,
  });
  const nodes = [
    row(1, { baseRefName: 'foundation' }), row(2),
    row(3, { isCrossRepository: true, headRefName: 'foundation' }), row(4, { title: 'On hold' }),
    row(5), row(6, { createdAt: fresh, headRefName: 'foundation' }),
    row(7, { headRefName: 'foundation', repository: { nameWithOwner: 'other/read', viewerPermission: 'READ' } }),
    row(8, { repository: { nameWithOwner: 'other/archived', isArchived: true } }),
  ];
  const saved = { decision: 'blocked', reason: 'upstream review', head: 'abc', recordedAt: fresh };
  writeFileSync(join(dir, 'state'), JSON.stringify({ 'astrojams1/app#5': saved }));
  writeFileSync(join(dir, 'scope'), JSON.stringify({ ...scope, maxWorkedPerRun: 1 }));
  const page = (nodes, pageInfo, issueCount = nodes.length) => JSON.stringify({ data: { search: { issueCount, nodes, pageInfo } } });
  writeFileSync(join(dir, 'page'), page(nodes, { hasNextPage: false }));
  writeFileSync(join(dir, 'gh'), '#!/bin/sh\ncat "$PR_PAGE"\n', { mode: 0o700 });
  const env = { ...process.env, PATH: `${dir}:${process.env.PATH}`, PR_PAGE: join(dir, 'page') };
  const run = (...args) => execFileSync(process.execPath, [
    script, '--scope', join(dir, 'scope'), '--state', join(dir, 'state'), ...args,
  ], { env, encoding: 'utf8', stdio: 'pipe' });
  const snapshot = join(dir, 'snapshot.json');
  const full = run();
  const list = JSON.parse(run('--snapshot', snapshot));
  assert.equal(readFileSync(snapshot, 'utf8'), full);
  assert.equal(statSync(snapshot).mode & 0o777, 0o600);
  assert.deepEqual(list, {
    since: null, candidate: [nodes[0].url],
    stacked: [{ url: nodes[0].url, base: 'foundation', basePullRequests: [nodes[5].url] }],
    held: [{ url: nodes[3].url, title: 'On hold', labels: [], branch: 'fix/it' }],
    unchanged: [{ url: nodes[4].url, decision: 'blocked', reason: 'upstream review' }],
    foreign: [{ url: nodes[2].url, author: 'astrojams1' }], active: 1, excluded: 1, noAuthority: 1, deferred: 1,
  });
  assert.throws(() => run('--snapshot', snapshot), /Snapshot already exists/);
  assert.equal(readFileSync(snapshot, 'utf8'), full);

  writeFileSync(join(dir, 'page'), page([], { hasNextPage: false }));
  const quiet = JSON.parse(run('--snapshot', join(dir, 'quiet.json')));
  assert.deepEqual(quiet.candidate, []);
  assert.deepEqual(quiet.stacked, []);
  const finalPage = { hasNextPage: false };
  const incomplete = join(dir, 'incomplete.json');
  for (const bad of [page(nodes, finalPage, nodes.length + 1), page([nodes[0], nodes[0]], finalPage),
    page([row(9, { state: 'MERGED' })], finalPage), page(nodes, { hasNextPage: true })]) {
    writeFileSync(join(dir, 'page'), bad);
    assert.throws(() => run('--snapshot', incomplete), /Incomplete GitHub search/);
    assert.equal(existsSync(incomplete), false);
  }
  // An open PR disappears between pages. Restart at the first page and keep the recovered set.
  writeFileSync(join(dir, 'page'), page(nodes, finalPage));
  writeFileSync(join(dir, 'page.first'), page([nodes[0]], { hasNextPage: true, endCursor: 'page-2' }, nodes.length + 1));
  writeFileSync(join(dir, 'gh'), `#!/bin/sh
case "$*" in *after=page-2*) cat "$PR_PAGE"; exit;; esac
if [ -f "$PR_PAGE.first" ]; then cat "$PR_PAGE.first"; rm "$PR_PAGE.first"; else cat "$PR_PAGE"; fi
`);
  const recovered = JSON.parse(run('--snapshot', join(dir, 'recovered.json')));
  assert.deepEqual(recovered, list);
  writeFileSync(join(dir, 'page'), page(nodes, { hasNextPage: true, endCursor: 'page-2' }));
  writeFileSync(join(dir, 'gh'), '#!/bin/sh\ncase "$*" in *after=page-2*) exit 1;; esac\ncat "$PR_PAGE"\n');
  const partial = join(dir, 'partial.json');
  assert.throws(() => run('--snapshot', partial));
  assert.equal(existsSync(partial), false);
});
