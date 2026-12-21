// Only the job's own requests. Never read the user's browser history or save URLs in the ledger.
import { existsSync, readFileSync, readdirSync } from 'node:fs';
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

export function browserEnd(event, events, folder = exportRoot) {
  const trace = bridgeCounts(folder, event.run_id);
  const separate = separateBridge(folder);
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
