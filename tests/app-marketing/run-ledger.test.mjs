import { mkdtempSync, mkdirSync, rmSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { appendEvent } from '../../skills/app-marketing/scripts/marketing.mjs';

for (const run_id of ['mkt-cloud-20261224T151002Z', 'mkt-mac-shorts-20261224T135400Z']) {
  test('each pass has its own check, even on a quiet day ' + run_id, t => {
    const root = mkdtempSync(join(tmpdir(), 'pass-'));
    t.after(() => rmSync(root, { recursive: true, force: true }));
    mkdirSync(join(root, 'marketing/apps'), { recursive: true });
    const log = (event, fields = {}) => appendEvent(root, {
      run_id, agent: 'claude', event, status: 'ok', ...fields,
    });
    const end = { browser: 'none', left_open: [], operation: 'Quiet pass' };
    log('start', { status: 'running' });
    log('finding', { operation: 'Queue empty' });
    log('verify', { run_id: 'another', operation: 'Checked another run' });
    assert.throws(() => log('end', end), /verify event/);
    log('verify', { operation: 'No due items on the queue read', evidence: { due: 0 } });
    const saved = log('end', end);
    assert.throws(() => log('end', end), /already ended/);
    log('end', { ...end, corrects: saved.ts, operation: 'Queue empty at the scheduled check' });
    const events = readFileSync(join(root, 'marketing/ledger.jsonl'), 'utf8').trim().split('\n').map(JSON.parse);
    assert.deepEqual(events.map(r => r.event), ['start','finding','verify','verify','end','end']);
  });
}
