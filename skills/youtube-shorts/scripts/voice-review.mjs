// The listener judges the performance. This checks that their evidence still belongs to this cut.
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { closeSync, openSync, readFileSync, readSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

function digest(path) {
  const hash = createHash('sha256'), chunk = Buffer.alloc(1024 * 1024);
  const fd = openSync(path, 'r');
  try {
    let n;
    while ((n = readSync(fd, chunk))) hash.update(chunk.subarray(0, n));
    return hash.digest('hex');
  } finally { closeSync(fd); }
}

function requireProof(ok, message) {
  if (!ok) throw new Error(message);
}

const json = file => JSON.parse(readFileSync(file, 'utf8'));
const nonempty = s => typeof s === 'string' && s.trim().length > 0;

// Reports can be prose, a JSON quote followed by prose, or a single JSON object.
// Keep the raw evidence. Do not treat a missing verdict as approval.
export function listenerVerdict(raw) {
  let text = raw.trim().replace(/^```(?:json)?\s*|\s*```$/g, '');
  let report;
  try { report = JSON.parse(text); } catch { /* prose */ }
  if (typeof report === 'string') text = report;
  if (report && typeof report === 'object') {
    const { verdict, ...notes } = report;
    text = [...Object.values(notes), verdict].filter(Boolean)
      .map(value => typeof value === 'string' ? value : JSON.stringify(value)).join('\n');
  }
  const result = text.match(/\b(PASS|REVISE|UNVOICED)[*.!\s]*$/);
  requireProof(result && text.slice(0, result.index).trim(), 'Inconclusive listening report');
  return result[1];
}

export function scriptProof(dir, review = join(dir, 'script-review.json')) {
  const bytes = readFileSync(join(dir, 'script.md'));
  const scriptSha256 = createHash('sha256').update(bytes).digest('hex');
  const sections = bytes.toString().split(/^## Spoken words[ \t]*\r?$/m);
  const words = sections[1]?.split(/^##? /m)[0].trim();
  requireProof(sections.length === 2 && words, 'Give the exact read under ## Spoken words in script.md');
  const { final, scriptSha256: reviewed } = json(review);
  const voice = final?.story?.voice ?? final?.voice;
  const verdict = words === '[none]' ? 'unvoiced' : 'pass';
  requireProof(reviewed === scriptSha256, 'Review the current script.md again');
  requireProof(voice?.verdict === verdict && nonempty(voice.note) && nonempty(voice.quote)
    && (verdict === 'pass' ? words.includes(voice.quote) : voice.quote === words),
    'Revise the spoken script and get a voice verdict with an exact quote and reason');
  return { scriptSha256, verdict, words };
}

function media(file) {
  const meta = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'a',
    '-show_entries', 'stream=index,duration:format=duration', '-of', 'json', resolve(file)], { encoding: 'utf8' }));
  const tracks = meta.streams;
  requireProof(tracks.length <= 1, 'Export the intended mix as one audio track');
  const duration = Number(tracks[0]?.duration ?? meta.format.duration);
  requireProof(duration > 0 && Number.isFinite(duration), 'Check the length of the master');
  return { masterSha256: digest(file), duration, hasAudio: !!tracks.length };
}

export function checkVoice(dir, movie = join(dir, 'cut.mp4'), scriptReview, voiceReview = join(dir, 'voice-review.json')) {
  const { scriptSha256, verdict, words } = scriptProof(dir, scriptReview);
  const review = json(voiceReview);
  const { masterSha256, duration, hasAudio } = media(movie);
  requireProof(review.masterSha256 === masterSha256 && review.scriptSha256 === scriptSha256,
    'The script or cut changed. Listen to this master again');
  requireProof(review.verdict === verdict && nonempty(review.note), 'Fix the delivery and repeat the voice check');
  if (hasAudio) {
    requireProof(review.heard === true && review.speed === 1 && Number.isFinite(review.at)
      && review.at >= 0 && review.at < duration, 'Listen at normal speed and time the weakest moment');
    if (verdict === 'pass') requireProof(nonempty(review.quote) && words.includes(review.quote),
      'Quote the line heard at that time from the approved words');
  } else {
    requireProof(verdict === 'unvoiced' && review.silent === true, 'Missing the approved soundtrack');
  }
  return { verdict, scriptSha256, masterSha256 };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [, , command, dir, file] = process.argv;
  try {
    requireProof(dir && ['fingerprint', 'script', 'check'].includes(command),
      'usage: node voice-review.mjs fingerprint|script|check DIR [MOVIE]');
    const result = command === 'fingerprint'
      ? { scriptSha256: digest(join(dir, 'script.md')), ...(file ? media(file) : {}) }
      : command === 'script' ? scriptProof(dir) : checkVoice(dir, file);
    console.log(JSON.stringify(result));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
