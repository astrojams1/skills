#!/usr/bin/env node
// evaluate.mjs
// Turns the metrics snapshots in the app-shorts registry into decisions: per Short (is the hook, the retention, the
// reach working?) and per series format (double down, iterate or drop). Thresholds live in ../assets/rules.json,
// each with its source, so they change with evidence rather than with code. Node 22, no dependencies.
//
//   node evaluate.mjs [--registry PATH] [--rules PATH] [--metrics PATH] [--site-metrics PATH] [--profiles DIR] [--now ISO]
//                     [--review | --models] [--app SLUG]   read-only first reads, including retired Shorts
//                     [--record]   decisions as JSON; --record writes each newly retired format, with its reason,
//                                  into the registry (retiredFormats[format])
//
// A snapshot is { at, source, views, engagedViews?, averageViewPercentage?, viewedRate?, likes?, comments?,
// shares?, subscribersGained? }; viewedRate (Studio's "viewed vs. swiped away", percent viewed) comes from Studio.
//
// Downloads come from app-marketing's metrics (app-sites marketing/metrics.jsonl): `asc-analytics` rows whose `days`
// map each date to { first, re, sources? }, where `sources` (when present) splits that day's first-time downloads by
// Apple's source type ("App Store search", "App Store browse", ...). Apple leaves out a day with no downloads, so a day the reports cover but do
// not list is zero, never unknown. The reports cover an app from its first listed day (its first-ever download once
// Apple's one-time historical snapshot is stored as an `asc-snapshot` row) through two days before that app's
// newest ongoing report processing date, or its newest listed day if later.
// Days before an app's first recorded download fall outside its observed baseline.
//
// Each Short gets a verdict 72 hours after it went public (James, 2026-12-03: "such a high inconclusive rate is
// unacceptable"):
//   weak           under 500 views: too few people saw it to sell anything
//   lifted         the app's first-time downloads from search and browse in those 72 hours beat its prior 7-day
//                  daily baseline
//   no-effect      they did not
//   kept-on-views  500+ views, but the downloads can never be known (before the app's first download or its data)
//   pending        not due yet, or Apple's data is still inside its lag (`dueAt` and `missing` say which)
// A business with no App Store record (Vegas Microworks) is judged the same way on its site's visits and leads
// (`site-visits` rows in --site-metrics: { app, source: 'site-visits', days: { date: { visits, leads } } }).
//
// Retiring (James, 2026-12-03: "poor performing shorts should be retired"): every public Short whose verdict is weak
// or no-effect gets a `retire-short` action, which takes it back to private. A format with 3 weak or no-effect
// verdicts in a row across apps is retired too, so the next Short tries a new idea. An app is never retired: it gets
// new ideas for as long as it is on sale (James, 2026-12-03: "you need to keep trying new ideas forever"). Shorts of
// one app that went public within the same 72 hours share one window and count as one judgement. A retired format
// returns only when the registry records a change that could plausibly change the result
// (retiredFormats[f].return: { at, why }); only Shorts public after that count again.

import { readFileSync, writeFileSync, existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { modelReport } from './models.mjs';
import { onSale, profileFor } from '../../app-shorts/scripts/shorts.mjs';

const DAY = 86400000;
export const RULES = fileURLToPath(new URL('../assets/rules.json', import.meta.url));
const PUBLIC = ['live', 'retired'];
// The pulledReason a retire-short action writes, so a retired Short's verdict still counts against its format.
export const RETIRED_REASON = /^Retired \((weak|no-effect)\)/;
const dateOf = t => new Date(t).toISOString().slice(0, 10);
const addDays = (date, n) => new Date(Date.parse(`${date}T00:00:00Z`) + n * DAY).toISOString().slice(0, 10);

// Each app's first-time downloads by day, from asc-analytics rows and asc-snapshot rows (Apple's one-time history).
// A day can appear in several rows (Apple reprocesses days, and older rows repeat days): the newest ongoing row's
// value wins, so a day is never counted twice. Inside the span the reports cover, a day no row lists had no downloads
// (Apple leaves such days out): from the app's first listed day (its first-ever download, once a snapshot is
// stored) through `covered`, two days before that app's latest ongoing report processing date or its newest listed
// day if later (Apple's daily numbers lag a day or two).
export function downloadDays(rows) {
  const out = {};
  const snapshotFirst = r => (r.source === 'asc-snapshot' ? 0 : 1);
  const ordered = [...rows].filter(r => ['asc-analytics', 'asc-snapshot'].includes(r.source) && r.days)
    .sort((a, b) => snapshotFirst(a) - snapshotFirst(b) || String(a.at).localeCompare(String(b.at)));
  for (const row of ordered) {
    const app = (out[row.app] ??= { days: {}, through: null, first: null, snapshot: false, covered: null });
    for (const [day, v] of Object.entries(row.days)) app.days[day] = v;
    const listed = Object.keys(row.days).sort();
    if (listed.length && (!app.first || listed[0] < app.first)) app.first = listed[0];
    if (row.source === 'asc-snapshot') app.snapshot = true;
    else {
      const done = row.processedThrough ?? row.throughDay;
      const covered = done && addDays(done, -2);
      if (covered && (!app.covered || covered > app.covered)) app.covered = covered;
    }
    if (listed.length && (!app.through || listed.at(-1) > app.through)) app.through = listed.at(-1);
  }
  for (const app of Object.values(out)) app.covered = [app.covered, app.through].filter(Boolean).sort().pop() ?? null;
  return out;
}

// Whether a day's count is known: listed, or inside the covered span (then it had none). Data without coverage
// fields (a business's site rows) knows only the days it lists.
export const knows = (data, day) => Boolean(data?.days[day])
  || Boolean(data?.covered && data.first && day <= data.covered && day >= data.first);

export function readMetrics(path) {
  if (!existsSync(path)) return [];
  return readFileSync(path, 'utf8').split('\n').filter(Boolean).map(line => { try { return JSON.parse(line); } catch { return null; } }).filter(Boolean);
}

// The verdict for one Short (see the top of this file). `data` is downloadDays()[app]; `views` the Short's latest
// public views. `what` names the data in reasons: Apple's first-time downloads, or a business's site visits and leads.
export function downloadVerdict(episode, data, rule, { now = new Date(), views = null, what = 'Apple first-time downloads' } = {}) {
  const at = episode.publishAt ?? episode.postedAt;
  const base = { episode: episode.id, app: episode.app, videoId: episode.videoId ?? null, format: episode.format ?? null, publicAt: at ?? null, views };
  const pending = (why, extra = {}) => ({ ...base, label: 'pending', why, ...extra });
  if (!at || new Date(at) > now) return pending('not public yet');
  const windowDays = Math.ceil(rule.windowHours / 24);
  const first = dateOf(at);
  const window = Array.from({ length: windowDays }, (_, i) => addDays(first, i));
  const before = Array.from({ length: rule.baselineDays }, (_, i) => addDays(first, i - rule.baselineDays));
  const dueAt = new Date(new Date(at).getTime() + rule.windowHours * 3600000).toISOString();
  if (Date.parse(dueAt) > now.getTime()) return pending(`the ${rule.windowHours} hours after it went public are not over (verdict due ${dueAt})`, { dueAt });
  if (!Number.isFinite(views)) return pending('no views read yet', { missing: 'YouTube views (run yt-api.mjs pull)' });
  // Too few people saw it to sell anything: a failure, whatever the downloads did.
  if (views < rule.minViews) return { ...base, label: 'weak', why: `${views} views, under ${rule.minViews}: too few people saw it to move downloads` };
  // The whole window must be known; the baseline needs minBaselineDays known days.
  const known = before.filter(d => knows(data, d));
  const unknown = [...window.filter(d => !knows(data, d)), ...(known.length < rule.minBaselineDays ? before.filter(d => !knows(data, d)) : [])];
  if (unknown.length) {
    // Apple's numbers lag: wait out the grace days, then judge on views, since the downloads will never come.
    const graceEnds = new Date(Date.parse(dueAt) + rule.dataGraceDays * DAY).toISOString();
    if (Date.parse(graceEnds) > now.getTime()) return pending(`${what} not in yet for ${unknown.join(', ')} (verdict on views from ${graceEnds} if they never come)`, { dueAt: graceEnds, missing: `${what} for ${unknown.join(', ')}` });
    return { ...base, label: 'kept-on-views', why: `${views} views; ${what} unknown for ${unknown.join(', ')}, so judged on views: enough people saw it` };
  }
  const wanted = rule.sources.map(x => x.toLowerCase());
  const bySource = [...window, ...known].filter(d => data.days[d]).every(d => data.days[d].sources);
  const count = d => {
    const v = data.days[d];
    if (!v) return 0;
    if (!bySource) return v.first ?? 0;
    return Object.entries(v.sources).filter(([k]) => wanted.includes(k.toLowerCase())).reduce((sum, [, n]) => sum + (Number(n) || 0), 0);
  };
  const total = window.reduce((sum, d) => sum + count(d), 0);
  const perDay = known.reduce((sum, d) => sum + count(d), 0) / known.length;
  const expected = perDay * windowDays;
  const needed = Math.max(rule.minExtra, rule.z * Math.sqrt(Math.max(expected, 1)));
  const result = { ...base, window: { days: window, downloads: total }, baseline: { days: known.length, perDay: Math.round(perDay * 100) / 100 },
    expected: Math.round(expected * 10) / 10, needed: Math.ceil(needed), basis: bySource ? rule.sources.join(' + ') : 'all first-time downloads (no per-day sources yet)' };
  const why = `${total} in ${windowDays} days vs ${result.expected} expected, after ${views} views`;
  if (total - expected >= needed) return { ...result, label: 'lifted', why };
  return { ...result, label: 'no-effect', why };
}

// A business's site visits and leads by day, from site-visits rows (newest row wins per day, like downloadDays).
export function siteDays(rows) {
  const out = {};
  for (const row of [...rows].filter(r => r.source === 'site-visits' && r.days).sort((a, b) => String(a.at).localeCompare(String(b.at)))) {
    const site = (out[row.app] ??= { days: {}, through: null });
    for (const [day, v] of Object.entries(row.days)) site.days[day] = v;
  }
  return out;
}

// The verdict for a business's Short: visits tested like downloads, and lifted too when its window brings at least
// `site.leadsExtra` more leads than its baseline predicts.
export function siteVerdict(episode, data, rule, { now = new Date(), views = null } = {}) {
  const what = 'site visits and leads';
  const asDays = key => (data ? { days: Object.fromEntries(Object.entries(data.days).map(([d, v]) => [d, { first: Number(v[key]) || 0 }])), through: data.through } : data);
  const visits = downloadVerdict(episode, asDays('visits'), { ...rule, sources: [] }, { now, views, what });
  if (visits.label !== 'no-effect') return { ...visits, basis: 'site visits' };
  const leads = downloadVerdict(episode, asDays('leads'), { ...rule, sources: [], minExtra: rule.site.leadsExtra, z: 0 }, { now, views, what });
  if (leads.label === 'lifted') return { ...leads, basis: 'site leads', why: `leads: ${leads.why}` };
  return { ...visits, basis: 'site visits and leads', why: `${visits.why}; leads ${leads.window.downloads} vs ${leads.expected} expected` };
}

// Whether an app has no App Store record, so its Shorts are judged on its site, not on downloads.
const isBusiness = app => Boolean(app) && !(app.team || app.ascAppId);

// Verdicts that fail a Short: it is retired, and it is a strike against its format.
export const FAILED = ['weak', 'no-effect'];
const JUDGED = ['lifted', 'kept-on-views', ...FAILED];

// The format three-strikes rule. Judged verdicts only; Shorts of one app whose windows start within the same 72 hours
// are one judgement (failed only if all of them failed). Apps are never retired (James, 2026-12-03). Returns the
// retired formats with reasons.
export function decommission(verdicts, registry, rule, { now = new Date() } = {}) {
  const sinceReturn = at => v => !at || Date.parse(v.publicAt) > Date.parse(at);
  const judgements = list => {
    const groups = [];
    for (const v of [...list].sort((a, b) => a.publicAt.localeCompare(b.publicAt))) {
      const last = groups.at(-1);
      if (last && last.app === v.app && Date.parse(v.publicAt) - Date.parse(last.start) < rule.windowHours * 3600000) {
        last.episodes.push(v.episode);
        if (!FAILED.includes(v.label)) last.failed = false;
      } else groups.push({ app: v.app, start: v.publicAt, failed: FAILED.includes(v.label), episodes: [v.episode], downloads: v.window?.downloads, expected: v.expected });
    }
    return groups;
  };
  const judged = verdicts.filter(v => JUDGED.includes(v.label) && v.publicAt);
  const verdictOf = (groups, n, what) => {
    const lastN = groups.slice(-n);
    if (lastN.length < n || lastN.some(g => !g.failed)) return null;
    const why = `${what}: its last ${n} judged Shorts were weak or had no effect (${lastN.map(g => g.episodes.join('+')).join(', ')})`;
    const out = { why, strikes: lastN.map(g => g.episodes).flat(), at: now.toISOString() };
    // Say when the strikes cannot tell a dud from noise (marketing-research brief of 2026-11-30): with few downloads
    // expected, a Short that doubled them would often still read no-effect three times. The retirement stands; the
    // note keeps the verdict honest and tells the next run what a return needs.
    if (lastN.every(g => Number.isFinite(g.downloads) && Number.isFinite(g.expected))) {
      const pooled = { downloads: lastN.reduce((s, g) => s + g.downloads, 0), expected: Math.round(lastN.reduce((s, g) => s + g.expected, 0) * 10) / 10 };
      out.pooled = pooled;
      out.tooFew = false;
      if (Number.isFinite(rule.lowPowerExpected) && pooled.expected < rule.lowPowerExpected) {
        out.tooFew = true;
        out.why = `${why}; too few to tell: ${pooled.downloads} against ${pooled.expected} expected across the ${n} windows`;
      }
    }
    return out;
  };
  const formats = [];
  for (const format of [...new Set(judged.map(v => v.format).filter(Boolean))].sort()) {
    const back = registry.retiredFormats?.[format]?.return?.at;
    const groups = judgements(judged.filter(v => v.format === format).filter(sinceReturn(back)));
    const out = verdictOf(groups, rule.formatStrikes, `format "${format}" retired`);
    if (out) formats.push({ format, ...out });
  }
  return { formats };
}

// Whether a format is retired now: by this run's verdicts, or recorded earlier with no return since.
const recordedRetired = r => r?.at && !(r.return?.at && Date.parse(r.return.at) > Date.parse(r.at));

export function quantile(values, q) {
  const v = values.filter(x => Number.isFinite(x)).sort((a, b) => a - b);
  if (!v.length) return null;
  const i = (v.length - 1) * q, lo = Math.floor(i), hi = Math.ceil(i);
  return v[lo] + (v[hi] - v[lo]) * (i - lo);
}
const median = values => quantile(values, 0.5);

// The channel's own cut-offs for a metric once it has enough Shorts; the rule's fixed fallbacks before that.
export function cutoffs(values, rule, minSample) {
  const v = values.filter(x => Number.isFinite(x));
  if (v.length >= minSample) return { weak: quantile(v, rule.weakQuantile), strong: rule.strongQuantile ? quantile(v, rule.strongQuantile) : null, basis: `channel (${v.length} Shorts)` };
  return { weak: rule.fallbackWeak, strong: rule.fallbackStrong ?? null, basis: 'fallback (low confidence)' };
}

// The latest snapshot and the age (days since posting) it was taken at.
export function latest(episode) {
  const posted = episode.publishAt ?? episode.postedAt;
  const snaps = (episode.metrics ?? []).filter(m => m.at).sort((a, b) => a.at.localeCompare(b.at));
  const snap = snaps.at(-1);
  if (!snap || !posted) return null;
  return { ...snap, age: (new Date(snap.at) - new Date(posted)) / DAY, reach: snap.engagedViews ?? snap.views ?? 0 };
}

export function evaluate(registry, rules, { now = new Date(), downloads = {}, sites = {}, profiles = [] } = {}) {
  // `sameVideoAs` marks a re-upload of another Short's video: one creative, read and judged once (under the original).
  const live = registry.episodes.filter(e => PUBLIC.includes(e.status) && !e.sameVideoAs);
  const reads = live.map(e => ({ e, m: latest(e) })).filter(x => x.m && x.m.age >= rules.minAgeDays);
  const baseline = median(reads.map(x => x.m.reach));
  const hook = cutoffs(reads.map(x => x.m.viewedRate), rules.hook, rules.comparison.minSample);
  const retention = cutoffs(reads.map(x => x.m.averageViewPercentage), rules.retention, rules.comparison.minSample);
  const shorts = [], actions = [];

  for (const { e, m } of reads) {
    if (e.legacy) continue;
    const notes = [];
    const perK = n => (Number.isFinite(n) && m.reach ? (n / m.reach) * 1000 : null);
    if (Number.isFinite(m.viewedRate)) {
      if (m.viewedRate < hook.weak) notes.push({ signal: 'hook', verdict: 'weak', detail: `${m.viewedRate}% viewed (under ${Math.round(hook.weak)}%, ${hook.basis}): rewrite the first second, not the rest` });
      else if (hook.strong !== null && m.viewedRate >= hook.strong) notes.push({ signal: 'hook', verdict: 'strong', detail: `${m.viewedRate}% viewed` });
    }
    if (Number.isFinite(m.averageViewPercentage)) {
      if (m.averageViewPercentage < retention.weak) notes.push({ signal: 'retention', verdict: 'weak', detail: `${m.averageViewPercentage}% average viewed (under ${Math.round(retention.weak)}%, ${retention.basis}): cut the slow middle or land the payoff sooner` });
      else if (m.averageViewPercentage >= rules.retention.loops) notes.push({ signal: 'retention', verdict: 'loops', detail: `${m.averageViewPercentage}% average viewed: people rewatch; keep the loop` });
    }
    if (baseline) {
      const ratio = m.reach / baseline;
      if (ratio >= rules.reach.outperform) notes.push({ signal: 'reach', verdict: 'outperformer', detail: `${m.reach} views, ${ratio.toFixed(1)}x the channel median` });
      else if (ratio <= rules.reach.underperform) notes.push({ signal: 'reach', verdict: 'underperformer', detail: `${m.reach} views, ${ratio.toFixed(2)}x the channel median` });
    }
    const subs = perK(m.subscribersGained);
    if (subs !== null && subs >= rules.subscribersPer1k.strong) notes.push({ signal: 'subscribers', verdict: 'strong', detail: `${subs.toFixed(1)} subscribers per 1,000 views` });
    shorts.push({ episode: e.id, app: e.app, format: e.format ?? null, age: Math.round(m.age), reach: m.reach, notes });
  }

  // Verdicts: every Short that has gone public (scheduled ones whose time passed included), legacy ones too, and the
  // ones a run already retired (their verdicts still count against their format).
  const wasRetired = e => e.status === 'pulled' && RETIRED_REASON.test(e.pulledReason ?? '');
  const publicNow = registry.episodes.filter(e => !e.sameVideoAs && (PUBLIC.includes(e.status) || e.status === 'scheduled' || wasRetired(e)) && (e.publishAt ?? e.postedAt) && new Date(e.publishAt ?? e.postedAt) <= now);
  const verdicts = publicNow.map(e => {
    const snap = (e.metrics ?? []).filter(m => Number.isFinite(m.views)).sort((a, b) => a.at.localeCompare(b.at)).at(-1);
    const judge = isBusiness(registry.apps?.[e.app]) ? siteVerdict : downloadVerdict;
    const v = judge(e, (isBusiness(registry.apps?.[e.app]) ? sites : downloads)[e.app], rules.downloads, { now, views: snap ? snap.views : null });
    const day = dateOf(e.publishAt ?? e.postedAt);
    const overlaps = publicNow.filter(o => o !== e && o.app === e.app && Math.abs(Date.parse(dateOf(o.publishAt ?? o.postedAt)) - Date.parse(day)) / DAY <= rules.downloads.baselineDays).map(o => o.id);
    return overlaps.length ? { ...v, overlaps } : v;
  });
  const label = id => verdicts.find(v => v.episode === id)?.label ?? 'pending';
  for (const s of shorts) s.downloads = label(s.episode);
  const retired = decommission(verdicts, registry, { ...rules.decommission, windowHours: rules.downloads.windowHours }, { now });
  const formatRetired = f => Boolean(f) && (retired.formats.some(r => r.format === f) || recordedRetired(registry.retiredFormats?.[f]));
  // Every public Short that failed is taken back to private (James, 2026-12-03).
  for (const v of verdicts) {
    const e = registry.episodes.find(x => x.id === v.episode);
    if (!FAILED.includes(v.label) || !PUBLIC.includes(e?.status)) continue;
    actions.push({ kind: 'retire-short', episode: v.episode, app: v.app, videoId: v.videoId, why: `${v.label}: ${v.why}`,
      run: `node yt-api.mjs unschedule --episode ${v.episode} --live --reason ${JSON.stringify(`Retired (${v.label}): ${v.why}`)} --confirm` });
  }
  for (const r of retired.formats) actions.push({ kind: 'retire-format', format: r.format, why: r.why });

  // Formats: decide only with enough mature episodes, so one unlucky post does not kill a series.
  const byFormat = {};
  for (const s of shorts) if (s.format && s.age >= rules.format.readAgeDays) (byFormat[`${s.app}/${s.format}`] ??= []).push(s);
  const formats = Object.entries(byFormat).map(([key, list]) => {
    const [app, format] = key.split('/');
    const reach = median(list.map(s => s.reach));
    const weakHooks = list.filter(s => s.notes.some(n => n.signal === 'hook' && n.verdict === 'weak')).length;
    const expanded = list.filter(s => baseline && s.reach >= baseline * rules.reach.outperform).length;
    const lifted = list.filter(s => s.downloads === 'lifted').length, flat = list.filter(s => s.downloads === 'no-effect').length;
    let decision = 'continue', why = `${list.length} episodes, median ${reach} views, downloads ${lifted} lifted / ${flat} no effect`, provisional = false;
    // Downloads decide a double-down: views alone never do. While no episode has a download verdict yet, a
    // double-down on views stands but is provisional.
    const onViews = list.length >= rules.format.minEpisodes && baseline && reach >= baseline * rules.format.doubleDown;
    if (formatRetired(format)) { decision = 'retired'; why += ': retired after no-effect Shorts across apps'; }
    else if (lifted >= rules.downloads.formatLifted) { decision = 'double-down'; why += `: ${lifted} Shorts lifted downloads, raise its cadence`; }
    else if (list.length < rules.format.minEpisodes) { decision = 'wait'; why += `; judge after ${rules.format.minEpisodes}`; }
    else if (onViews && lifted) { decision = 'double-down'; why += ` (≥${rules.format.doubleDown}x channel median, and downloads lifted): raise its cadence`; }
    else if (onViews && !flat) { decision = 'double-down'; provisional = true; why += ` (≥${rules.format.doubleDown}x channel median); provisional: no download verdict yet`; }
    else if (onViews) { decision = 'iterate'; why += ` (≥${rules.format.doubleDown}x channel median) but downloads did not move: keep the look, make the way to the app plainer`; }
    else if (list.length >= rules.format.retireAfter && !expanded && !lifted) { decision = 'drop'; why += `, none left the seed audience: retire it and try another shape`; }
    else if (weakHooks) { decision = 'iterate'; why += `; ${weakHooks} weak hooks: new hook lines, same format`; }
    return { app, format, decision, ...(provisional ? { provisional } : {}), why, episodes: list.map(s => s.episode) };
  });

  for (const f of formats) if (['double-down', 'drop', 'iterate'].includes(f.decision)) actions.push({ kind: `format-${f.decision}`, app: f.app, format: f.format, ...(f.provisional ? { provisional: true } : {}), why: f.why });
  // The next episode follows downloads first, then views. A Short whose views did not move downloads gets no
  // make-next-episode; one whose download verdict is still out gets a provisional one.
  for (const v of verdicts) if (v.label === 'lifted' && PUBLIC.includes(registry.episodes.find(e => e.id === v.episode)?.status)) actions.push({ kind: 'make-next-episode', app: v.app, format: registry.episodes.find(e => e.id === v.episode)?.format ?? null, why: `${v.episode}: lifted downloads (${v.why})` });
  for (const s of shorts) for (const n of s.notes) {
    if (n.verdict !== 'outperformer' || s.downloads === 'lifted' || formatRetired(s.format)) continue;
    if (FAILED.includes(s.downloads)) actions.push({ kind: 'point-to-the-app', app: s.app, format: s.format, why: `${s.episode}: ${n.detail}, but downloads did not move: make the search phrase plainer on screen and in the description` });
    else actions.push({ kind: 'make-next-episode', app: s.app, format: s.format, provisional: true, why: `${s.episode}: ${n.detail}; downloads not judged yet` });
  }

  // Apps the channel has not shown in a long time get a nudge, so the calendar does not starve them. A pulled,
  // held or superseded Short does not count as shown. An app not on sale gets no Short, so no nudge (app-shorts).
  // Every app on sale keeps getting new ideas: none is ever retired from Shorts (James, 2026-12-03).
  for (const [slug, app] of Object.entries(registry.apps ?? {})) {
    if (app.active === false || !onSale(app, profileFor(profiles, slug))) continue;
    const last = registry.episodes.filter(e => e.app === slug && [...PUBLIC, 'scheduled'].includes(e.status)).map(e => e.publishAt ?? e.postedAt).filter(Boolean).sort().pop();
    const idle = last ? (now - new Date(last)) / DAY : Infinity;
    if (idle > rules.idleAppDays) actions.push({ kind: 'produce', app: slug, why: last ? `no live or scheduled Short for ${Math.floor(idle)} days` : 'no live or scheduled Short' });
  }
  return { baseline, cutoffs: { hook, retention }, shorts, downloads: verdicts, formats, retired, actions };
}

// Compare Shorts at their first checkpoint, before a decision to take one private can hide it.
// Use the verdict set so aliases, manual removals and unpublished ideas stay out. This never feeds actions.
export function reviewShorts(registry, verdicts, rules, now, app) {
  const byId = new Map(registry.episodes.map(e => [e.id, e]));
  const rows = [], missing = [];
  const { minAgeDays: from } = rules, until = rules.format.readAgeDays;
  for (const v of verdicts) {
    const e = byId.get(v.episode);
    if (e.kind === 'walkthrough' || (app && e.app !== app)) continue;
    const start = Date.parse(v.publicAt);
    if (now - start < from * DAY) continue;
    const end = e.pulledAt ? Math.min(+now, Date.parse(e.pulledAt)) : +now;
    const read = (e.metrics ?? []).filter(m => {
      const at = Date.parse(m.at), age = (at - start) / DAY;
      return at <= end && age >= from && age < until && Number.isFinite(m.engagedViews);
    }).sort((a, b) => Date.parse(a.at) - Date.parse(b.at))[0];
    if (!read) {
      missing.push(e.id);
      continue;
    }
    const perK = n => Number.isFinite(n) && read.engagedViews > 0 ? 1000 * n / read.engagedViews : null;
    rows.push({
      episode: e.id, app: e.app, format: v.format, status: e.status, at: read.at,
      ageHours: Math.round((Date.parse(read.at) - start) / 3600000),
      engagedViews: read.engagedViews, viewedRate: read.viewedRate ?? null,
      averageViewDuration: read.averageViewDuration ?? null, averageViewPercentage: read.averageViewPercentage ?? null,
      subscribersGained: read.subscribersGained ?? null, subscribersPer1k: perK(read.subscribersGained),
      shares: read.shares ?? null, sharesPer1k: perK(read.shares),
      outcome: v.label, basis: v.basis ?? null, overlaps: v.overlaps ?? [],
    });
  }
  const summary = {};
  for (const key of ['engagedViews', 'viewedRate', 'averageViewDuration', 'averageViewPercentage', 'subscribersPer1k', 'sharesPer1k']) {
    const values = rows.map(row => row[key]).filter(Number.isFinite);
    summary[key] = { count: values.length, median: median(values) };
  }
  return { fromDay: from, beforeDay: until, summary, missing, rows: rows.sort((a, b) => b.engagedViews - a.engagedViews) };
}

// Maps app-marketing's app ids to registry slugs through each marketing profile's `shortsSlug`.
export function downloadsBySlug(rows, profiles) {
  const byId = downloadDays(rows), out = {};
  for (const p of profiles) if (byId[p.id]) out[p.shortsSlug ?? p.id] = byId[p.id];
  return out;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const args = process.argv.slice(2);
  const option = (name, fallback) => { const i = args.indexOf(name); return i >= 0 ? args.splice(i, 2)[1] : fallback; };
  const registryPath = option('--registry', '/Volumes/ssd/projects/app-shorts/registry.json');
  const registry = JSON.parse(readFileSync(registryPath, 'utf8'));
  const rules = JSON.parse(readFileSync(option('--rules', RULES), 'utf8'));
  const dir = option('--profiles', '/Volumes/ssd/code/app-sites/marketing/apps');
  const profiles = existsSync(dir) ? readdirSync(dir).filter(f => f.endsWith('.json')).map(f => JSON.parse(readFileSync(join(dir, f), 'utf8'))) : [];
  const downloads = downloadsBySlug(readMetrics(option('--metrics', '/Volumes/ssd/code/app-sites/marketing/metrics.jsonl')), profiles);
  const sites = siteDays(readMetrics(option('--site-metrics', '/Volumes/ssd/projects/app-shorts/site-metrics.jsonl')));
  const now = new Date(option('--now', new Date().toISOString()));
  const result = evaluate(registry, rules, { now, downloads, sites, profiles });
  const models = args.includes('--models');
  const review = models || args.includes('--review');
  if (!review && args.includes('--record')) {
    // Other makers write the registry meanwhile: read it again and change only the retirement fields.
    const fresh = JSON.parse(readFileSync(registryPath, 'utf8'));
    for (const r of result.retired.formats) if (!recordedRetired(fresh.retiredFormats?.[r.format])) (fresh.retiredFormats ??= {})[r.format] = { at: r.at, why: r.why, strikes: r.strikes };
    writeFileSync(registryPath, JSON.stringify(fresh, null, 2) + '\n');
  }
  const report = review ? reviewShorts(registry, result.downloads, rules, now, option('--app', null)) : result;
  console.log(JSON.stringify(models ? modelReport(registry, report, isBusiness) : report, null, 2));
}
