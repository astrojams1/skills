#!/usr/bin/env node
// Blind lineup for the voice check. Hides a draft among real emails James typed, so a fresh judge can try to spot it.
//   node lineup.mjs make --samples FILE --draft FILE --out DIR [--lineups 2] [--seed N]
//   node lineup.mjs score --out DIR          (reads DIR/judge-<i>.json: {"pick": n, "confidence": 0-100, "phrases": [...]})
// The key stays in DIR/key.json; never show it, or this script's output from `make`, to a judge.
import fs from 'node:fs';
import path from 'node:path';
import { createHash, randomInt } from 'node:crypto';
import { fileURLToPath } from 'node:url';

const digest = text => createHash('sha256').update(text).digest('hex');
const validIndex = n => Number.isInteger(n) && n >= 1 && n <= 5;

export const FAIL_AT = 55; // judge confidence; calibration in references/calibration.md

function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32); }
function shuffle(a, r) { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; }

// Same layout for every email, so line wrapping can't give the draft away: James's samples carry Gmail's hard wraps
// at about 72 characters and drafts don't. Paragraph breaks stay; single line breaks inside a paragraph become spaces.
export function normalize(text) {
  return String(text).replace(/\r\n/g, '\n').trim().split(/\n\s*\n/)
    .map((p) => p.replace(/\s*\n\s*/g, ' ').replace(/[ \t]+/g, ' ').trim()).filter(Boolean).join('\n\n');
}


// Match conversational form without selecting on the outcome of a judge.
function distance(a, b) {
  const words = s => s.split(/\s+/).length;
  const greeting = s => /^(?:hey|hi|hello)\b/i.test(s);
  return Math.abs(Math.log(words(a) / words(b))) +
    Number(a.includes('?') !== b.includes('?')) + Number(greeting(a) !== greeting(b));
}

export function makeLineups(samples, draft, { lineups = 2, perLineup = 4, seed = randomInt(2 ** 32) } = {}) {
  draft = normalize(draft);
  if (!draft || !Number.isInteger(lineups) || lineups < 1 || perLineup !== 4) throw new Error('invalid draft or lineup size');
  const unique = [...new Set(samples.map(normalize).filter(x => x && x !== draft))];
  if (unique.length < perLineup) throw new Error('need at least four distinct samples besides the draft');
  const r = rng(seed), used = new Set();
  return Array.from({ length: lineups }, () => {
    // Prefer unused close matches. Reuse a control only when the pool runs out.
    const rank = x => distance(x, draft) + (used.has(x) ? 100 : 0);
    const controls = shuffle(unique, r).sort((a,b) => rank(a)-rank(b)).slice(0, perLineup);
    controls.forEach(x => used.add(x));
    const items = shuffle([...controls, draft], r);
    return { text: items.map((t, i) => '=== Email ' + (i+1) + ' ===\n' + t).join('\n\n'), draftAt: items.indexOf(draft) + 1 };
  });
}

// A draft fails when any judge picks it with confidence at or above FAIL_AT.
export function verdict(key, judges) {
  if (!Array.isArray(key) || key.length < 2 || !key.every(validIndex))
    return { pass: false, missing: true, rows: [] };
  const rows = key.map((k, i) => {
    const j = judges[i];
    if (!j || !validIndex(j.pick) || !Number.isFinite(j.confidence) ||
        j.confidence < 0 || j.confidence > 100) return { lineup: i + 1, missing: true };
    const caught = Number(j.pick) === k && Number(j.confidence) >= FAIL_AT;
    return { lineup: i + 1, picked: Number(j.pick), confidence: Number(j.confidence), draftAt: k, caught, phrases: caught ? j.phrases ?? [] : [], reason: caught ? j.reason : undefined };
  });
  const missing = rows.some((r) => r.missing);
  return { pass: !missing && !rows.some((r) => r.caught), missing, rows };
}

function arg(name, def) { const i = process.argv.indexOf(`--${name}`); return i > -1 ? process.argv[i + 1] : def; }

if (process.argv[1] && fs.realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const cmd = process.argv[2], out = arg('out');
  if (!out) { console.error('--out DIR is required'); process.exit(2); }
  if (cmd === 'make') {
    const raw = JSON.parse(fs.readFileSync(arg('samples'), 'utf8'));
    const samples = raw.map((s) => (typeof s === 'string' ? s : s.body)).filter(Boolean);
    const draft = fs.readFileSync(arg('draft'), 'utf8').trim();
    const ls = makeLineups(samples, draft, { lineups: Number(arg('lineups', 2)), seed: Number(arg('seed', randomInt(2 ** 32))) });
    if (ls.length < 2) throw new Error('two lineups required');
    fs.mkdirSync(out, { recursive: true, mode: 0o700 });
    if (fs.readdirSync(out).some(n => /^(judge-|lineup-|key\.json|manifest\.json)/.test(n)))
      throw new Error('use a fresh directory for this round');
    fs.writeFileSync(path.join(out, 'manifest.json'), JSON.stringify({
      version: 2, fail_at: FAIL_AT, body_sha256: digest(normalize(draft)), lineups: ls.map(l => digest(l.text))
    }));
    ls.forEach((l, i) => fs.writeFileSync(path.join(out, `lineup-${i + 1}.txt`), l.text));
    fs.writeFileSync(path.join(out, 'key.json'), JSON.stringify(ls.map((l) => l.draftAt)));
    console.log(ls.map((_, i) => path.join(out, `lineup-${i + 1}.txt`)).join('\n'));
  } else if (cmd === 'score') {
    const key = JSON.parse(fs.readFileSync(path.join(out, 'key.json'), 'utf8'));
    const judges = key.map((_, i) => {
      const f = path.join(out, 'judge-' + (i+1) + '.json');
      try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; }
    });
    const meta = JSON.parse(fs.readFileSync(path.join(out, 'manifest.json'), 'utf8'));
    if (meta.version !== 2 || meta.fail_at !== FAIL_AT || meta.lineups.length !== key.length)
      throw new Error('stale lineup manifest');
    for (const [i, at] of key.entries()) {
      const text = fs.readFileSync(path.join(out, 'lineup-' + (i+1) + '.txt'), 'utf8');
      const bodies = text.split(/^=== Email \d+ ===\n/m).slice(1).map(t => t.trim());
      if (digest(text) !== meta.lineups[i] || bodies.length !== 5 || !validIndex(at) ||
          digest(bodies[at-1]) !== meta.body_sha256) throw new Error('lineup or key changed');
      const j = judges[i];
      if (j && j.confidence >= FAIL_AT && (!Array.isArray(j.phrases) ||
          !j.phrases.some(q => typeof q === 'string' && q.trim() && bodies[j.pick-1]?.includes(q)) ||
          typeof j.reason !== 'string' || !j.reason.trim())) judges[i] = null;
    }
    const v = { ...verdict(key, judges), body_sha256: meta.body_sha256, fail_at: FAIL_AT };
    console.log(JSON.stringify(v, null, 1));
    if (v.missing && !v.rows.some(r => r.caught)) { console.error('INCOMPLETE: replace missing or invalid answers for this body.'); process.exit(2); }
    if (!v.pass) console.error('FAIL: rewrite the draft using the phrases the judges named, then run make again with new lineups and fresh judges. Repeat until it passes.');
    process.exit(v.pass ? 0 : 1);
  } else { console.error('usage: lineup.mjs make|score ...'); process.exit(2); }
}
