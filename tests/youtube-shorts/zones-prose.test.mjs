// youtube-shorts: the frame-pixel numbers the skill's prose quotes (SKILL.md and references/) match assets/zones.json,
// so a new measurement cannot leave a stale number in the text. SHORTS_SKILL_DIR points the check at another copy.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const skill = process.env.SHORTS_SKILL_DIR || fileURLToPath(new URL('../../skills/youtube-shorts/', import.meta.url));
const zones = JSON.parse(readFileSync(path.join(skill, 'assets/zones.json'), 'utf8'));
const docs = ['SKILL.md', ...readdirSync(path.join(skill, 'references')).filter(f => f.endsWith('.md')).map(f => `references/${f}`)];

// Each phrase the prose uses for a zone, and the numbers zones.json gives it. Line breaks are folded to spaces first.
export function phrases(z) {
  const zone = id => z.keepOut.find(k => k.id === id);
  const right = b => b.x + b.width, bottom = b => b.y + b.height;
  const centre = z.safe.x + z.safe.width / 2, mid = z.frame.width / 2, half = right(z.safe) - mid;
  return [
    ['the side crop', /x < (\d+) and x > (\d+)/g, [zone('crop-left').width, zone('crop-right').x]],
    ['the top band', /y < (\d+)/g, [bottom(zone('top'))]],
    ['the action rail', /x > (\d+), y > (\d+)/g, [zone('rail').x, zone('rail').y]],
    ['the title stack', /y > (\d+), x < (\d+)/g, [zone('stack').y, right(zone('stack'))]],
    ['the safe box', /x (\d+)–(\d+), y (\d+)–(\d+) \((\d+)×(\d+)\)/g,
      [z.safe.x, right(z.safe), z.safe.y, bottom(z.safe), z.safe.width, z.safe.height]],
    ['the room above the rail', /adds x (\d+)–(\d+) above y (\d+)/g, [right(z.safe), right(z.safeAboveRail), bottom(z.safeAboveRail)]],
    ['the margin', /clear every measured zone by at least (\d+) px/g, [z.margin]],
    ['the safe box middle', /middle is x (\d+), not (\d+)/g, [centre, mid]],
    ['a centred element', /limited to (\d+) px wide \(x (\d+)–(\d+)\)/g, [2 * half, mid - half, right(z.safe)]],
    ['centring on the safe box', /centred? on x (\d+)/g, [centre]],
    ['the top of the safe box', /Start supers at y (\d+)/g, [z.safe.y]],
    ['the right edge below the rail', /must end by x (\d+)/g, [right(z.safe)]],
    ['a device beside the rail', /should end by x (\d+)/g, [zone('rail').x]],
    ['the bottom of the safe box', /(?:readable below|clear) y (\d+)/g, [bottom(z.safe)]],
    ['the safe box width', /inside x (\d+)–(\d+)/g, [z.safe.x, right(z.safe)]]
  ];
}

export function problems(texts, z) {
  const found = [];
  for (const [what, pattern, want] of phrases(z)) {
    let seen = 0;
    for (const [file, raw] of Object.entries(texts)) {
      for (const m of raw.replace(/\s+/g, ' ').matchAll(pattern)) {
        seen++;
        const got = m.slice(1).map(Number);
        if (got.join() !== want.join()) {
          found.push(`${file}: "${m[0]}" gives ${what} as ${got.join(', ')}; assets/zones.json gives ${want.join(', ')}. Fix the prose, or change zones.json only with a new measurement.`);
        }
      }
    }
    if (!seen) found.push(`No doc states ${what} any more (${pattern}). If that is intended, drop it from this test.`);
  }
  return found;
}

const read = () => Object.fromEntries(docs.map(f => [f, readFileSync(path.join(skill, f), 'utf8')]));

test('every zone number the prose quotes matches assets/zones.json', () => {
  assert.deepEqual(problems(read(), zones), []);
});

test('a stale number in the prose is caught', () => {
  const texts = read();
  texts['references/safe-zone.md'] = texts['references/safe-zone.md'].replace('x 96–864', 'x 96–870');
  const found = problems(texts, zones);
  assert.equal(found.length, 1);
  assert.match(found[0], /the safe box as 96, 870/);
});
