// Only the job's own requests. Never read the user's browser history or save URLs in the ledger.
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const exportRoot = fileURLToPath(new URL('../../../', import.meta.url));
const fields = ['open', 'reuse', 'verify', 'recovery', 'prevented', 'waste'];
const empty = () => Object.fromEntries(fields.map(k => [k, 0]));

export function bridgeCounts(folder, run) {
  const file = join(folder, 'browser.jsonl');
  if (!existsSync(file)) return null;
  const counts = empty(), seen = new Set();
  let used = false;
  for (const line of readFileSync(file, 'utf8').split('\n').filter(Boolean)) {
    const { run_id, key, kind } = JSON.parse(line);
    if (!key || !fields.includes(kind)) throw new Error('Invalid browser trace');
    if (run_id === run) {
      used = true;
      counts[kind === 'open' && seen.has(key) ? 'waste' : kind]++;
    }
    seen.add(key);
  }
  return used ? counts : null;
}

// Catch the original bypass as well as a session that recorded a repeat.
// Scan just the private export's top-level helper scripts, never the user's profile.
export function separateBridge(folder) {
  if (!folder.startsWith('/Volumes/ssd/projects/app-marketing/run/run.')) return false;
  return readdirSync(folder, { withFileTypes: true }).some(file =>
    file.isFile() && /\.(py|[cm]?js|sh)$/.test(file.name) &&
    readFileSync(join(folder, file.name), 'utf8').includes('--claude-in-chrome-mcp'));
}

// The private reader returns numbers only, for the Claude session that acquired this slot.
// A failed read must reach the audit without preventing the job from recording its outcome.
function localCounts(request) {
  const script = '/Volumes/ssd/projects/skills/marketing-orchestration/local/claude-code/native_counts.py';
  return JSON.parse(execFileSync('/opt/homebrew/bin/python3.12', ['-I', script], {
    input: JSON.stringify(request), encoding: 'utf8', timeout: 15000, stdio: ['pipe', 'pipe', 'ignore']
  }));
}

export function reconcileNative(event, events, read = localCounts) {
  if (event.agent !== 'claude') return;
  const start = events.find(e => e.run_id === event.run_id && e.event === 'start');
  const slot = event.slot || start?.slot;
  const previous = events.findLast(e => e.event === 'end' && e.runner === 'mac' && e.slot === slot);
  delete event.carried_browser;
  delete event.native_review;
  if (!start?.ts || !slot || (start.slot && start.slot !== slot) ||
      (event.run_id.startsWith('mkt-mac-shorts-') && !previous)) {
    event.native_review = true;
    return;
  }
  let proof;
  try {
    proof = read({slot, start: start.ts, end: event.ts, previous: previous?.ts});
  } catch {
    event.native_review = true;
    return;
  }
  if (proof.review) event.native_review = true;
  // Calls between runs belong to neither stage. Keep a separate count on the next end.
  if (proof.carried?.open || proof.carried?.reuse) {
    const {open, reuse, repeated} = proof.carried;
    event.carried_browser = {...empty(), open, reuse};
    if (repeated) event.native_review = true;
  }
  if (!proof.stage) return;
  const {open, reuse, repeated} = proof.stage;
  const manual = event.browser;
  const counts = manual === 'none' || manual === undefined ? empty() : manual;
  if (!counts || !['open','reuse','verify','recovery','waste'].every(key =>
      Number.isSafeInteger(counts[key]) && counts[key] >= 0)) return;
  const classified = counts.verify + counts.recovery + counts.waste;
  // Preserve reload classifications and separate tools. An ambiguous load needs a human-readable reason.
  if (repeated > classified) event.native_review = true;
  if (classified > open || (proof.review && (counts.open + classified > open || counts.reuse > reuse))) {
    event.native_review = true;
    return;
  }
  event.browser = {...counts, open: open - classified, reuse};
}

export function browserEnd(event, events, folder = exportRoot) {
  const trace = bridgeCounts(folder, event.run_id);
  const separate = separateBridge(folder);
  if (!separate && folder.startsWith('/Volumes/ssd/projects/app-marketing/run/run.')) {
    reconcileNative(event, events);
  }
  const native = event.browser;
  if (!trace && native === undefined) {
    throw new Error('Mac end needs browser: "none" or counts {open,reuse,verify,recovery,waste} from native tools. The shared bridge counts itself.');
  }
  const counts = trace || empty();
  if (native !== undefined && native !== 'none') {
    if (!native || typeof native !== 'object' || !['open','reuse','verify','recovery','waste'].every(k => Object.hasOwn(native, k)) ||
        Object.entries(native).some(([k, n]) => !fields.includes(k) || !Number.isSafeInteger(n) || n < 0)) {
      throw new Error('Use only non-negative browser counts for open, reuse, verify, recovery and waste.');
    }
    for (const [key, n] of Object.entries(native)) counts[key] += n;
  }
  if (separate && (!native || native === 'none')) {
    throw new Error('Separate Chrome bridge in this export. Include its actual counts and check for repeated opens.');
  }
  if ((counts.verify || counts.recovery || separate) && !event.browser_reason?.trim()) {
    throw new Error('Name the uncertain save, changed state, lost tab or separate bridge in browser_reason. Keep URLs and account details out.');
  }
  if (counts.waste && !events.some(e => e.run_id === event.run_id && e.problem === 'browser-reopens' &&
      e.event === 'finding' && !e.closes && e.operation)) {
    throw new Error('Log a browser-reopens finding for redundant loads and fix the cause, even on success.');
  }
  return { ...counts, bridge: Boolean(trace), separate };
}
