// docs.test.mjs
// The app-shorts instructions say what the code does: the review gates' criteria and bars, the numbers the rules
// quote, the guideline numbers other files cite, the rules every reviewer gets, and every pointer into these files.

import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import { join, dirname, resolve, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { STORY_CRITERIA, DESIGN_CRITERIA, STORY_MIN, STORY_MEAN, DESIGN_MIN, TITLE_VISIBLE, SCHEDULED_GRACE_MS, section, ruleItems }
  from '../../skills/app-shorts/scripts/shorts.mjs';

// ROOT may be pointed at a broken copy of the repository to prove these checks fail.
const ROOT = resolve(process.env.APP_SHORTS_DOCS_ROOT ?? join(dirname(fileURLToPath(import.meta.url)), '..', '..'));
const SKILL = join(ROOT, 'skills', 'app-shorts');
const read = (...p) => readFileSync(join(...p), 'utf8');
const SKIP = new Set(['.git', 'node_modules', 'ledger', '.claude', '.agents', '__pycache__']);

function* files(dir, exts) {
  for (const name of readdirSync(dir)) {
    if (SKIP.has(name)) continue;
    const path = join(dir, name);
    if (statSync(path).isDirectory()) yield* files(path, exts);
    else if (exts.some(e => name.endsWith(e))) yield path;
  }
}
const repoText = exts => [...files(ROOT, exts)].map(path => ({ path, rel: relative(ROOT, path), text: readFileSync(path, 'utf8') }));

// The numbered guidelines: { n: text of the item, with its continuation lines }.
function guidelines() {
  const out = new Map();
  let current = null;
  for (const line of read(SKILL, 'references', 'guidelines.md').split('\n')) {
    const m = line.match(/^(\d+)\.\s+(.*)/);
    if (m) { current = Number(m[1]); out.set(current, m[2]); continue; }
    if (current !== null && /^\s+\S/.test(line)) { out.set(current, `${out.get(current)} ${line.trim()}`); continue; }
    current = null;
  }
  return out;
}

test('the review gates in creative.md name the criteria and bars shorts.mjs enforces', () => {
  const creative = read(SKILL, 'references', 'creative.md').replace(/\s+/g, ' ');
  const shape = file => {
    const at = creative.indexOf(file);
    assert.ok(at >= 0, `creative.md must give the shape of ${file}`);
    const near = creative.slice(Math.max(0, at - 400), at + 400);
    const m = near.match(/"scores": \{ ([^}]+) \}/);
    assert.ok(m, `creative.md must list the scores in ${file}'s shape`);
    return m[1].split(',').map(s => s.trim());
  };
  assert.deepEqual(shape('qa/script-review.json'), STORY_CRITERIA,
    'creative.md\'s script-review scores must be the story criteria reviewProblems reads (shorts.mjs STORY_CRITERIA): change both together');
  assert.deepEqual(shape('qa/design-review.json'), DESIGN_CRITERIA,
    'creative.md\'s design-review scores must be the design criteria reviewProblems reads (shorts.mjs DESIGN_CRITERIA): change both together');
  const story = creative.match(/every story score is (\d+) or more with a mean of (\d+) or more/);
  assert.ok(story, 'creative.md, "The script gate" must state the story bar: every story score is N or more with a mean of M or more');
  assert.deepEqual(story.slice(1).map(Number), [STORY_MIN, STORY_MEAN], 'the story bar in creative.md must match STORY_MIN and STORY_MEAN in shorts.mjs');
  const design = creative.match(/every design score is (\d+) or more/);
  assert.ok(design, 'creative.md, "The reviewer panel" must state the design bar: every design score is N or more');
  assert.equal(Number(design[1]), DESIGN_MIN, 'the design bar in creative.md must match DESIGN_MIN in shorts.mjs');
  const zero = guidelines().get(0) ?? '';
  const g0 = zero.match(/every score (\d+) or more, mean (\d+) or more/);
  assert.ok(g0, 'guidelines.md 0 must state the story bar: every score N or more, mean M or more');
  assert.deepEqual(g0.slice(1).map(Number), [STORY_MIN, STORY_MEAN], 'guidelines.md 0 must match STORY_MIN and STORY_MEAN in shorts.mjs');
});

test('the numbers the rules quote are the numbers the code and data use', () => {
  const rules = section(read(SKILL, 'SKILL.md'), 'Rules').replace(/\s+/g, ' ');
  const g = guidelines();
  const title = (g.get(15) ?? '').match(/first (\d+) characters/);
  assert.ok(title && Number(title[1]) === TITLE_VISIBLE, `guidelines.md 15 must say "the first ${TITLE_VISIBLE} characters" (shorts.mjs TITLE_VISIBLE)`);
  assert.equal(SCHEDULED_GRACE_MS, 3600000);
  assert.match(rules, /scheduled more than an hour ahead/, 'SKILL.md Rules must say check fails a Short scheduled more than an hour ahead (shorts.mjs SCHEDULED_GRACE_MS)');
  const growth = JSON.parse(read(ROOT, 'skills', 'youtube-growth', 'assets', 'rules.json'));
  const views = rules.match(/Under (\d+) views is `weak`/);
  assert.ok(views && Number(views[1]) === growth.downloads.minViews, `SKILL.md Rules must say "Under ${growth.downloads.minViews} views is \`weak\`" (youtube-growth rules.json downloads.minViews)`);
  assert.match(rules, new RegExp(`verdict ${growth.downloads.windowHours} hours after`), `SKILL.md Rules must give the verdict at ${growth.downloads.windowHours} hours (rules.json downloads.windowHours)`);
  assert.match(rules, new RegExp(`A format with ${growth.decommission.formatStrikes} failed Shorts in a row`), `SKILL.md Rules must retire a format after ${growth.decommission.formatStrikes} failed Shorts (rules.json decommission.formatStrikes)`);
  assert.match((g.get(28) ?? '').replace(/\s+/g, ' '), new RegExp(`under ${growth.downloads.minViews} views`), `guidelines.md 28 must say under ${growth.downloads.minViews} views`);
});

test('the guidelines are numbered without gaps, each names its source, and each status is one of the four', () => {
  const g = guidelines();
  const numbers = [...g.keys()].sort((a, b) => a - b);
  const lines = (read(SKILL, 'references', 'guidelines.md').match(/^\d+\.\s/gm) ?? []).length;
  assert.equal(lines, numbers.length, 'guidelines.md repeats a number: each guideline keeps its own');
  assert.deepEqual(numbers, numbers.map((_, i) => i), 'guidelines.md must number its lines 0 to N with no gap: other files cite these numbers, so never renumber; add a new one at the next number');
  const experiments = new Set([...read(SKILL, 'ledger', 'experiments.md').matchAll(/^\| ([EF]\d+) \|/gm)].map(m => m[1]));
  for (const [n, text] of g) {
    assert.match(text, /_[^_]+_/, `guidelines.md ${n} must give its source in italics (_Owner's rule (date)._, _Platform fact._ ...)`);
    for (const m of text.matchAll(/Status: ([a-z]+)(?: \(([^)]*)\))?/g)) {
      assert.ok(['untested', 'testing', 'confirmed', 'refuted'].includes(m[1]), `guidelines.md ${n}: status "${m[1]}" must be untested, testing, confirmed or refuted`);
      if (m[1] === 'testing') {
        assert.ok(m[2], `guidelines.md ${n}: "testing" must name its experiment, as "testing (E3)"`);
        for (const id of m[2].split(',').map(s => s.trim())) assert.ok(experiments.has(id), `guidelines.md ${n}: experiment ${id} is not in ledger/experiments.md`);
      }
    }
  }
});

test('every guideline number cited anywhere in the skills names a guideline, and the cited ones keep their subject', () => {
  const g = guidelines();
  const max = Math.max(...g.keys());
  const bad = [];
  const cite = /guidelines?(?:\.md`?)?\s+(\d+)(?!\.\d)(?:\s+(?:to|and)\s+(\d+))?/g;
  let found = 0;
  for (const { rel, text } of repoText(['.md', '.mjs', '.js', '.json'])) {
    if (!rel.startsWith('skills/') && !rel.startsWith('docs/')) continue;
    if (rel.endsWith('research-2026-11.md')) continue;
    for (const m of text.matchAll(cite)) {
      found += 1;
      for (const n of [m[1], m[2]].filter(Boolean).map(Number)) if (n > max || !g.has(n)) bad.push(`${rel}: "${m[0]}" names no guideline`);
    }
  }
  assert.ok(found >= 10, `only ${found} guideline citations found: the citation pattern no longer matches how files cite guidelines`);
  assert.deepEqual(bad, [], 'a file cites a guideline number that guidelines.md lacks: restore the guideline or fix the citation');
  // Numbers other skills and scripts cite (youtube-growth, yt-api.mjs, posting.md), with the subject they expect.
  const cited = { 3: /seconds/, 15: /Title/, 16: /Description/, 18: /Tags/, 20: /made for kids/, 22: /first comment/, 23: /Related video/, 29: /TikTok/, 31: /No daily cap/ };
  for (const [n, subject] of Object.entries(cited)) assert.match(g.get(Number(n)) ?? '', subject, `guidelines.md ${n} is cited for ${subject}: keep it at that number`);
});

test('every reviewer gets each SKILL.md rule, and never the run rules', () => {
  const text = section(read(SKILL, 'SKILL.md'), 'Rules');
  assert.ok(text, 'SKILL.md must keep its "## Rules" heading: shorts.mjs rules prints it to every reviewer');
  assert.doesNotMatch(text, /Do all known work|Run rules/, 'the run rules leaked into the reviewer pack: keep the line "When a scheduled pass runs this skill" or "**Run rules" right before them (shorts.mjs section())');
  assert.match(text, /\*\*Every Short says how to find the app\.\*\*/, 'app-sites marketing profiles cite SKILL.md, Rules, "Every Short says how to find the app": keep that bold lead');
  const items = ruleItems(text);
  assert.ok(items.length >= 11, `SKILL.md Rules gives ${items.length} checklist items; an owner's rule changes only when he says so`);
  const make = section(read(SKILL, 'references', 'guidelines.md'), 'Make it');
  assert.ok(make, 'guidelines.md must keep its "## Make it" heading: shorts.mjs rules prints it to every reviewer');
  assert.ok(ruleItems(make).length >= 22, 'guidelines.md "Make it" must keep guidelines 0 to 21 on the rules checklist');
});

test('pointers to "app-shorts, A run, step N" name a step that still does that', () => {
  const run = section(read(SKILL, 'SKILL.md'), 'A run');
  const steps = new Map();
  let current = null;
  for (const line of run.split('\n')) {
    const m = line.match(/^(\d+)\.\s+(.*)/);
    if (m) { current = Number(m[1]); steps.set(current, m[2]); } else if (current !== null && /^\s+\S/.test(line)) steps.set(current, `${steps.get(current)} ${line.trim()}`);
  }
  const bad = [];
  let found = 0;
  for (const { rel, text } of repoText(['.md', '.mjs', '.js', '.json'])) {
    const lines = text.split('\n');
    lines.forEach((line, i) => {
      for (const m of line.matchAll(/app-shorts`?,\s*A run,\s*step (\d+)/g)) {
        found += 1;
        const step = steps.get(Number(m[1]));
        const context = `${lines[i - 1] ?? ''} ${line}`;
        if (!step) bad.push(`${rel}:${i + 1}: A run has no step ${m[1]}`);
        else if (/checklist/.test(context) && !/checklist/.test(step)) bad.push(`${rel}:${i + 1}: cites step ${m[1]} for the rules checklist, which that step no longer covers`);
      }
    });
  }
  assert.ok(found > 0, 'no "app-shorts, A run, step N" pointer found: the pattern no longer matches app-marketing\'s mac-pass.md');
  assert.deepEqual(bad, [], 'renumbered or moved a step of app-shorts "A run": fix the pointer or restore the step');
});

test('links from anywhere in the repository into app-shorts land on a file and heading', () => {
  const slug = h => h.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[*_`]/g, '').trim().toLowerCase().replace(/[^\p{L}\p{N}\- _]/gu, '').replace(/ /g, '-');
  const anchors = file => new Set(readFileSync(file, 'utf8').split('\n').filter(l => /^#{1,6}\s/.test(l)).map(l => slug(l.replace(/^#+\s*/, ''))));
  const bad = [];
  let found = 0;
  for (const { path, rel, text } of repoText(['.md'])) {
    for (const m of text.matchAll(/\]\(([^)\s]*app-shorts\/[^)\s]+\.md)(?:#([\w-]+))?\)/g)) {
      if (/^[a-z]+:/.test(m[1])) continue;
      found += 1;
      const dest = resolve(dirname(path), m[1]);
      if (!existsSync(dest)) bad.push(`${rel}: link to ${m[1]}: no such file`);
      else if (m[2] && !dest.includes(`${'/'}ledger/`) && !anchors(dest).has(m[2])) bad.push(`${rel}: link to ${m[1]}#${m[2]}: no such heading`);
    }
  }
  assert.ok(found > 0, 'no link into app-shorts found: the link pattern no longer matches docs/marketing-system.md');
  assert.deepEqual(bad, [], 'a link into app-shorts no longer lands: restore the heading or fix the link');
});
