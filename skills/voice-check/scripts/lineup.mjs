#!/usr/bin/env node
// Blind lineup for the voice check. Hides a draft among real emails James typed, so a fresh judge can try to spot it.
//   node lineup.mjs make --samples FILE --draft FILE --out DIR [--lineups 2] [--seed N]
//   node lineup.mjs score --out DIR          (reads DIR/judge-<i>.json: {"pick": n, "confidence": 0-100, "phrases": [...]})
// The key stays in DIR/key.json; never show it, or this script's output from `make`, to a judge.
import fs from 'node:fs';
import path from 'node:path';

export const FAIL_AT = 60; // judge confidence; calibration in references/calibration.md

function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32); }
function shuffle(a, r) { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; }

// Same layout for every email, so line wrapping can't give the draft away: James's samples carry Gmail's hard wraps
// at about 72 characters and drafts don't. Paragraph breaks stay; single line breaks inside a paragraph become spaces.
export function normalize(text) {
  return String(text).replace(/\r\n/g, '\n').trim().split(/\n\s*\n/)
    .map((p) => p.replace(/\s*\n\s*/g, ' ').replace(/[ \t]+/g, ' ').trim()).filter(Boolean).join('\n\n');
}

export function makeLineups(samples, draft, { lineups = 2, perLineup = 4, seed = Date.now() } = {}) {
  samples = samples.map(normalize); draft = normalize(draft);
  if (samples.length < perLineup) throw new Error(`need at least ${perLineup} samples, have ${samples.length}`);
  const r = rng(seed);
  return Array.from({ length: lineups }, () => {
    const items = shuffle([...shuffle(samples, r).slice(0, perLineup), draft], r);
    return { text: items.map((t, i) => `=== Email ${i + 1} ===\n${t.trim()}`).join('\n\n'), draftAt: items.indexOf(draft) + 1 };
  });
}

// A draft fails when any judge picks it with confidence at or above FAIL_AT.
export function verdict(key, judges) {
  const rows = key.map((k, i) => {
    const j = judges[i];
    if (!j) return { lineup: i + 1, missing: true };
    const caught = Number(j.pick) === k && Number(j.confidence) >= FAIL_AT;
    return { lineup: i + 1, picked: Number(j.pick), confidence: Number(j.confidence), draftAt: k, caught, phrases: caught ? j.phrases ?? [] : [] };
  });
  const missing = rows.some((r) => r.missing);
  return { pass: !missing && !rows.some((r) => r.caught), missing, rows };
}

function arg(name, def) { const i = process.argv.indexOf(`--${name}`); return i > -1 ? process.argv[i + 1] : def; }

if (import.meta.url === `file://${process.argv[1]}`) {
  const cmd = process.argv[2], out = arg('out');
  if (!out) { console.error('--out DIR is required'); process.exit(2); }
  if (cmd === 'make') {
    const raw = JSON.parse(fs.readFileSync(arg('samples'), 'utf8'));
    const samples = raw.map((s) => (typeof s === 'string' ? s : s.body)).filter(Boolean);
    const draft = fs.readFileSync(arg('draft'), 'utf8').trim();
    const ls = makeLineups(samples, draft, { lineups: Number(arg('lineups', 2)), seed: Number(arg('seed', Date.now())) });
    fs.mkdirSync(out, { recursive: true });
    ls.forEach((l, i) => fs.writeFileSync(path.join(out, `lineup-${i + 1}.txt`), l.text));
    fs.writeFileSync(path.join(out, 'key.json'), JSON.stringify(ls.map((l) => l.draftAt)));
    console.log(ls.map((_, i) => path.join(out, `lineup-${i + 1}.txt`)).join('\n'));
  } else if (cmd === 'score') {
    const key = JSON.parse(fs.readFileSync(path.join(out, 'key.json'), 'utf8'));
    const judges = key.map((_, i) => { const f = path.join(out, `judge-${i + 1}.json`); return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : null; });
    const v = verdict(key, judges);
    console.log(JSON.stringify(v, null, 1));
    if (!v.pass) console.error('FAIL: rewrite the draft using the phrases the judges named, then run make again with new lineups and fresh judges. Repeat until it passes.');
    process.exit(v.pass ? 0 : 1);
  } else { console.error('usage: lineup.mjs make|score ...'); process.exit(2); }
}
