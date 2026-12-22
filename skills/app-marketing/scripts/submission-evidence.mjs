// Capture a response in the private app-sites checkout. Only the owning job decides the gate outcome.
import { existsSync, readdirSync, readFileSync, closeSync, fsyncSync, mkdirSync, openSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';

const component = /^[a-zA-Z0-9][a-zA-Z0-9._-]{0,180}$/;
const tapbookRef = /^TB-[0-9A-Z]{1,10}$/;
function field(value, name) {
  return typeof value?.[name] === 'function' ? value[name]() : value?.[name];
}

// Only the public app identifier or canonical destination belongs in durable evidence.
function publicObject(value) {
  if (value === undefined) return undefined;
  if (typeof value !== 'string') throw Error('Invalid submission object');
  if (component.test(value)) return value;
  const url = new URL(value);
  if (url.protocol !== 'https:' || url.username || url.password || url.search || url.hash)
    throw Error('Use a public destination without credentials or parameters');
  return url.href.replace(/\/$/,'');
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
  const object = publicObject(info.object);
  const retired = retiredAttempts(root);
  if (retired.some(r => r.effect === effect || r.scope === scope ||
      (r.decision === 'once-per-directory' && r.host.replace(/^www\./,'') === host.replace(/^www\./,'') &&
       (!object || object === publicObject(r.object))))) throw Error('Retired attempt. Do not replay.');
  let edition;
  const byEdition = retired.filter(r => r.decision === 'superseded-edition');
  if (host === 'api.indexnow.org' && byEdition.length && !object) throw Error('Missing notified host');
  if (info.editionFeed || scope.includes('.edition.') ||
      byEdition.some(r => info.object === r.object || scope.startsWith(r.scope+'.'))) {
    const prior = retired.find(r => r.object === info.object && r.decision === 'superseded-edition');
    if (!prior) throw Error('Missing original edition record');
    const original = JSON.parse(readFileSync(join(root,'marketing/submissions',prior.effect+'.jsonl'),'utf8').split('\n')[0]);
    const day = original.urls.find(u=>u.startsWith('https://'+prior.object+'/day/'))?.split('/').pop();
    edition = dailyEdition(info.editionFeed,prior.object,day);
    if (job !== prior.job || !Object.keys(edition).every(k=>JSON.stringify(info[k]) === JSON.stringify(edition[k]))) {
      throw Error('Edition mismatch');
    }
  }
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
    save('prepared', {object, acknowledged:null, ...(edition ? {revision:edition.revision, urls:edition.urls} : {})});
    let response;
    try { response = await perform(edition?.urls); }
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

// A decision to stop pursuing a result is separate from a provider receipt.
// A new observation, changed evidence, active owner or scope mismatch always requires review.
export function retiredAttempts(root, held) {
  const folder = join(root, 'marketing', 'submissions');
  if (!existsSync(folder)) return [];
  const result = [];
  for (const name of readdirSync(folder).filter(n => n.endsWith('.jsonl')).sort()) {
    const raw = readFileSync(join(folder,name),'utf8').trimEnd();
    const start = raw.lastIndexOf('\n') + 1;
    if (!start) continue;
    let first, last, prior;
    try {
      last = JSON.parse(raw.slice(start));
      if (last.stage !== 'retired') continue;
      prior = raw.slice(0,start).trimEnd().split('\n').map(JSON.parse);
      first = prior[0];
    } catch { continue; }
    const fields = ['job','slot','effect','scope','host','object'];
    if (!['historical-review','prepared'].includes(first?.stage) || first.acknowledged !== null ||
        prior.some(r=>!r || r.receipt || r.providerOk === true || r.acknowledged === true ||
          (first.host === 'api.indexnow.org' && [200,202].includes(r.status))) ||
        last.acknowledged !== null || last.retry !== false || typeof last.reason !== 'string' || !last.reason.trim() ||
        !['once-per-directory','superseded-edition'].includes(last.decision) ||
        !fields.every(k=>typeof last[k] === 'string' && last[k] && last[k] === first[k]) ||
        prior.some(r=>['job','slot','effect','scope','host'].some(k=>r[k] !== first[k])) ||
        last.effect+'.jsonl' !== name ||
        createHash('sha256').update(raw.slice(0,start)).digest('hex') !== last.evidenceSha256) continue;
    if (last.decision === 'superseded-edition' && (first.host !== 'api.indexnow.org' ||
        !Array.isArray(first.urls) || first.urls.length !== 2 ||
        !first.urls.includes('https://'+last.object+'/today') ||
        !first.urls.some(url=>typeof url === 'string' && url.startsWith('https://'+last.object+'/day/') &&
          /\/day\/\d{4}-\d{2}-\d{2}$/.test(url)))) continue;
    if (last.decision === 'once-per-directory' && !first.scope.startsWith('directory.')) continue;
    if (held !== undefined) {
      const gate = held?.[last.effect];
      if (!gate || gate.in_progress !== false || gate.job !== last.job || gate.slot !== last.slot ||
          gate.scopes?.length !== 1 || gate.scopes[0] !== last.scope) continue;
    }
    result.push({effect:last.effect, scope:last.scope, job:last.job, slot:last.slot,
      object:last.object, decision:last.decision, host:last.host, retry:false});
  }
  return result;
}

// The edition is the last complete day in the publisher's timezone. Both runners derive the same
// identity from the feed. Never use a run ID or the clock alone as proof of new content.
export function dailyEdition(feed, host, after, now = new Date()) {
  const zone = feed?.time_zone;
  if (typeof host !== 'string' || !component.test(host) || !/^\d{4}-\d{2}-\d{2}$/.test(after) || !zone) throw Error('Missing edition identity');
  const local = new Intl.DateTimeFormat('sv-SE', {timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit'});
  const today = local.format(now);
  const checked = new Date(feed.current?.checked_at);
  const day = new Date(today+'T00:00:00Z');
  day.setUTCDate(day.getUTCDate()-1);
  const date = day.toISOString().slice(0,10);
  const base = 'https://'+host;
  const urls = [base+'/today',base+'/day/'+date];
  if (!(date > after) || !Number.isFinite(+checked) || checked > now || local.format(checked) !== today ||
      feed.current?.url !== urls[0] || !feed.days?.some(d=>d.date===date && d.url===urls[1])) {
    throw Error('No verified new daily edition');
  }
  const scope = 'indexnow.'+host+'.edition.'+date;
  return {object:host, revision:date, urls, scope, effect:scope, host:'api.indexnow.org',
    endpoint:'/indexnow',contact:'none'};
}

if (process.argv[1] && !process.execArgv.includes('-e') && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const held = process.argv.includes('--held') ? JSON.parse(readFileSync(0,'utf8')) : undefined;
  console.log(JSON.stringify(retiredAttempts(process.cwd(),held)));
}
