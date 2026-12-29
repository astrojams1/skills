import { test } from 'node:test';
import assert from 'node:assert/strict';
import { loadFamilies, logProblems } from '../../skills/app-marketing/scripts/problems.mjs';

const end = left_open => ({ event: 'end', ts: '2026-12-29T15:00:00Z', run_id: 'mkt-owner-1', status: 'partial', left_open });
const entry = problem => ({ problem, issue: 'x', blocked_by: 'outside', needs: 'y' });

test('an end refuses a submission with no receipt as left open, since the gate already holds it', () => {
  const families = loadFamilies();
  assert.ok(logProblems(end([entry('submission-receipt-missing')]), [], families).some(p => /held map/.test(p)));
  assert.deepEqual(logProblems(end([entry('hn-posts-dead')]), [], families), []);
  assert.deepEqual(logProblems(end([]), [], families), []);
});

test('check accepts the ends written before the rule, since the ledger is append-only', () => {
  const old = { ...end([entry('submission-receipt-missing')]), ts: '2026-12-28T15:50:36.903Z' };
  assert.deepEqual(logProblems(old, [], loadFamilies()), []);
});

test('an invent item with every free route closed is a recorded wait, not a problem', () => {
  const line = { event: 'action', ts: '2026-12-29T16:00:00Z', app: 'rhythm', item: 'invent', status: 'deferred', blocked_by: 'outside', operation: 'No new test: both music desks have a human check.' };
  assert.deepEqual(logProblems(line, [], loadFamilies()), []);
});
