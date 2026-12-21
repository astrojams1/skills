// Capture a response in the private app-sites checkout. Only the owning job decides the gate outcome.
import { closeSync, fsyncSync, mkdirSync, openSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const component = /^[a-zA-Z0-9][a-zA-Z0-9._-]{0,180}$/;
const tapbookRef = /^TB-[0-9A-Z]{1,10}$/;
function field(value, name) {
  return typeof value?.[name] === 'function' ? value[name]() : value?.[name];
}

// Install this before the original POST or browser click. Never pass a second attempt.
export async function captureSubmission(root, begin, info, perform) {
  const { job, slot, effect, scope, host, contact, endpoint } = info;
  if (begin?.status !== 'started' || !(Date.parse(begin.expires) > Date.now()) ||
      (begin.handoff_by != null && !(Date.parse(begin.handoff_by) > Date.now())) ||
      typeof endpoint !== 'string' || !endpoint.startsWith('/') || endpoint.includes('?') ||
      ![job, slot, effect, scope, host].every(
      value => typeof value === 'string' && component.test(value)) ||
      !['monitored', 'external', 'none'].includes(contact)) throw Error('Missing gate or submission identity');
  if (begin.effect && begin.effect !== effect) throw Error('Gate effect mismatch');
  const folder = join(root, 'marketing', 'submissions');
  mkdirSync(folder, { recursive: true, mode: 0o700 });
  const path = join(folder, effect + '.jsonl');
  const fd = openSync(path, 'wx', 0o600);
  function save(stage, fields) {
    writeFileSync(fd, JSON.stringify({ v: 1, at: new Date().toISOString(), job, slot, effect, scope,
      host, contact, stage, ...fields }) + '\n');
    fsyncSync(fd);
  }
  try {
    save('prepared');
    let response;
    try { response = await perform(); }
    catch (error) {
      save('no-response', { timeout: ['TimeoutError','AbortError'].includes(error?.name) });
      throw error;
    }
    const status = field(response, 'status');
    const url = new URL(field(response, 'url'));
    const request = field(response, 'request');
    if (url.protocol !== 'https:' || url.host !== host || url.pathname !== endpoint || response.redirected === true ||
        (request && field(request, 'method') !== 'POST') || !Number.isInteger(status) || status < 100 || status > 599) {
      save('unmatched');
      throw Error('Unmatched response. Inspect the existing request.');
    }
    // A timeout, a lazy page update or a parse error must not erase the transport record.
    save('response', { status });
    let text;
    try { text = await response.text(); }
    catch (error) { save('unreadable'); throw error; }
    let body;
    try { body = JSON.parse(text); } catch {}
    const format = !text.trim() ? 'empty' : body !== undefined ? 'json' :
      /^\s*</.test(text) ? 'markup' : 'text';
    const tapbook = host === 'tapbookapps.com' && endpoint === '/api/form';
    // Persist only known receipt formats. Never persist raw bodies, headers, addresses, cookies or tokens.
    const receipt = tapbook && typeof body?.ref === 'string' && tapbookRef.test(body.ref) ? body.ref : null;
    const providerOk = tapbook && typeof body?.ok === 'boolean' ? body.ok : null;
    save('body', { format, bytes: Buffer.byteLength(text), providerOk, receipt });
    return { status, format, providerOk, receipt, text, path };
  } finally { closeSync(fd); }
}
