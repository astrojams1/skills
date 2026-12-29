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
