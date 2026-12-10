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
