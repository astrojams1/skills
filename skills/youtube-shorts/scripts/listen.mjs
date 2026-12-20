// Give a text-only maker a second set of ears. The listener never writes copy or edits the film.
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';

const [, , movie, start = '0', length = '45'] = process.argv;
if (!movie || !(Number(start) >= 0 && Number(length) > 0 && Number(length) <= 60)) {
  throw new Error('usage: node listen.mjs MOVIE [startSeconds lengthUpTo60]');
}
const key = readFileSync('/Volumes/ssd/projects/pipsqueak/private/openai-personal-key.txt', 'utf8').trim();
const audio = execFileSync('ffmpeg', ['-v', 'error', '-ss', start, '-i', resolve(movie), '-t', length,
  '-map', '0:a:0', '-ac', '1', '-ar', '24000', '-f', 'wav', '-'], { maxBuffer: 4 * 1024 * 1024 });
if (audio.length < 100) throw new Error('No audio at this time');
// ffmpeg can't seek on a pipe. Replace its unknown WAV lengths with the byte counts.
audio.writeUInt32LE(audio.length - 8, 4);
const size = audio.indexOf('data') + 4;
audio.writeUInt32LE(audio.length - size - 4, size);
const prompt = `Do a sound edit review for this video. If there is speech, quote the opening.
Consider the rhythm of words inside a phrase, independently of gaps between lines. In particular, flag
lines with too many words in a short space, overdone pauses, unnatural stops or abrupt edits,
misplaced emphasis and masking. Cite the strongest and weakest examples, with the actual words
and approximate time in seconds. Could a viewer follow and enjoy this whole conversation
on a single play? Do not rewrite. Reply in plain text. Finish with one word on its own line. Use REVISE for audible
problems, PASS for natural flow throughout, UNVOICED for an edit with no speech.`;
const response = await fetch('https://api.openai.com/v1/chat/completions', {
  method: 'POST', headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
  body: JSON.stringify({ model: 'gpt-audio-1.5', modalities: ['text'], messages: [{ role: 'user', content: [
    { type: 'input_audio', input_audio: { data: audio.toString('base64'), format: 'wav' } }, { type: 'text', text: prompt },
  ] }] }), signal: AbortSignal.timeout(120000),
});
const data = await response.json();
if (!response.ok || !data.choices?.[0]?.message.content) throw new Error(data.error?.code || 'No listening report');
let answer = data.choices[0].message.content.trim();
if (answer.startsWith('{')) {
  const report = JSON.parse(answer);
  answer = [report.analysis ?? report, report.verdict].filter(Boolean)
    .map(x => typeof x === 'string' ? x : JSON.stringify(x)).join('\n');
}
console.log(answer);
const verdict = answer.match(/\b(PASS|REVISE|UNVOICED)[*.!\s]*$/)?.[1];
if (!verdict || !answer.slice(0, answer.lastIndexOf(verdict)).trim()) throw new Error('Inconclusive listening report');
if (verdict === 'REVISE') process.exitCode = 2;
