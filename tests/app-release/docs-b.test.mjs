// The app-release references that point into code still match it: the standards catalog's doc anchors, the
// "Every release" promotion list, the app preview limits, the App Privacy confirmation window and every script
// command the references tell an agent to run. DOCS_B_ROOT points the checks at another checkout (for proving them).
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = resolve(process.env.DOCS_B_ROOT || join(dirname(fileURLToPath(import.meta.url)), '..', '..'));
const SKILL = join(ROOT, 'skills', 'app-release');
const read = path => readFileSync(join(SKILL, path), 'utf8');
const REFERENCES = ['verification', 'media', 'standards', 'accounts', 'config', 'privacy', 'promotion', 'android']
  .map(name => 'references/' + name + '.md');

// GitHub's anchor for each heading outside code fences, numbered like GitHub for repeats.
function anchors(markdown) {
  const seen = new Map();
  const out = new Set();
  let fence = false;
  for (const line of markdown.split('\n')) {
    if (/^\s*(```|~~~)/.test(line)) { fence = !fence; continue; }
    const match = !fence && /^#{1,6}\s+(.*?)\s*#*\s*$/.exec(line);
    if (!match) continue;
    const slug = match[1].replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[*_`]/g, '').trim().toLowerCase()
      .replace(/[^\p{L}\p{N}\- ]/gu, '').replace(/ /g, '-');
    const count = seen.get(slug) || 0;
    out.add(count ? slug + '-' + count : slug);
    seen.set(slug, count + 1);
  }
  return out;
}

// The section of a markdown file under one heading, up to the next heading of the same or higher level.
function section(markdown, heading) {
  const lines = markdown.split('\n');
  const start = lines.findIndex(line => new RegExp('^#{1,6}\\s+' + heading + '\\s*$').test(line));
  if (start < 0) return '';
  const level = /^#+/.exec(lines[start])[0].length;
  const end = lines.findIndex((line, index) => index > start && new RegExp('^#{1,' + level + '}\\s').test(line));
  return lines.slice(start, end < 0 ? undefined : end).join('\n');
}

test("every standards.json entry's doc anchor lands on a heading in its reference", () => {
  const catalog = JSON.parse(read('assets/standards.json'));
  const problems = [];
  for (const standard of catalog.standards) {
    const [file, anchor] = String(standard.doc || '').split('#');
    if (!file || !existsSync(join(SKILL, file))) problems.push(standard.id + ': doc ' + standard.doc + ' names no file');
    else if (anchor && !anchors(read(file)).has(anchor)) problems.push(standard.id + ': doc ' + standard.doc + ' names no heading in ' + file);
  }
  assert.deepEqual(problems, [], 'skills/app-release/assets/standards.json: fix each `doc`, or restore the heading it names (standards.mjs audit prints it as the spec to read)');
});

test('the "Every release" items asc.mjs refuses to submit without are the ones promotion.md and config.md name', async () => {
  const { PROMOTION_ITEMS } = await import(pathToFileURL(join(SKILL, 'scripts', 'asc.mjs')).href);
  const list = section(read('references/promotion.md'), 'Every release').toLowerCase();
  const promotionRow = read('references/config.md').split('\n').find(line => line.startsWith('| `promotion`')) || '';
  assert.ok(list, 'references/promotion.md needs its "## Every release" section: asc.mjs submit enforces that list');
  for (const item of PROMOTION_ITEMS) {
    assert.ok(list.includes(item.title.toLowerCase()), 'references/promotion.md "Every release" has no row for "' + item.title + '", which asc.mjs submit requires; add it or change PROMOTION_ITEMS');
    assert.ok(promotionRow.includes('`' + item.id + '`'), 'references/config.md `promotion` row does not name the waivable id `' + item.id + '`; list every PROMOTION_ITEMS id');
  }
});

test('app-preview.swift check holds the preview limits media.md names', () => {
  const swift = read('scripts/app-preview.swift');
  const media = section(read('references/media.md'), 'App preview video');
  const fix = ' Change references/media.md "App preview video" and scripts/app-preview.swift together.';
  assert.match(swift, /let durationRange = 15\.0\.\.\.30\.0/, 'app-preview.swift no longer checks 15 to 30 seconds.' + fix);
  assert.match(media, /15 to 30 seconds/, 'media.md no longer says previews run 15 to 30 seconds.' + fix);
  assert.match(swift, /let maxFrameRate = 30\.0/, 'app-preview.swift no longer caps the frame rate at 30 fps.' + fix);
  assert.match(media, /to 30 fps/, 'media.md no longer gives 30 fps as the top frame rate.' + fix);
  assert.match(swift, /let maxBytes = 500 \* 1024 \* 1024/, 'app-preview.swift no longer refuses a file over 500 MB.' + fix);
  assert.match(media, /500 MB/, 'media.md no longer gives the 500 MB limit.' + fix);
  assert.match(swift, /\["mov", "m4v", "mp4"\]/, 'app-preview.swift no longer checks the container.' + fix);
  assert.match(swift, /kAudioFormatMPEG4AAC/, 'app-preview.swift no longer requires AAC audio.' + fix);
  assert.match(swift, /mChannelsPerFrame != 2/, 'app-preview.swift no longer requires stereo audio.' + fix);
  assert.match(swift, /Guideline 2\.3\.4/, 'app-preview.swift no longer refuses a framed preview (Guideline 2.3.4).' + fix);
  const table = /let previewSizes[^\]]*?\[([\s\S]*?)\n\]/.exec(swift);
  assert.ok(table, 'app-preview.swift has no previewSizes table.' + fix);
  const sizes = [...table[1].matchAll(/\[(\d+), (\d+)\]/g)].map(match => match[1] + 'x' + match[2]);
  assert.ok(sizes.length >= 10, 'app-preview.swift previewSizes looks empty.' + fix);
  for (const size of new Set(sizes)) assert.ok(media.includes(size), 'media.md\'s preview size table lacks ' + size + ', which app-preview.swift accepts.' + fix);
});

test('privacy.md names the confirmation window the privacy-label gate uses', async () => {
  const { CONFIRMATION_DAYS } = await import(pathToFileURL(join(SKILL, 'scripts', 'lib', 'privacy-label.mjs')).href);
  assert.match(read('references/privacy.md'), new RegExp('for ' + CONFIRMATION_DAYS + ' days'),
    'references/privacy.md must say the gate accepts a `confirm` record for ' + CONFIRMATION_DAYS + ' days (CONFIRMATION_DAYS in scripts/lib/privacy-label.mjs)');
});

test('every script command these references tell an agent to run exists', () => {
  const scripts = {
    'asc.mjs': 'scripts/asc.mjs', 'ios-release.mjs': 'scripts/ios-release.mjs', 'android-release.mjs': 'scripts/android-release.mjs',
    'play.mjs': 'scripts/play.mjs', 'ledger.mjs': 'scripts/ledger.mjs', 'standards.mjs': 'scripts/standards.mjs',
    'privacy-label.mjs': 'scripts/privacy-label.mjs', 'more-apps.mjs': 'scripts/more-apps.mjs', 'native-qa.mjs': 'scripts/native-qa.mjs',
    'review-sweep.mjs': 'scripts/review-sweep.mjs', 'app-preview.swift': 'scripts/app-preview.swift',
    'marketing.mjs': '../app-marketing/scripts/marketing.mjs',
  };
  const names = Object.keys(scripts).map(name => name.replace('.', '\\.')).join('|');
  const pattern = new RegExp('(?<![\\w-])(' + names + ') ([a-z][a-z-]+)(?: ([a-z][a-z-]+))?', 'g');
  // Commands whose next word is itself a subcommand (`asc.mjs assets crops`, `asc.mjs events submit`).
  const nested = { 'asc.mjs': ['assets', 'events'] };
  const problems = [];
  let seen = 0;
  for (const doc of REFERENCES) {
    for (const [, script, command, sub] of read(doc).matchAll(pattern)) {
      seen += 1;
      const path = join(SKILL, scripts[script]);
      if (!existsSync(path)) { problems.push(doc + ': ' + script + ' does not exist'); continue; }
      const source = readFileSync(path, 'utf8');
      const words = sub && (nested[script] || []).includes(command) ? [command, sub] : [command];
      for (const word of words) {
        if (!new RegExp('[\'"`|\\[\\s]' + word + '[\'"`|\\]\\s]').test(source)) problems.push(doc + ': `' + script + ' ' + words.join(' ') + '` is not a command of ' + scripts[script]);
      }
    }
  }
  assert.ok(seen > 20, 'found too few script commands in the references; is DOCS_B_ROOT right?');
  assert.deepEqual(problems, [], 'Fix the command in the reference, or restore it in the script');
});
