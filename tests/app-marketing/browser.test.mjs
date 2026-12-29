import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { browserEnd, reconcileNative } from '../../skills/app-marketing/scripts/browser.mjs';
import { appendEvent } from '../../skills/app-marketing/scripts/marketing.mjs';
import { loadFamilies, logProblems, recurring } from '../../skills/app-marketing/scripts/problems.mjs';

function fixture(t, rows = []) {
  const dir = mkdtempSync(join(tmpdir(), 'browser-counts-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  writeFileSync(join(dir, 'browser.jsonl'), rows.map(r => JSON.stringify(r)).join('\n'));
  return dir;
}

const run_id = 'mkt-mac-shorts-20261221T164903Z';
const end = { event: 'end', run_id, status: 'ok', agent: 'codex', left_open: [] };
const none = {open:0,reuse:0,verify:0,recovery:0,prevented:0,waste:0,bridge:false,separate:false};

test('both Mac ends require evidence, including an explicit quiet stage', t => {
  const dir = fixture(t);
  for (const id of [run_id, 'mkt-mac-20261221T161949Z']) {
    assert.throws(() => appendEvent(dir, {...end, run_id:id}), /Mac end needs browser/);
  }
  assert.deepEqual(browserEnd({...end,browser:'none'}, [], dir), none);
  assert.throws(() => browserEnd({...end,browser:{open:-1}}, [], dir), /non-negative/);
});

test('merge the bridge and native counts without exposing page keys or counting another stage', t => {
  const dir = fixture(t, [{run_id:'earlier', kind:'open',key:'a'},
    ...['open','reuse','verify','prevented'].map(kind => ({run_id,kind,key:'b'}))]);
  assert.throws(() => browserEnd(end, [], dir), /browser_reason/);
  const row = browserEnd({...end,browser_reason:'uncertain save',
    browser:{open:1,reuse:0,verify:0,recovery:1,waste:0}}, [], dir);
  assert.deepEqual(row, {...none, bridge:true, open:2,reuse:1,verify:1,prevented:1,recovery:1});
});

test('even a successful extra open must enter the recurring problem tracker', t => {
  const dir = fixture(t, [{run_id:'earlier',kind:'open',key:'a'}, {run_id,kind:'open',key:'a'}]);
  const finding = {run_id, ts:'2026-12-21T16:59:47Z', event:'finding',status:'ok',
    problem:'browser-reopens', operation:'Opened the editor twice'};
  assert.throws(() => browserEnd(end, [{...finding,run_id:'another'}], dir), /browser-reopens/);
  assert.equal(browserEnd(end, [finding], dir).waste, 1);
  const rows = recurring([finding], loadFamilies());
  assert.equal(rows.find(r => r.family === finding.problem).days, 1);
});

test('a successful recurrence after a landed repair reopens it and blocks a clean end', () => {
  const problem = 'browser-reopens';
  const events = [
    {event:'finding', status:'ok',run_id:'incident',ts:'2026-12-21T17:00:00Z',problem,operation:'Separate tabs'},
    {event:'finding', status:'ok',run_id:'incident',ts:'2026-12-21T18:00:00Z',problem,
      closes:'fixed',change:'skills#10',cause:'One session per read',check:'replayed'},
    {event:'finding', status:'ok',run_id,ts:'2026-12-22T17:00:00Z',problem,operation:'Reopened for selection'}
  ];
  const git = {refs:{'skills#10': Date.parse('2026-12-21T17:30:00Z')},commits:[],seen:{skills:true},floors:{}};
  const issues = logProblems({...end,ts:'2026-12-22T17:01:00Z'}, events, loadFamilies(), {git});
  assert.match(issues.join(' '), /browser-reopens is REOPENED/);
});

test('separate calls in carried jobs and fix stale core and Shorts counts', () => {
  const slot = '2026-12-28.0530', runner = 'mac', agent = 'claude';
  const start = {slot, runner, agent, run_id: 'mkt-mac-example', event:'start', ts:'13:32'};
  const core = {...start, ts:'13:43', event:'end', browser:'none'};
  reconcileNative(core, [start], () => ({stage:{open:1, reuse:2, repeated:0}}));
  assert.equal(core.browser.open, 1);
  assert.equal(core.browser.reuse, 2);
  const next = {...start, run_id, ts:'13:50'};
  const shorts = {...next, ts:'13:55', event:'end', browser:core.browser};
  const history = [{...core, slot:'other'}, start, core, next];
  reconcileNative(shorts, history, request => {
    assert.deepEqual(request, {slot,start:'13:50',end:'13:55',previous:'13:43'});
    return {stage:{open:0,reuse:0,repeated:0}, carried:{open:3,reuse:10,repeated:0}};
  });
  assert.equal(shorts.browser.open, 0);
  assert.equal(shorts.browser.reuse, 0);
  assert.equal(shorts.carried_browser.open, 3);
  assert.equal(shorts.carried_browser.reuse, 10);
  assert.equal(core.browser.open, 1);
  assert.equal(shorts.native_review, undefined);
});

test('preserve known recovery, flag uncertain reads and never count Codex as native Claude', () => {
  const start = {run_id:'mkt-mac-example',event:'start',slot:'2026-12-28.0530',ts:'13:30'};
  const row = {...start,event:'end',agent:'claude',ts:'13:42',browser:'none'};
  const replay = () => ({stage:{open:2,reuse:1,repeated:1}});
  reconcileNative(row, [start], replay);
  assert.equal(row.native_review, true);
  assert.equal(row.browser.open, 2);
  row.browser = {open:1,reuse:1,verify:1,recovery:0,waste:0};
  reconcileNative(row, [start], replay);
  assert.equal(row.native_review, undefined);
  assert.equal(row.browser.verify, 1);
  reconcileNative(row, [start], () => {throw Error('session missing')});
  assert.equal(row.native_review, true);
  const fallback = {...row,agent:'codex',browser:'none'};
  let called = false;
  reconcileNative(fallback, [start], () => {called = true});
  assert.equal(called, false);
});
