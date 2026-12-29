// The app-marketing instructions agree with the code and keep what unattended runs need.
// Scheduled task prompts (stored outside this repository) run these sections word for word, cloud runs never see
// /Volumes/ssd/AGENTS.md, and marketing.mjs enforces the numbers the docs state. Set APP_MARKETING_DOCS to another
// copy of skills/app-marketing/ to check that copy instead.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { BLOCKERS, JUDGE_DAYS, PASS_ITEMS, passForHour, passOf } from '../../skills/app-marketing/scripts/marketing.mjs';

const ROOT = process.env.APP_MARKETING_DOCS || fileURLToPath(new URL('../../skills/app-marketing/', import.meta.url));
const SCRIPT = fileURLToPath(new URL('../../skills/app-marketing/scripts/marketing.mjs', import.meta.url));
const read = file => readFileSync(join(ROOT, file), 'utf8');

const plain = text => text.replace(/[`*]/g, '').trim();
// section returns a heading's text up to the next heading of the same or a higher level, outside code fences.
function section(file, heading) {
  const lines = read(file).split('\n');
  let fence = false, level = 0, out = null;
  for (const line of lines) {
    if (/^\s*(```|~~~)/.test(line)) fence = !fence;
    const h = !fence && /^(#{1,6})\s+(.*?)\s*$/.exec(line);
    if (h && out !== null && h[1].length <= level) break;
    if (h && out === null && plain(h[2]) === plain(heading)) { level = h[1].length; out = []; continue; }
    if (out !== null) out.push(line);
  }
  assert.ok(out, `${file} has no heading "${heading}": scheduled prompts and pointers open it; restore it`);
  return out.join('\n');
}
const flat = text => text.replace(/\*\*/g, '').replace(/\s+/g, ' '); // bold marks and line breaks do not count
const keeps = (file, heading, needles, why) => {
  const text = flat(section(file, heading));
  for (const n of needles) assert.ok(text.includes(n), `${file}, "${heading}" lost: ${n}\n${why}`);
};

test('stored task prompts keep their exact words and commands', () => {
  const why = 'A scheduled task runs this section unattended from its stored prompt. Keep every exact command and line.';
  keeps('references/mac-pass.md', 'Start the Mac task', [
    '> Read `/Volumes/ssd/code/skills/skills/app-marketing/references/mac-pass.md` and follow "Start the Mac task" unattended.',
    'Check that `/Volumes/ssd` is mounted. If it is absent, stop and report exactly that.',
    'export PATH=/opt/homebrew/opt/node@22/bin:$PATH',
    'folder=$(mktemp -d /Volumes/ssd/projects/app-marketing/run/run.XXXXXXXX)',
    'git -C /Volumes/ssd/code/skills fetch -q origin',
    'git -C /Volumes/ssd/code/skills archive origin/main skills docs/marketing-system.md docs/web-access.md | tar -x -C "$folder"',
    'git -C /Volumes/ssd/code/skills merge -q --ff-only origin/main || true',
    'Fix the setup error and retry the failed step. Use a fresh export if the first was incomplete.',
    'Read `<folder>/skills/app-marketing/references/mac-pass.md` and follow "Steps" there.',
    'Log one `finding` that quotes the stale words and the stored prompt above'
  ], why);
  keeps('references/mac-pass.md', 'Steps', [
    '[AI clicks](search-console.md)',
    '/Volumes/ssd/projects/app-marketing/private/search-console.md',
    'python3 scripts/ledger.py due --skill site-refresh',
    'sweep_lookup', 'sweep_quote_click', 'sweep_patron_click'
  ], 'The Mac pass owns signed-in search reports and follows pending reads through the business outcome.');
  keeps('references/mac-pass.md', 'Other Mac jobs this task carries', [
    "home = '/Users/astro/Library/Application Support/AgentActivityLedger'",
    "sorted(glob.glob(home + '/events-*.jsonl.gz')) + [home + '/events.jsonl']",
    "startswith('vmw-weekly-')",
    "if e['status'] == 'ok':",
    'Resume a partial pass on the next daily run.',
    'read `<folder>/skills/vegas-microworks-marketing/SKILL.md` from this pass\'s export and follow "A run"'
  ], why);
  keeps('references/hacker-news.md', 'Start the Show HN task', [
    '> Read `/Volumes/ssd/code/skills/skills/app-marketing/references/hacker-news.md` and follow "Start the Show HN task" unattended.',
    'reply only "Paused: the Mac pass posts Show HN now" and stop. Run nothing else: no command, no task list, no ledger event.'
  ], why);
  keeps('SKILL.md', 'A run', [
    'Set `R` to this skill\'s `scripts/`, `RUN_ID=mkt-<runner>-<UTC timestamp>`',
    '`git checkout main && git pull --ff-only`',
    '`git fetch --unshallow origin main`',
    'a branch `marketing-run/<RUN_ID>`',
    '`node $R/marketing.mjs check`',
    '`node $R/marketing.mjs recurring`',
    '`node $R/marketing.mjs public --write`',
    '`node $R/marketing.mjs learn --write`',
    '`node $R/marketing.mjs next --runner <cloud|mac>`',
    '`npm test && npm run build`, then `node $R/marketing.mjs board`',
    'Log `end` with `status`, `next` and `left_open`'
  ], why);
});

test('the cloud pass table in SKILL.md matches the hours and run ids marketing.mjs uses', () => {
  const kinds = { 'Full run': 'full', 'Midday pass': 'midday', 'Reply pass': 'reply' };
  const rows = section('SKILL.md', 'Three cloud runs a day').split('\n').filter(l => /^\|\s*(before|\d)/.test(l))
    .map(l => l.split('|').slice(1, -1).map(c => c.trim()));
  assert.equal(rows.length, 3, 'SKILL.md "Three cloud runs a day" needs one table row per pass: full, midday, reply');
  const fix = 'Change the doc to match passForHour, passOf and PASS_ITEMS in marketing.mjs (or both, with a test).';
  for (const [hours, kindName, runId, does] of rows) {
    const kind = kinds[kindName];
    assert.ok(kind, `unknown kind "${kindName}" in the pass table`);
    let m;
    if ((m = /^before (\d+)$/.exec(hours))) {
      assert.equal(passForHour(0), kind, `hour 0 is not a ${kind} pass. ${fix}`);
      assert.equal(passForHour(+m[1] - 1), kind, `hour ${+m[1] - 1} is not a ${kind} pass. ${fix}`);
      assert.notEqual(passForHour(+m[1]), kind, `hour ${m[1]} is still a ${kind} pass. ${fix}`);
    } else if ((m = /^(\d+) to (\d+)$/.exec(hours))) {
      for (let h = +m[1]; h <= +m[2]; h++) assert.equal(passForHour(h), kind, `hour ${h} is not a ${kind} pass. ${fix}`);
      assert.notEqual(passForHour(+m[1] - 1), kind, `hour ${+m[1] - 1} is also a ${kind} pass. ${fix}`);
      assert.notEqual(passForHour(+m[2] + 1), kind, `hour ${+m[2] + 1} is also a ${kind} pass. ${fix}`);
    } else if ((m = /^(\d+) or later$/.exec(hours))) {
      for (let h = +m[1]; h <= 23; h++) assert.equal(passForHour(h), kind, `hour ${h} is not a ${kind} pass. ${fix}`);
      assert.notEqual(passForHour(+m[1] - 1), kind, `hour ${+m[1] - 1} is also a ${kind} pass. ${fix}`);
    } else assert.fail(`cannot read the start hours "${hours}" in the pass table`);
    const id = /`([^`]+)`/.exec(runId)?.[1] || '';
    assert.equal(passOf({ run_id: id.replace('<UTC>', '20261113T151000Z') }), kind, `run id ${id} does not read as a ${kind} pass. ${fix}`);
    const listed = [...does.matchAll(/`all\/([\w-]+)`/g)].map(x => x[1]).sort();
    const coded = (PASS_ITEMS[kind] || []).map(i => i.id).sort();
    if (kind !== 'full') assert.deepEqual(listed, coded, `the ${kind} pass's own items in SKILL.md differ from PASS_ITEMS. ${fix}`);
  }
});

test('the blockers SKILL.md allows are the ones log accepts', () => {
  const listed = [...section('SKILL.md', 'Fix what you find').matchAll(/^- `([\w-]+)`:/gm)].map(m => m[1]).sort();
  const accepted = BLOCKERS.filter(b => b !== 'owner').sort();
  assert.deepEqual(listed, accepted, `SKILL.md "Fix what you find" lists ${listed.join(', ')}, but log accepts ${accepted.join(', ')} (owner-only work is dropped, never left open). Make the list match BLOCKERS in marketing.mjs.`);
});

test('the email rules stay in the skill, since cloud runs never read /Volumes/ssd/AGENTS.md', () => {
  const why = 'Keep this email rule in the skill (with its source). Cloud runs see only this repository.';
  keeps('SKILL.md', 'Never', [
    'An email goes only to a published address',
    'carries no opt-out line (James, 2026-12-04) but honours any no',
    'Every marketing email that isn\'t a reply (cold first emails, follow-ups, newsletters) ends with the business\'s postal address under the signature (James, 2026-12-06)',
    'Pitch emails go only through `/api/pitches`, from the owner\'s Gmail',
    'A run never calls it to send',
    'never sends through the claude.ai Gmail connector'
  ], why);
  keeps('references/pitches.md', 'Authority', [
    'in both the text and HTML parts',
    'Answers to replies leave it out',
    'Every pitch email carries the Gmail label `Claude` (James, 2026-11-13)',
    '`Reply-To: James Thompson <astrojams1+ouro@gmail.com>`, every other app\'s `astrojams1+office@gmail.com`',
    'Ouro pitches CC Jinjin (James, 2026-12-04)',
    'astrojams pitches don\'t CC her',
    'carries no opt-out line (James, 2026-12-04); any no is honoured'
  ], why);
});

test('Hacker News limits in hacker-news.md match the ones hn enforces', () => {
  const src = readFileSync(SCRIPT, 'utf8');
  const num = name => Number(new RegExp(`const ${name} = (\\d+)`).exec(src)?.[1]);
  const attention = /HN_ATTENTION = \{ points: (\d+), comments: (\d+) \}/.exec(src);
  assert.equal(num('HN_GAP_DAYS'), 30, 'hacker-news.md says one post a month; HN_GAP_DAYS changed. Update the doc too.');
  assert.equal(num('HN_DEAD_RUN'), 2, 'hacker-news.md says two newest dead stories stop posting; HN_DEAD_RUN changed. Update the doc too.');
  const why = 'The doc must state what `hn` enforces; change marketing.mjs and the doc together.';
  keeps('references/hacker-news.md', 'Limits `hn` enforces', [
    'One post a month, across all apps.',
    `${attention[1]} or more points, or ${attention[2]} or more comments, in the last year`,
    `${num('HN_REPOST_DAYS')} days or more after it`
  ], why);
  keeps('references/hacker-news.md', "When the account's posts are dead", ["the account's two newest stories are both dead"], why);
});

test('the invent judge wait matches JUDGE_DAYS', () => {
  keeps('references/invent.md', 'The Invent step', [`\`judge\` is ${JUDGE_DAYS} days after \`shipped\``],
    'check refuses a longer wait without judge_reason; keep the doc and JUDGE_DAYS in marketing.mjs the same.');
});

test('numbered steps that other files cite by number keep their place', () => {
  const steps = (file, heading) => Object.fromEntries([...section(file, heading).matchAll(/^(\d+a?)\. \*\*([^*]+?)\.?\*\*/gm)].map(m => [m[1], m[2]]));
  const fix = 'Other files point at this step by number (marketing.mjs PASS_ITEMS, app profiles\' `how`, problem-families.json, other references). Keep the numbering, or update every pointer.';
  const pitches = steps('references/pitches.md', "Each run, for every app's `pitches` item");
  assert.deepEqual([pitches[1], pitches[2], pitches[5]], ['Read', 'Answer', 'Write'], `pitches.md steps 1, 2 and 5. ${fix}`);
  assert.ok(PASS_ITEMS.reply[0].title.includes('references/pitches.md, steps 1 and 2'), 'PASS_ITEMS no longer cites pitches.md steps 1 and 2; update this test');
  const mac = steps('references/mac-pass.md', 'Steps');
  assert.match(mac[3] || '', /^Do every open item but Shorts/, `mac-pass.md step 3 (hacker-news.md cites it). ${fix}`);
  assert.match(mac['6a'] || '', /looked like the owner's/, `mac-pass.md step 6a (SKILL.md Gotchas and channels.md cite it). ${fix}`);
  assert.match(mac[9] || '', /^The Shorts stage/, `mac-pass.md step 9 (SKILL.md cites it). ${fix}`);
  const dirs = section('references/channels.md', 'Directories and review sites');
  assert.match(dirs, /^4\. Stay on the page until the site shows its own confirmation/m, `channels.md directories step 4 (problem-families.json cites it). ${fix}`);
  assert.match(dirs, /^5\. A submission already sent with no receipt/m, `channels.md directories step 5 (SKILL.md cites it). ${fix}`);
});

test('the Mac caller closes core before other jobs and gives Shorts its own counts', () => {
  const steps = section('references/mac-pass.md', 'Steps');
  assert.match(steps, /log the core `end`[\s\S]*before step 8/);
  assert.match(steps, /from the Shorts `start` only/);
  assert.doesNotMatch(steps, /since the core `end`, including carried jobs/);
});
