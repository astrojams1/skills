import test from 'node:test';
import assert from 'node:assert/strict';
import { makeLineups, verdict, FAIL_AT, normalize } from '../../skills/voice-check/scripts/lineup.mjs';

const samples = ['a one', 'b two', 'c three', 'd four', 'e five', 'f six'];

test('each lineup hides the draft once among four samples', () => {
  const ls = makeLineups(samples, 'THE DRAFT', { lineups: 3, seed: 5 });
  assert.equal(ls.length, 3);
  for (const l of ls) {
    assert.equal(l.text.match(/=== Email \d+ ===/g).length, 5);
    assert.equal(l.text.split('THE DRAFT').length - 1, 1);
    assert.match(l.text, new RegExp(`=== Email ${l.draftAt} ===\\nTHE DRAFT`));
  }
});

test('a confident pick of the draft fails; a low or wrong pick passes', () => {
  assert.equal(verdict([2, 4], [{ pick: 2, confidence: FAIL_AT }, { pick: 1, confidence: 90 }]).pass, false);
  assert.equal(verdict([2, 4], [{ pick: 2, confidence: FAIL_AT - 5 }, { pick: 1, confidence: 90 }]).pass, true);
});

test('a missing judge answer is not a pass', () => {
  const v = verdict([2, 4], [{ pick: 1, confidence: 30 }, null]);
  assert.equal(v.pass, false);
  assert.equal(v.missing, true);
});

test('too few samples is an error, not a weak lineup', () => {
  assert.throws(() => makeLineups(['x', 'y'], 'draft'));
});

test('hard wraps inside a paragraph are removed from samples and draft alike', () => {
  assert.equal(normalize('Hey Sam,\r\n\r\nThanks for the\r\nnote. See you\nFriday.\n\nJames'), 'Hey Sam,\n\nThanks for the note. See you Friday.\n\nJames');
  const ls = makeLineups(['one\ntwo', 'three\nfour', 'five six', 'seven\neight'], 'draft\nline', { lineups: 1, seed: 3 });
  assert.doesNotMatch(ls[0].text.replace(/=== Email \d+ ===\n/g, ''), /\w\n\w/);
});

import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

test('controls match form, exclude normalized duplicates and stay disjoint with enough references', () => {
  const controls = Array.from({length: 8}, (_, i) => 'Hey person ' + i + '?');
  const ls = makeLineups([...controls, 'Hey\nneighbor?', 'different', ...controls], 'Hey neighbor?', {seed:4});
  const all = ls.map(l => l.text).join('\n');
  for (const message of controls) assert.equal(all.split(message).length - 1, 1);
  assert.equal(all.includes('different'), false);
  assert.throws(() => makeLineups(['a', 'b', 'c', 'c', 'a'], 'a'));
});

test('bad picks, missing answers and one lineup never authorize a pass', () => {
  const ok = {pick: 1, confidence: 10};
  for (const j of [{pick: 0}, {pick: 6}, {pick: 1.5}, {pick: '1'}, {confidence: null},
                   {confidence: NaN}, {confidence: false}, {confidence: 101}, {confidence: -1}]) {
    assert.equal(verdict([1, 3], [ok, {...ok, ...j}]).pass, false);
  }
  assert.equal(verdict([1], [ok]).pass, false);
});

test('a caught first answer requests a rewrite, partial or stale evidence never passes', t => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'voice-'));
  t.after(() => fs.rmSync(dir, {recursive:true, force:true}));
  const file = name => path.join(dir, name);
  const cli = fileURLToPath(new URL('../../skills/voice-check/scripts/lineup.mjs', import.meta.url));
  const run = (...args) => spawnSync(process.execPath, [cli, ...args, '--out', dir], {encoding:'utf8'});
  fs.writeFileSync(file('samples'), JSON.stringify(samples));
  fs.writeFileSync(file('draft'), 'test text');
  const make = () => run('make', '--samples', file('samples'), '--draft', file('draft'));
  assert.equal(make().status, 0);
  assert.notEqual(make().status, 0);
  const [pick] = JSON.parse(fs.readFileSync(file('key.json')));
  const judge = (i,j) => fs.writeFileSync(file('judge-' + i + '.json'), JSON.stringify(j));
  const answer = {pick, confidence: FAIL_AT, phrases: ['imaginary'], reason: 'odd jump'};
  judge(1, answer);
  assert.equal(run('score').status, 2);
  judge(1, {...answer, phrases:['test text']});
  assert.equal(run('score').status, 1);
  judge(1, {pick, confidence: 30});
  judge(2, {pick: 1, confidence: 20});
  assert.equal(run('score').status, 0);
  fs.appendFileSync(file('lineup-1.txt'), 'changed');
  assert.notEqual(run('score').status, 0);
});
