// Exercise the sender decision functions only. Nothing loads a mail client or a real address.
import { execFileSync } from 'node:child_process';
import { stripTypeScriptTypes } from 'node:module';
import vm from 'node:vm';
import assert from 'node:assert/strict';

const modules = [
  ['money-coaching', 'lib/mailbox-budget.ts', 'PERSONAL_GMAIL_COLD_CEILING'],
  ['vegas-microworks', 'lib/mailbox-budget.js', 'PERSONAL_GMAIL_COLD_CEILING'],
  ['pipsqueak', 'website/api/_outreach-budget.js', 'OWN_CEILING'],
  ['app-sites', 'packages/pitches/mailbox-budget.mjs', null],
];

function load(source, override) {
  let code = source.replace(/^export /gm, '');
  for (const [name, value] of Object.entries(override)) {
    const pattern = new RegExp('const ' + name + ' = [0-9]+;');
    assert.match(code, pattern);
    code = code.replace(pattern, 'const ' + name + ' = ' + value + ';');
  }
  // No imports, environment, filesystem, message transport or process in the decision context.
  return vm.runInNewContext(code + '\n;({gate})', {}, { timeout: 300 });
}

function decide(rules, n, total = n, lastHour = 0, extra = {}) {
  return rules.gate({ address: 'fixture' + '@' + 'gmail.com', rolling24h: total, lastHour, lastSentAt: null },
    { now: Date.parse('2026-12-09T18:00:00Z'), own: { cold24h: n, lastHour }, ...extra });
}

const result = {};
for (const [repo, path, key] of modules) {
  try {
    const git = (...args) => execFileSync('git', ['-C', '/Volumes/ssd/code/' + repo, ...args],
      { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
    const ref = git('rev-parse', 'origin/main').trim();
    let source = git('show', ref + ':' + path);
    if (path.endsWith('.ts')) source = stripTypeScriptTypes(source);
    const normal = load(source, {});
    const row = result[repo] = { ref: ref.slice(0, 12) };
    if (!key) {
      row.personalCold = decide(normal, 0).ok;
      row.reply = decide(normal, 0, 0, 0, { kind: 'reply' }).ok;
      assert.equal(row.personalCold, false);
      assert.equal(row.reply, true);
    } else {
      const limit = Number(source.match(new RegExp('const ' + key + ' = ([0-9]+)'))[1]);
      const lifted = load(source, { [key]: limit + 5 });
      row.dailyLimit = limit;
      row.below = decide(normal, limit - 1).ok;
      row.atLimit = decide(normal, limit).ok;
      row.withTestOverride = decide(lifted, limit, limit, 0, { ceiling: limit + 5 }).ok;
      row.providerBlockHonored = !decide(lifted, 0, 0, 0, { blocked: Date.parse('2026-12-10T18:00:00Z') }).ok;
      const sharedKey = repo === 'pipsqueak' ? 'BACKSTOP' : 'PERSONAL_GMAIL_BACKSTOP';
      const shared = Number(source.match(new RegExp('const ' + sharedKey + ' = ([0-9]+)'))[1]);
      row.sharedLimit = shared;
      row.sharedHold = decide(normal, 0, shared).why;
      row.sharedTestOverride = decide(load(source, { [sharedKey]: shared + 1 }), 0, shared).ok;
      row.normalRestored = !decide(load(source, {}), 0, shared).ok && !decide(normal, limit).ok;
      assert.ok(row.sharedTestOverride && row.normalRestored);
      row.unknownCountHeld = !decide(normal, 0, 0, 0, { own: null }).ok;
      if (repo === 'pipsqueak') {
        row.hourHold = decide(normal, 2, 2, 2).why;
        row.hourOverride = decide(load(source, { OWN_HOUR: 3 }), 2, 2, 2).ok;
        assert.equal(row.hourHold, 'hour pace');
        assert.equal(row.hourOverride, true);
      }
      assert.ok(row.below && !row.atLimit && row.withTestOverride && row.providerBlockHonored &&
                row.unknownCountHeld && row.sharedHold === 'mailbox backstop');
    }
    row.passed = true;
  } catch (error) {
    result[repo] = { ...result[repo], passed: false, failure: error.name };
    process.exitCode = 1;
  }
}
console.log(JSON.stringify(result, null, 2));
