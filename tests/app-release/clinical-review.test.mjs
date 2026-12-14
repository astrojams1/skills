import test from 'node:test';
import assert from 'node:assert/strict';
import { clinicalReviewAdvice } from '../../skills/app-release/scripts/asc.mjs';

const clinical = { 'com.apple.developer.healthkit.access': 'health-records' };

test('a Clinical Health Records rejection calls for reading the message even with existing notes', () => {
  for (const value of ['health-records', ['health-records']]) {
    const advice = clinicalReviewAdvice({ 'com.apple.developer.healthkit.access': value }, 'REJECTED');
    assert.match(advice, /If Apple asks/);
    assert.match(advice, /2\.1/);
    assert.match(advice, /who can access/);
    assert.match(advice, /reply/);
    assert.doesNotMatch(advice, /submit --confirm/);
  }
});

test('ordinary HealthKit use and other review states do not trigger clinical rejection advice', () => {
  for (const entitlements of [undefined, {}, { 'com.apple.developer.healthkit': true },
    { 'com.apple.developer.healthkit.access': ['other'] }]) {
    assert.equal(clinicalReviewAdvice(entitlements, 'REJECTED'), null);
  }
  assert.equal(clinicalReviewAdvice(clinical, 'WAITING_FOR_REVIEW'), null);
});
