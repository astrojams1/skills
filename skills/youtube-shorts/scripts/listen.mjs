// Give a text-only maker a second set of ears. The listener never writes copy or edits the film.
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { listenerVerdict } from './voice-review.mjs';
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
// Astra 6.3 hears sound through the Responses API. It missed a 12 ms click in a test, so measure for clicks as well.
const response = await fetch('https://api.openai.com/v1/responses', {
  method: 'POST', headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
  body: JSON.stringify({ model: 'gpt-6.3-astra', input: [{ role: 'user', content: [
    { type: 'input_audio', audio_url: 'data:audio/wav;base64,' + audio.toString('base64') }, { type: 'input_text', text: prompt },
  ] }] }), signal: AbortSignal.timeout(280000),
});
const data = await response.json();
const raw = (data.output ?? []).flatMap((o) => o.content ?? []).map((c) => c.text ?? '').join('').trim();
if (!response.ok || !raw) throw new Error(data.error?.code || 'No listening report');
console.log(raw);
if (listenerVerdict(raw) === 'REVISE') process.exitCode = 2;
