// Private production evidence. No calls to a provider and no changes to scoring or posting.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';

function read(path) {
  try { return JSON.parse(readFileSync(path, 'utf8')); }
  catch { return null; }
}

const label = value => typeof value === 'string' && value.trim() ? value.trim() : null;
const rounds = review => Array.isArray(review?.rounds) ? review.rounds.length : null;

// Freeze the receipt for the bytes about to be uploaded. Historical reads use the saved master.
export function productionRecord(e, bytes) {
  if (!e.file || typeof e.file !== 'string') return null;
  const dir = dirname(e.file);
  const candidate = read(join(dir, 'candidate.json'));
  const notes = read(join(dir, 'model-roles.json'));
  if (!candidate && !notes && !bytes) return null;
  let sha256;
  try { sha256 = createHash('sha256').update(bytes ?? readFileSync(e.file)).digest('hex'); }
  catch { return null; }
  if (!bytes && e.sha256 && e.sha256 !== sha256) return null;
  const matches = item => item?.episode === e.id && item.sha256 === sha256;
  const roles = matches(notes) && label(notes.evidence) ? notes : null;
  const maker = matches(candidate) ? label(candidate.model) : null;
  if (!maker && !roles && !bytes) return null;
  if (maker && label(roles?.maker) && maker !== roles.maker) {
    return { sha256, evidence: 'conflicting maker records' };
  }
  const story = read(e.scriptReview), design = read(e.designReview);
  return {
    sha256, maker: maker ?? label(roles?.maker), script: label(roles?.script), sound: label(roles?.sound),
    reviewer: label(roles?.reviewer), workflow: label(roles?.workflow), trial: label(roles?.trial),
    evidence: maker ? (roles ? 'candidate and role log' : 'candidate') : roles ? 'role log' : 'unknown',
    scriptRounds: rounds(story), designRounds: rounds(design),
    storyScores: story?.final?.story?.scores ?? null,
    designScores: (design?.final ?? design)?.scores ?? null,
  };
}

function median(values) {
  const xs = values.filter(Number.isFinite).sort((a, b) => a - b);
  const i = Math.floor(xs.length / 2);
  return { n: xs.length, median: xs.length ? (xs[i] + xs[xs.length - 1 - i]) / 2 : null };
}

// Keep missing evidence visible. Never infer who made an episode from its date or current defaults.
export function modelReport(registry, review, isBusiness) {
  const byId = new Map(registry.episodes.map(e => [e.id, e]));
  const rows = review.rows.map(row => {
    const e = byId.get(row.episode);
    const production = e.production ?? productionRecord(e);
    const goal = isBusiness(registry.apps?.[e.app]) ? 'site' : 'downloads';
    return { ...row, goal, publicAt: e.publishAt ?? e.postedAt, production,
      record: e.production ? 'upload' : production ? 'archive' : 'unknown' };
  });
  const groups = new Map();
  for (const row of rows) {
    const p = row.production;
    const roles = { maker: p?.maker ?? null, script: p?.script ?? null, sound: p?.sound ?? null,
      reviewer: p?.reviewer ?? null, workflow: p?.workflow ?? null };
    const key = JSON.stringify([row.goal, roles]);
    if (!groups.has(key)) groups.set(key, { roles, items: [] });
    groups.get(key).items.push(row);
  }
  const byTeam = [...groups.values()].map(({ roles, items }) => {
    const metrics = {};
    for (const field of ['engagedViews', 'viewedRate', 'averageViewDuration', 'averageViewPercentage', 'subscribersPer1k']) {
      metrics[field] = median(items.map(r => r[field]));
    }
    const outcomes = {};
    for (const row of items) outcomes[row.outcome] = (outcomes[row.outcome] ?? 0) + 1;
    return { goal: items[0].goal, roles, count: items.length, metrics, outcomes, scriptRounds: median(items.map(r => r.production?.scriptRounds)) };
  });
  return { ...review, byTeam, rows };
}
