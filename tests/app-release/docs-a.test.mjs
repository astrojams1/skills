// Checks that keep app-release's own instructions in step with what reads them and with its scripts.
// APP_RELEASE_DOCS_ROOT points the checks at another copy of the repository (used to prove they fail).
import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(process.env.APP_RELEASE_DOCS_ROOT || join(fileURLToPath(new URL('.', import.meta.url)), '../..'));
const SKILL = join(ROOT, 'skills/app-release');
const read = path => readFileSync(join(ROOT, path), 'utf8');

// section returns the text under a markdown heading, up to the next heading of the same or a higher level.
function section(text, heading) {
  const lines = text.split('\n');
  const start = lines.findIndex(line => /^#{1,6} /.test(line) && line.replace(/^#+ /, '').trim() === heading);
  if (start < 0) return null;
  const level = lines[start].match(/^#+/)[0].length;
  const rest = lines.slice(start + 1);
  const end = rest.findIndex(line => { const m = line.match(/^(#+) /); return m && m[1].length <= level; });
  return (end < 0 ? rest : rest.slice(0, end)).join('\n');
}

test('app-release SKILL.md carries the run rules block word for word under Rules', () => {
  const canon = read('skills/skill-writing/SKILL.md').match(/```markdown\n(\*\*Run rules[\s\S]*?)```/);
  assert.ok(canon, 'skills/skill-writing/SKILL.md has no Run rules block in a markdown fence');
  const rules = section(read('skills/app-release/SKILL.md'), 'Rules');
  assert.ok(rules, 'skills/app-release/SKILL.md lost its "## Rules" heading; the run rules block belongs under it');
  assert.ok(rules.includes(canon[1].trim()),
    'the Rules section of skills/app-release/SKILL.md must carry the Run rules block from skills/skill-writing/SKILL.md word for word; copy it back unchanged');
});

// The Mac task's stored prompt (kept outside this repository) opens this section and runs these lines.
const STORED_PROMPT = '> Read `/Volumes/ssd/code/skills/skills/app-release/references/daily-review-run.md` and follow "Start the daily task" unattended.';
const SETUP_LINES = [
  'set -e -o pipefail',
  'export PATH=/opt/homebrew/opt/node@22/bin:$PATH',
  'RUN=app-review-daily-$(date -u +%Y%m%dT%H%M%SZ)',
  'folder="/Volumes/ssd/projects/app-release-daily/run/$RUN"',
  'mkdir -p /Volumes/ssd/projects/app-release-daily/run',
  'mkdir "$folder"',
  'git -C /Volumes/ssd/code/skills fetch -q origin',
  'git -C /Volumes/ssd/code/skills archive origin/main skills | tar -x -C "$folder"',
  'printf \'%s\\n\' "$folder"',
];

test('the daily task start section keeps the stored prompt and every setup command', () => {
  const text = read('skills/app-release/references/daily-review-run.md');
  const start = section(text, 'Start the daily task');
  assert.ok(start, 'daily-review-run.md lost "## Start the daily task", which the Mac task\'s stored prompt opens; restore it');
  assert.ok(start.includes(STORED_PROMPT), 'daily-review-run.md "Start the daily task" must quote the stored prompt exactly: ' + STORED_PROMPT);
  const fence = start.match(/```sh\n([\s\S]*?)```/);
  assert.ok(fence, 'daily-review-run.md "Start the daily task" lost its sh setup block; restore it from git history');
  const lines = fence[1].split('\n').map(line => line.trim()).filter(Boolean);
  for (const line of SETUP_LINES) assert.ok(lines.includes(line), 'daily-review-run.md setup block lost the command: ' + line);
  for (const heading of ['Standing approval and rules', 'Steps']) {
    assert.ok(start.includes('"' + heading + '"'), 'the start section must send the run to "' + heading + '"');
    assert.ok(section(text, heading) !== null, 'daily-review-run.md lost "## ' + heading + '", which the start section sends the run to');
  }
});

test('the daily run keeps the numbered steps that scripts and references cite', () => {
  const steps = section(read('skills/app-release/references/daily-review-run.md'), 'Steps') || '';
  // review-sweep.mjs cites steps 1 and 2; privacy.md cites step 1a; the start section follows them all.
  for (const step of ['0', '1', '1a', '2', '3', '4', '5', '6']) {
    assert.match(steps, new RegExp('^' + step + '\\. \\*\\*', 'm'), 'daily-review-run.md "Steps" lost step ' + step + '; scripts and references cite it by number');
  }
});

test('the ledger reference names the states, owners, bases and release prefixes ledger.mjs enforces', async () => {
  const ledger = await import(join(SKILL, 'scripts/ledger.mjs'));
  const text = read('skills/app-release/references/ledger.md');
  const table = section(text, 'Gate semantics') || '';
  const documented = [...table.matchAll(/^\| ([a-z_ /]+?) \|/gm)].flatMap(m => m[1].split(' / ').map(s => s.trim())).filter(s => s !== 'state');
  assert.deepEqual([...documented].sort(), [...ledger.STATES].sort(),
    'references/ledger.md "Gate semantics" must list exactly the states in scripts/ledger.mjs STATES');
  for (const [name, values] of [['Owners', ledger.OWNERS], ['bases', ledger.BASES]]) {
    const line = (table.replace(/\s+/g, ' ').match(new RegExp(name + ' are [^;.]*')) || [''])[0];
    for (const value of values) assert.ok(line.includes('`' + value + '`'), 'references/ledger.md must name ' + name.toLowerCase() + ' `' + value + '` as ledger.mjs does');
  }
  const prefixes = (text.match(/Release gate ids start with ([^.]*?) and come first/) || [])[1] || '';
  assert.deepEqual([...prefixes.matchAll(/`([a-z]+)`/g)].map(m => m[1]).sort(), [...ledger.RELEASE_PREFIXES].sort(),
    'references/ledger.md "Release gate ids start with …" must list scripts/ledger.mjs RELEASE_PREFIXES');
  const common = (text.match(/Common release gates:\n\n([\s\S]*?)\. Use only/) || [])[1] || '';
  const gates = [...common.matchAll(/`([a-z0-9._-]+)`/g)].map(m => m[1]);
  assert.ok(gates.length > 20, 'references/ledger.md lost its list of common release gates');
  for (const gate of gates) assert.ok(ledger.isReleaseGate(gate), gate + ' in references/ledger.md is not a release gate by ledger.mjs RELEASE_PREFIXES');
});

test('every script prints its commands with --help, as references/scripts.md says', () => {
  // ledger.mjs reads the app's ledger before it names its commands, so the fixture app gets one.
  const app = mkdtempSync(join(process.env.TMPDIR || tmpdir(), 'docs-a-'));
  try {
    writeFileSync(join(app, 'app-release.config.json'), JSON.stringify({ app: 'Example', slug: 'example', ledger: { gates: 'ledger.json', view: 'ledger.md' } }));
    const init = spawnSync(process.execPath, [join(SKILL, 'scripts/ledger.mjs'), 'init', '--objective', 'Ship'], { cwd: app, encoding: 'utf8' });
    assert.equal(init.status, 0, init.stderr);
    const scripts = readdirSync(join(SKILL, 'scripts')).filter(name => name.endsWith('.mjs'));
    assert.ok(scripts.length >= 10, 'expected the app-release scripts in skills/app-release/scripts');
    for (const name of scripts) {
      const result = spawnSync(process.execPath, [join(SKILL, 'scripts', name), '--help'], { cwd: app, encoding: 'utf8', timeout: 20000,
        env: { ...process.env, OP_KEY: '', OP_SERVICE_ACCOUNT_TOKEN: '' } });
      const out = (result.stdout || '') + (result.stderr || '');
      assert.match(out, /Usage|Commands:/, name + ' --help printed no usage; references/scripts.md tells runs to read commands from --help, so print them');
    }
  } finally {
    rmSync(app, { recursive: true, force: true });
  }
});
