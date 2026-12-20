import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
import { checkVoice, scriptProof, listenerVerdict } from '../../skills/youtube-shorts/scripts/voice-review.mjs';
import { reviewProblems } from '../../skills/app-shorts/scripts/shorts.mjs';

const media = ['ffmpeg','ffprobe'].every(bin => spawnSync(bin, ['-version']).status === 0);
const cli = new URL('../../skills/youtube-shorts/scripts/voice-review.mjs', import.meta.url).pathname;

function episode(t, silent = false) {
  const dir = mkdtempSync(join(tmpdir(), 'listening-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const save = (file, data) => writeFileSync(join(dir, file), typeof data === 'string' ? data : JSON.stringify(data));
  const fingerprint = (...args) => JSON.parse(execFileSync(process.execPath, [cli, 'fingerprint', dir, ...args]));
  const quote = silent ? '[none]' : 'my hand on the doorknob';
  save('script.md', '## Spoken words\n' + quote + '\n## Action\nA book opens.');
  const voice = { verdict: silent ? 'unvoiced' : 'pass', quote, note: 'A familiar aside about that door.' };
  const story = { verdict: 'excellent', scores: { hook:9, problem:9, benefit:9, desire:9, clarity:9, believability:9, ending:9 }, voice };
  const script = { ...fingerprint(), final: { story, disclaimers:{ count:0 } } };
  save('script-review.json', script);
  return { dir, save, fingerprint, script, voice };
}

test('story score alone cannot clear a clipped or outdated script', t => {
  const { dir, save, voice, script } = episode(t);
  assert.equal(scriptProof(dir).verdict, 'pass');
  for (const change of [{verdict:'revise'}, {quote:'A book opens.'}, {note:''}, {verdict:'unvoiced'}]) {
    script.final.story.voice = { ...voice, ...change };
    save('script-review.json', script);
    assert.throws(() => scriptProof(dir), /voice verdict/);
  }
  save('script.md', '## Spoken words\nnew text');
  assert.throws(() => scriptProof(dir), /current script/);
});

function render(file, audio) {
  execFileSync('ffmpeg', ['-v','error','-y','-f','lavfi','-i','color=s=32x32:r=5:d=1',
    ...(audio ? ['-f','lavfi','-i','anoisesrc=d=1:seed=123'] : []), '-c:v','mpeg4',file]);
}

test('record and upload verify the reviewed file and an actual listening report', { skip: !media }, t => {
  const { dir, save, fingerprint, voice } = episode(t);
  const file = join(dir, 'cut.mp4');
  render(file, true);
  const report = { ...fingerprint(file), ...voice, heard:true, speed:1, at:0.5 };
  save('design.json', { final:{ verdict:'pass', scores:{ typography:9, composition:9, colour:9, motion:9, polish:9, iphone:9 }, serif:false, fonts:['Inter'] } });
  const ep = { id:'demo', file, scriptReview:join(dir,'script-review.json'), voiceReview:join(dir,'voice-review.json'), designReview:join(dir,'design.json') };
  for (const change of [{heard:false}, {at:1.5}, {speed:1.5}, {verdict:'revise'}, {scriptSha256:'other'}, {quote:'other'}]) {
    save('voice-review.json', { ...report, ...change });
    assert.throws(() => checkVoice(dir));
  }
  save('voice-review.json', report);
  assert.deepEqual(reviewProblems(ep), []);
  const other = join(dir, 'other.mp4');
  render(other, false);
  assert.match(reviewProblems({ ...ep, file:other, legacy:true }).join(' '), /changed/);
  save('voice-review.json', { ...report, ...fingerprint(other), silent:true });
  assert.throws(() => checkVoice(dir, other), /soundtrack/);
});

test('planned silence is distinct from a film with effects', { skip: !media }, t => {
  const { dir, save, voice, fingerprint } = episode(t, true);
  const file = join(dir, 'cut.mp4');
  for (const audio of [false, true]) {
    render(file, audio);
    const review = { ...fingerprint(file), ...voice, silent:true };
    save('voice-review.json', review);
    if (audio) {
      assert.throws(() => checkVoice(dir), /Listen/);
      save('voice-review.json', { ...review, heard:true, speed:1, at:0 });
    }
    assert.equal(checkVoice(dir).verdict, 'unvoiced');
  }
});

test('listener reads prose after a quote and refuses missing evidence', () => {
  assert.equal(listenerVerdict('{"opening":"A book?"}\nThe next line is rushed.\nREVISE'), 'REVISE');
  assert.equal(listenerVerdict('{"analysis":"I can hear the turn.\\nPASS"}'), 'PASS');
  assert.equal(listenerVerdict('{"analysis":{"sound":"paper"},"verdict":"UNVOICED"}'), 'UNVOICED');
  for (const raw of ['PASS', '{"verdict":"PASS"}', 'Could you play that?', 'PASS or REVISE?']) {
    assert.throws(() => listenerVerdict(raw), /Inconclusive/);
  }
});
