#!/usr/bin/env node
// shorts.mjs
// The app-shorts registry: which apps the owner ships, which Shorts exist for each, and which public Shorts are due
// a metrics read. A finished Short goes public at once; nothing is scheduled into the future (James, 2026-11-12). One JSON file (default /Volumes/ssd/projects/app-shorts/registry.json)
// is the record every run reads first and writes last. Node 22, no dependencies.
//
//   node shorts.mjs roster [--code DIR]            apps found from app-release.config.json files (main checkouts first)
//   node shorts.mjs sync [--code DIR]              add newly found apps to the registry; never removes or edits any
//   node shorts.mjs record <episode.json>          add or update one episode (matched by id); refuses a made episode
//                                                  whose phrase is not the profile's, whose description's first line
//                                                  lacks it, or whose title hides the app's name past 40 characters;
//                                                  any episode past "idea" (except "held") for an app not on sale; and a
//                                                  rendered or scheduled one without a passing rules checklist, or whose
//                                                  music was not claimed first
//   node shorts.mjs phrase <app> [--try "a|b"]      how a Short ends: the search phrase the App Store's search finds the
//                                                  app with ("search"), or, when none does yet, its exact store name
//                                                  ("name": the end card says it is on the App Store)
//   node shorts.mjs claim <episode> --app A --music "loop|loop"   claim the music beds when the episode is started;
//                                                  refuses a bed used by a Short public within 14 days
//   node shorts.mjs check                          the pre-publish check of every scheduled Short: on sale, title,
//                                                  phrase, rules checklist and the business's banned words. A Short
//                                                  scheduled more than an hour ahead is a defect: make it public now
//                                                  (yt-api.mjs publish) or hold it
//   node shorts.mjs notes <script-review.json>     the script writer's notes: every round so far tallied by score,
//                                                  the scores never at the mean the gate needs, the mechanic beats named
//   node shorts.mjs views                          per app: Shorts views on public Shorts only, and whether a live or
//                                                  scheduled Short exists (what app-marketing reads)
//   node shorts.mjs rules <app> [--checklist FILE --episode ID]   the reviewer pack's rules: this skill's, the app's
//                                                  or business's own, and the owner's recorded verdicts (exits 1 if a
//                                                  source is missing); --checklist writes (or tops up) the per-rule
//                                                  checklist each rule is marked pass or fail in, with its evidence;
//                                                  with --episode it also points that episode's rulesChecklist at FILE
//   node shorts.mjs due                            live Shorts due a metrics read (3, 7, 28 days), scheduled ones now live,
//                                                  scheduled ones to hold (app not on sale), held ones to re-check, and
//                                                  public ones missing the pinned comment or Related video (followUp)
//   node shorts.mjs mark <episode> [--pinned COMMENT_ID] [--related VIDEO_ID] [--tiktok URL | --tiktok-skip WHY]   record a comment pinned,
//                                                  a Related video set in Studio, or the Short's TikTok cross-post
//                                                  (guidelines.md, "After it is public")
//   node shorts.mjs link <app> <campaign>          the app's App Store link with a campaign token, for attribution
//   node shorts.mjs status                         per app: episodes by status, last post, next due (none for an app
//                                                  retired from Shorts: youtube-growth evaluate.mjs --record)
//
// --registry PATH, --profiles DIR and --now ISO-TIME work with every command (the last for tests and dry runs).

import { readFileSync, writeFileSync, readdirSync, existsSync, statSync, mkdirSync, renameSync, openSync, closeSync, unlinkSync } from 'node:fs';
import { join, dirname, isAbsolute, resolve as absolute } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { checkVoice } from '../../youtube-shorts/scripts/voice-review.mjs';

// Analytics settle 48–72 hours after the day they describe, so the first real read is at day 3.
export const READS = [3, 7, 28];
// What each status means on the channel:
//   idea, recorded, rendered   not on YouTube yet
//   scheduled                  on YouTube, private, with a publish time: a defect since 2026-11-12, made public at once
//   held                       on YouTube, private, no publish time: made for an app that is not on sale, kept until
//                              it is, then re-checked against the current rules before it is scheduled
//   live                       public
//   retired                    still public, but its series stopped (a Short a run retires for failing is "pulled")
//   pulled                     taken back to private (by the owner or a run); never counts as a Short
//   superseded                 replaced by a remake before it was ever uploaded
export const STATUSES = ['idea', 'recorded', 'rendered', 'scheduled', 'held', 'live', 'retired', 'pulled', 'superseded'];
export const PUBLIC = ['live', 'retired'];
export const ON_CHANNEL = ['scheduled', ...PUBLIC];
// A made episode is one a viewer could see: it needs a search phrase before it is recorded at these statuses.
const MADE = ['rendered', 'scheduled', 'live', 'retired'];
// Statuses that mean a Short is being made or is on its way to viewers. An app not on sale gets none of them.
const MAKING = ['recorded', ...MADE];
const DAY = 86400000;
const SKILL = fileURLToPath(new URL('..', import.meta.url));
export const PROFILES = '/Volumes/ssd/code/app-sites/marketing/apps';

const postedAt = e => e.publishAt ?? e.postedAt ?? null;
const onChannel = e => ON_CHANNEL.includes(e.status);

export function emptyRegistry() {
  return { version: 1, channel: {}, teams: {}, apps: {}, episodes: [] };
}

// Apps from every app-release.config.json under the code directory. A repository's main checkout wins over its
// worktrees (several may hold the same bundle ID).
export function roster(codeDir) {
  const found = new Map();
  for (const name of readdirSync(codeDir).sort()) {
    const config = join(codeDir, name, 'app-release.config.json');
    if (!existsSync(config)) continue;
    let c;
    try { c = JSON.parse(readFileSync(config, 'utf8')); } catch { continue; }
    const bundle = c.ios?.bundleId ?? c.android?.packageName ?? c.slug;
    if (!bundle) continue;
    const main = existsSync(join(codeDir, name, '.git')) && statSync(join(codeDir, name, '.git')).isDirectory();
    const app = { slug: c.slug ?? name, name: c.app ?? c.slug ?? name, type: c.type ?? null, team: c.ios?.teamId ?? null,
      ascAppId: c.ios?.ascAppId ?? null, bundleId: bundle, repository: join(codeDir, name), main };
    const prior = found.get(bundle);
    if (!prior || (main && !prior.main)) found.set(bundle, app);
  }
  return [...found.values()].sort((a, b) => a.slug.localeCompare(b.slug));
}

export function sync(registry, apps) {
  const added = [];
  for (const app of apps) {
    if (registry.apps[app.slug]) continue;
    registry.apps[app.slug] = { name: app.name, type: app.type, team: app.team, ascAppId: app.ascAppId,
      repository: app.repository, cadenceDays: 7, formats: [], active: true };
    added.push(app.slug);
  }
  return added;
}

// Whether a viewer can get the app today, so a Short may be made or published for it (James, 2026-11-12: "why have
// we been creating giraffe stretch youtube shorts if the app is not even released in the app store yet?"). Yes when
// its marketing profile's stage is "live" (app-marketing flips it when Apple's lookup finds the app), or the profile's
// `preorder` names a live pre-order page. An App Store app with no profile is unconfirmed, so no. An entry with no App
// Store record at all (no team, no ascAppId), such as a local business, is not an app and this rule does not hold it.
// An app marketed outside app-marketing (Pipsqueak, by its own go-to-market routine) has no profile, so its registry
// entry carries `stage: "live"` once Apple's lookup finds it (2026-12-02: without it every gate read Pipsqueak as not
// on sale, and its Short went up around them).
export function onSale(app, profile) {
  if (profile) return profile.stage === 'live' || /^https:\/\//.test(profile.preorder ?? '');
  if (app?.stage) return app.stage === 'live';
  return !(app?.team || app?.ascAppId);
}

// Why an episode cannot be recorded as it stands, or null. Shorts exist to win downloads, so an app not on sale gets
// no Short: nothing past "idea" except "held". Links in Shorts do not click, so a viewer finds the app only by
// searching: a made episode's phrase must exist and lead the description. Legacy Shorts predate both rules.
// The player shows about the first 40 characters of a title over a Short, so the app's store name or its verified
// search phrase must sit whole inside them (part of a name can be ordinary words: "the data center" is not
// "Data Center: AI Frontier").
export const TITLE_VISIBLE = 40;
const plain = text => String(text ?? '').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
export function titleNamesApp(title, names) {
  const wanted = [names].flat().map(plain).filter(Boolean);
  const shown = plain(String(title ?? '').slice(0, TITLE_VISIBLE));
  return !wanted.length || !title || wanted.some(n => shown.includes(n));
}

// The phrase a profile says a Short ends on, and its rank on the App Store's search (null: no phrase finds the app
// yet, so the phrase is the exact store name and the end card says it is on the App Store).
export function profilePhrase(profile) {
  const sp = profile?.searchPhrase;
  if (typeof sp === 'string') return { phrase: sp, rank: 1 };
  return sp?.phrase ? { phrase: sp.phrase, rank: sp.rank ?? null } : null;
}

// Every reason a made episode cannot be found or should not exist. For a business with no App Store record and no
// profile (Vegas Microworks), its registry name is the name and the phrase.
// Production notes and caution lines (how it was filmed, that it was staged, what was sped up or drawn in) stay out of
// descriptions and captions: the owner's rule (2026-11-12) is that staged or scripted footage gets no self-imposed
// caution lines or disclaimers. Disclaimers and disclosures are out too (James, 2026-12-02: "People don't care that
// the voice is computer generated ... it is not going to help us sell"): one the product owes its users lives in the
// product, and YouTube's own rule is met with YouTube's upload setting, never in text.
export const CAUTION = /\b(computer[- ]generated|ai[- ](generated|voice|voiced)|synthetic voice|text[- ]to[- ]speech|not a (real )?person'?s?( voice)?|not (medical|legal|financial) advice|not a (diagnosis|substitute)|for (informational|entertainment) purposes|results (may|can) vary|disclaimer|staged|unedited|not by a person|filmed in the real|drawn in|sped up|slowed (down|to)|recorded (from|at|in|on)|nothing (in|that happens in) .{0,40}(is|was) edited|offline (round|game) against|(vs|against) (bots|computer worms))\b/i;
export function cautionProblems(id, text, where = 'description') {
  const hit = (text ?? '').match(CAUTION);
  return hit ? [`${id}: the ${where} carries a production note or caution line ("${hit[0]}"); the owner's rule (2026-11-12): no self-imposed caution lines or disclaimers, and (2026-12-02) no disclosures in marketing. Cut it`] : [];
}
// The words a name is made of, compared without case or accents ("Füd" matches "fud").
export const nameWords = text => String(text ?? '').normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().split(/[^\p{L}\p{N}]+/u).filter(Boolean);
// A Short ends on the app's name as people say it: every word of the phrase comes from the app's name. Never the
// developer's name or words added to win the search rank (James, 2026-12-02, on "Pipsqueak Ouro": "The app's name is
// Pipsqueak ... a really weird way to frame this whole thing").
export function phraseFromName(phrase, ...names) {
  const allowed = new Set(names.flatMap(nameWords));
  const words = nameWords(phrase);
  return words.length > 0 && allowed.size > 0 && words.every(w => allowed.has(w));
}
export function findability(episode, { profile = null, app = null } = {}) {
  if (episode.legacy) return [];
  if (MAKING.includes(episode.status) && !onSale(app, profile)) {
    return [`${episode.id}: ${episode.app} is not on sale, so it gets no Short. Keep it as "idea", or "held" (private, no publish time) if it is on YouTube, until its marketing profile's stage is live`];
  }
  if (!MADE.includes(episode.status)) return [];
  const business = !profile && app && !(app.team || app.ascAppId) ? app.name : null;
  const wanted = profilePhrase(profile);
  const names = [profile?.name ?? business, wanted?.phrase].filter(Boolean);
  const captionText = [episode.captions ?? []].flat().map(c => (typeof c === 'string' ? c : c?.text ?? c?.line)).filter(Boolean).join('\n');
  const out = [...cautionProblems(episode.id, episode.description), ...cautionProblems(episode.id, episode.tiktok?.caption, 'TikTok caption'),
    ...cautionProblems(episode.id, episode.title, 'title'), ...cautionProblems(episode.id, episode.firstComment, 'first comment'),
    ...cautionProblems(episode.id, captionText, 'on-screen captions')];
  if (names.length && !titleNamesApp(episode.title, names)) out.push(`${episode.id}: the title must name "${names.join('" or "')}" within its first ${TITLE_VISIBLE} characters (the player hides the rest)`);
  const phrase = (episode.searchPhrase ?? business ?? '').trim();
  if (!phrase) return [...out, `${episode.id} has no searchPhrase: add the app's verified phrase (node shorts.mjs phrase ${episode.app})`];
  if (profile?.platform !== 'web' && !business && (profile?.name || app?.name) && !/\.[a-z]{2,}$/i.test(phrase) && !phraseFromName(phrase, profile?.name, app?.name, app?.storeName)) {
    out.push(`${episode.id} ends on "${phrase}", which is not the app's name: use only words from "${profile?.name ?? app?.name}" (never the developer's name or added words)`);
  }
  if (wanted && phrase.toLowerCase() !== wanted.phrase.trim().toLowerCase()) {
    out.push(`${episode.id} ends on "${phrase}", but the profile's phrase is "${wanted.phrase}" (${wanted.rank ? `the store's search finds the app with it, rank ${wanted.rank}` : 'no phrase finds the app yet, so the end card gives this exact store name'})`);
  }
  // A walkthrough is a regular video (16:9), not a Short: its description's first line is the clickable App Store link
  // (links click in a regular video's description), and the search phrase follows within the first three lines.
  if (episode.kind === 'walkthrough') {
    const lines = (episode.description ?? '').split('\n').filter(l => l.trim());
    if (!/^https:\/\/apps\.apple\.com\//.test((lines[0] ?? '').trim()) && profile?.platform !== 'web') out.push(`${episode.id}: a walkthrough's description starts with its App Store link (shorts.mjs link ${episode.app} <campaign>)`);
    if (!lines.slice(0, 3).join(' ').toLowerCase().includes(phrase.toLowerCase())) out.push(`${episode.id}: a walkthrough gives the search phrase "${phrase}" within its description's first three lines`);
    return out;
  }
  const first = (episode.description ?? '').split('\n')[0].toLowerCase();
  if (episode.description && !first.includes(phrase.toLowerCase())) out.push(`${episode.id}: the description's first line must give the search phrase "${phrase}"`);
  // A web product (platform "web") ends on its own address and is never on the App Store.
  else if (episode.description && wanted && !wanted.rank && profile?.platform !== 'web' && !first.includes('app store')) out.push(`${episode.id}: no phrase finds the app yet, so the description's first line must say "${phrase}" is on the App Store`);
  return out;
}
export const findable = (episode, context) => findability(episode, context)[0] ?? null;

// The written rules as a checklist: each bullet, and each row of a rules table (not the "what worked" table).
export function ruleItems(text) {
  const items = [];
  let heading = '', current = null, header = false;
  for (const line of String(text).split('\n')) {
    if (/^#+\s/.test(line)) { heading = line.toLowerCase(); current = null; continue; }
    if (/^- /.test(line)) { current = line.slice(2).trim(); items.push(current); continue; }
    if (/^\d+\.\s/.test(line)) { current = line.replace(/^\d+\.\s+/, '').trim(); items.push(current); continue; }
    if (current !== null && /^\s+\S/.test(line)) { items[items.length - 1] = `${items.at(-1)} ${line.trim()}`; continue; }
    current = null;
    if (/^\|/.test(line) && !heading.includes('worked')) {
      if (/^\|[\s|:-]+\|$/.test(line.trim())) { header = false; items.pop(); continue; }
      items.push(line.trim());
    }
  }
  return [...new Set(items)];
}

// A rules checklist (a JSON file the episode names in `rulesChecklist`): every written rule, marked pass, n/a or
// fail, each with the frame or caption that shows it. A Short that fails a rule, or leaves one unmarked, is fixed
// before the taste review, and `record` and `yt-api.mjs upload` refuse it.
export function checklistTemplate(slug, episodeId, text, prior = null) {
  const marked = new Map((prior?.checks ?? []).map(c => [c.rule, c]));
  return { app: slug, episode: episodeId, how: 'Mark each rule "pass", "n/a" or "fail", and give the frame (seconds) or caption that shows it. Fix every fail before the reviewer panel.',
    checks: ruleItems(text).map(rule => marked.get(rule) ?? { rule, result: null, evidence: null }) };
}
// Points an episode at its checklist file, so a Short already made or scheduled gets one without re-running `record`
// (which also wants a music claim that older Shorts never had). Returns false when the registry has no such episode.
export function attachChecklist(registry, episodeId, file) {
  const episode = registry.episodes.find(e => e.id === episodeId);
  if (!episode) return false;
  episode.rulesChecklist = absolute(file);
  return true;
}
export function checklistProblems(episode, text, { read = p => JSON.parse(readFileSync(p, 'utf8')), exists = existsSync } = {}) {
  if (episode.legacy) return [];
  const file = episode.rulesChecklist;
  if (!file) return [`${episode.id} has no rules checklist: run "shorts.mjs rules ${episode.app} --checklist FILE --episode ${episode.id}" (it links FILE to the episode), then mark every rule`];
  if (!exists(file)) return [`${episode.id}: its rules checklist ${file} is missing`];
  const checks = new Map((read(file).checks ?? []).map(c => [c.rule, c]));
  const out = [];
  for (const rule of ruleItems(text)) {
    const c = checks.get(rule), short = rule.length > 90 ? `${rule.slice(0, 90)}…` : rule;
    if (!c) out.push(`${episode.id}: rule not on its checklist (the rules changed; top it up): ${short}`);
    else if (c.result === 'fail') out.push(`${episode.id} breaks a written rule (${c.evidence ?? 'no evidence'}): ${short}`);
    else if (!['pass', 'n/a'].includes(c.result) || !String(c.evidence ?? '').trim()) out.push(`${episode.id}: rule not marked pass or n/a with the frame or caption that shows it: ${short}`);
  }
  return out;
}

// The two review gates (references/creative.md, "The script gate" and "The reviewer panel"). Before any footage, fresh
// judges score the script's story and count its disclaimers; after the cut, a fresh designer judges the picture. James,
// 2026-12-02: "the story should be judged as excellent ... and the number of disclaimers should be basically 0", and
// "none of my shorts" may use a serif font. A Short not yet on YouTube needs both files, passing, before record or upload.
export const STORY_CRITERIA = ['hook', 'problem', 'benefit', 'desire', 'clarity', 'believability', 'ending'];
export const DESIGN_CRITERIA = ['typography', 'composition', 'colour', 'motion', 'polish', 'iphone'];
export const STORY_MIN = 8, STORY_MEAN = 9, DESIGN_MIN = 8;
// Serif and slab families on the Mac and common OFL fonts. "Sans Serif" names are sans.
export const SERIF = /\b(serif|times|georgia|garamond|baskerville|palatino|didot|bodoni|iowan|charter|cochin|hoefler|caslon|new york|merriweather|playfair|lora|cormorant|crimson|slab|rockwell|courier|typewriter|bookman|cambria|century schoolbook|constantia|minion|mrs eaves|sabon|athelas|clarendon|superclarendon|charis|literata|fraunces|spectral|domine|bitter|zilla|arvo)\b/i;
export const isSerif = font => SERIF.test(String(font ?? '').replace(/sans[- ]?serif/gi, ''));
export function reviewProblems(episode, { read = p => JSON.parse(readFileSync(p, 'utf8')), exists = existsSync } = {}) {
  if (episode.videoId) return [];
  const out = [], id = episode.id;
  const load = (field, how) => {
    const file = episode[field];
    if (!file) { out.push(`${id} has no ${field}: ${how}`); return null; }
    if (!exists(file)) { out.push(`${id}: its ${field} ${file} is missing`); return null; }
    const final = read(file)?.final;
    if (!final) out.push(`${id}: missing final verdict in ${field}`);
    return final;
  };
  const scored = (scores, names) => names.map(n => [n, Number(scores?.[n])]);
  const story = load('scriptReview', 'judge the script before any footage (references/creative.md, "The script gate") and point scriptReview at the result');
  if (story) {
    const scores = scored(story.story?.scores, STORY_CRITERIA), nums = scores.map(([, v]) => v);
    const low = scores.filter(([, v]) => !(v >= STORY_MIN)).map(([n, v]) => `${n} ${Number.isFinite(v) ? v : 'unscored'}`);
    const mean = nums.reduce((a, b) => a + b, 0) / nums.length;
    if (story.story?.verdict !== 'excellent' || low.length || !(mean >= STORY_MEAN)) out.push(`${id}: the story judge did not find the script excellent (verdict ${story.story?.verdict ?? 'none'}, mean ${Number.isFinite(mean) ? mean.toFixed(1) : 'none'} of ${STORY_MEAN} needed${low.length ? `, below ${STORY_MIN}: ${low.join(', ')}` : ''}). Rewrite it and judge again with fresh judges`);
    const found = story.disclaimers?.found ?? [];
    if (story.disclaimers?.count !== 0 || found.length) out.push(`${id}: the script carries ${story.disclaimers?.count ?? 'uncounted'} disclaimers, disclosures or caution lines (${found.join('; ') || 'not listed'}); the count must be 0`);
  }
  if (!episode.voiceReview || !episode.file || !episode.scriptReview) {
    out.push(id + ': provide voiceReview, scriptReview and the master file for the voice checks');
  } else {
    try { checkVoice(dirname(episode.voiceReview), episode.file, episode.scriptReview, episode.voiceReview); }
    catch (error) { out.push(id + ': voice review failed. ' + error.message); }
  }
  const design = load('designReview', 'have a fresh designer judge the cut (references/creative.md, "The reviewer panel") and point designReview at the result');
  if (design) {
    const low = scored(design.scores, DESIGN_CRITERIA).filter(([, v]) => !(v >= DESIGN_MIN)).map(([n, v]) => `${n} ${Number.isFinite(v) ? v : 'unscored'}`);
    if (design.verdict !== 'pass' || low.length) out.push(`${id}: the designer did not pass the cut (verdict ${design.verdict ?? 'none'}${low.length ? `, below ${DESIGN_MIN}: ${low.join(', ')}` : ''})`);
    const fonts = [design.fonts ?? []].flat();
    if (!fonts.length) out.push(`${id}: the design review lists no fonts; name every typeface in the cut and on the cover`);
    const serif = fonts.filter(isSerif);
    if (serif.length || design.serif !== false) out.push(`${id} uses a serif font (${serif.join(', ') || 'the designer saw serif type'}); every word on screen and on the cover is a simple sans-serif (James, 2026-12-02)`);
  }
  return out;
}

// The writer's notes for the next script round (references/creative.md, "The script gate" step 4): every round so far,
// tallied by score. A score that sits below the mean the gate needs, round after round, is what to fix; the last
// round's notes alone sent Data Center's writer back and forth for 39 rounds (2026-12-08 and 09).
export function scriptNotes(review) {
  const rounds = (Array.isArray(review) ? review : review?.rounds ?? []).filter(r => r?.story?.scores);
  const score = (r, n) => Number(r.story.scores[n]);
  const means = rounds.map(r => STORY_CRITERIA.reduce((a, n) => a + score(r, n), 0) / STORY_CRITERIA.length);
  const criteria = STORY_CRITERIA.map(name => {
    const short = rounds.filter(r => !(score(r, name) >= STORY_MEAN));
    const reasons = [...new Set(short.map(r => r.story.reasons?.[name]).filter(Boolean))];
    return { name, best: rounds.length ? Math.max(...rounds.map(r => score(r, name))) : null, belowMean: short.length, last: rounds.length ? score(rounds.at(-1), name) : null, reasons: reasons.slice(-5) };
  }).sort((a, b) => b.belowMean - a.belowMean || a.best - b.best);
  const mechanicBeats = rounds.flatMap(r => r.story.mechanicBeats ?? r.story.mechanic_beats ?? []);
  return {
    rounds: rounds.length,
    bestMean: means.length ? Math.round(Math.max(...means) * 100) / 100 : null,
    neverReached: criteria.filter(c => rounds.length && c.best < STORY_MEAN).map(c => c.name),
    criteria,
    mechanicBeats: { rounds: rounds.filter(r => (r.story.mechanicBeats ?? r.story.mechanic_beats ?? []).length).length, recent: mechanicBeats.slice(-6) },
    next: 'Read references/passed-scripts.md, then fix the scores in neverReached first. Answer a mechanic beat by making it the buyer\'s own choice with its payoff in the same shot, not by cutting to a result.',
  };
}

// Music beds are claimed when the episode is started, so Shorts made in parallel never share one. A bed is taken
// while a Short using it went public, or was claimed, within this many days.
export const MUSIC_DAYS = 14;
const GONE = ['pulled', 'superseded'];
export function claimMusic(registry, { id, app, music, now = new Date() }) {
  if (!id || !app) throw new Error('A claim needs an episode id and --app');
  const loops = [music ?? ''].flat().join('|').split('|').map(l => l.trim()).filter(Boolean);
  if (!loops.length) throw new Error('Name the music beds: --music "loop|loop"');
  const at = new Date(now);
  const taken = [];
  for (const e of registry.episodes) {
    if (e.id === id || GONE.includes(e.status) || !e.music) continue;
    const when = postedAt(e) ?? e.musicClaimedAt;
    if (!when || Math.abs(new Date(when) - at) > MUSIC_DAYS * DAY) continue;
    for (const loop of loops) if (e.music.toLowerCase().includes(loop.toLowerCase())) taken.push(`"${loop}" (${e.id}, ${e.status}, ${when})`);
  }
  if (taken.length) throw new Error(`Music already used by a Short public or claimed within ${MUSIC_DAYS} days: ${taken.join('; ')}. Pick other beds`);
  const index = registry.episodes.findIndex(e => e.id === id);
  const claim = { music: loops.join(', '), musicClaimedAt: new Date(now).toISOString() };
  if (index < 0) registry.episodes.push({ id, app, status: 'idea', metrics: [], ...claim });
  else registry.episodes[index] = { ...registry.episodes[index], ...claim };
  return { episode: id, claimed: loops };
}

// Adds or merges an episode. Warnings flag what makes a channel look mass-produced: the same music bed or the
// same hook as one of the channel's last few Shorts.
// `checkRules` (the CLI passes one) returns what a rendered or scheduled episode's rules checklist lacks.
export function record(registry, episode, { recent = 6, profile = null, checkRules = null } = {}) {
  if (!episode.id || !episode.app) throw new Error('An episode needs an id and an app');
  if (episode.status && !STATUSES.includes(episode.status)) throw new Error(`Unknown status "${episode.status}"`);
  const index = registry.episodes.findIndex(e => e.id === episode.id);
  const merged = index < 0 ? { status: 'idea', metrics: [], ...episode } : { ...registry.episodes[index], ...episode };
  const refused = findable(merged, { profile, app: registry.apps[merged.app] ?? null });
  if (refused) throw new Error(refused);
  if ((!merged.legacy || !merged.videoId) && ['rendered', 'scheduled'].includes(merged.status)) {
    if (merged.music && !merged.musicClaimedAt) throw new Error(`${merged.id}: claim its music first (node shorts.mjs claim ${merged.id} --app ${merged.app} --music "loop|loop")`);
    const missing = checkRules?.(merged) ?? [];
    if (missing.length) throw new Error(missing.join('\n'));
  }
  if (index < 0) registry.episodes.push(merged);
  else registry.episodes[index] = merged;
  const saved = merged;
  const others = registry.episodes.filter(e => e.id !== saved.id && postedAt(e)).sort((a, b) => postedAt(b).localeCompare(postedAt(a))).slice(0, recent);
  const warnings = [];
  for (const [field, label] of [['music', 'music bed'], ['hook', 'hook']]) {
    const same = saved[field] && others.find(e => e[field] && e[field].toLowerCase() === saved[field].toLowerCase());
    if (same) warnings.push(`Same ${label} as ${same.id} ("${saved[field]}"): vary it`);
  }
  return { episode: saved, warnings };
}

// What a run should do now: scheduled Shorts whose time has passed (mark live) and live Shorts that have reached a
// read age (3, 7, 28 days) without a snapshot taken at or after it. A scheduled Short for an app not on sale is
// listed to hold instead (`yt-api.mjs unschedule --hold`), and a held one whose app is now on sale to re-check
// against the current rules before it is given a publish time.
export function due(registry, { now = new Date(), profiles = [] } = {}) {
  const live = [], reads = [], hold = [], recheck = [], followUp = [];
  const selling = slug => onSale(registry.apps[slug], profileFor(profiles, slug));
  for (const e of registry.episodes) {
    if (e.status === 'held' && selling(e.app)) recheck.push({ episode: e.id, app: e.app, videoId: e.videoId ?? null });
    if (PUBLIC.includes(e.status) && e.videoId && selling(e.app)) {
      const missing = followUpMissing(e, now, registry.episodes);
      if (missing.length) followUp.push({ episode: e.id, app: e.app, videoId: e.videoId, missing });
    }
    if (e.status === 'scheduled' && !e.legacy && !selling(e.app)) { hold.push({ episode: e.id, app: e.app, videoId: e.videoId ?? null, publishAt: e.publishAt ?? null }); continue; }
    const at = postedAt(e);
    if (!at) continue;
    const age = (now - new Date(at)) / DAY;
    if (e.status === 'scheduled' && age >= 0) live.push({ episode: e.id, app: e.app, videoId: e.videoId ?? null, since: at });
    if (!['scheduled', 'live'].includes(e.status) || age < 0) continue;
    for (const read of READS) {
      if (age < read) continue;
      const done = (e.metrics ?? []).some(m => (new Date(m.at) - new Date(at)) / DAY >= read);
      if (!done) { reads.push({ episode: e.id, app: e.app, videoId: e.videoId ?? null, read: `${read}d`, age: Math.floor(age) }); break; }
    }
  }
  return { live, reads, hold, recheck, followUp };
}

// What a public Short still lacks from "After it is public" in references/guidelines.md: the channel's first comment,
// pinned, and a Related video (the one link on a Short that clicks). `yt-api.mjs comment` records the comment;
// `mark` records the pin and the Related video set in Studio.
// A Related video that was pulled after it was set shows viewers nothing, so it counts as missing.
export function followUpMissing(e, now = new Date(), episodes = []) {
  if (e.kind === 'walkthrough') return [];
  // An experiment's control arm (E2 arm B) holds the comment and Related video until `followUpAfter`; TikTok still goes.
  if (e.followUpAfter && new Date(now) < new Date(e.followUpAfter)) return [!e.tiktok?.url && !e.tiktok?.skip && 'tiktok'].filter(Boolean);
  const target = e.relatedVideo?.videoId && episodes.find(x => x.videoId === e.relatedVideo.videoId);
  const relatedGone = !e.relatedVideo?.videoId || Boolean(target && !PUBLIC.includes(target.status));
  return [!e.comment?.id && 'comment', !e.comment?.pinnedAt && 'pin', relatedGone && 'related video',
    // tiktok.skip names why a Short stays off TikTok (a duplicate upload, a stale launch date): `mark --tiktok-skip WHY`.
    !e.tiktok?.url && !e.tiktok?.skip && 'tiktok'].filter(Boolean);
}

// Records what was done by hand in Studio or on the Short's page: the comment pinned, the Related video set.
export function mark(registry, id, { pinned = null, related = null, tiktok = null, tiktokSkip = null, now = new Date() } = {}) {
  const e = registry.episodes.find(x => x.id === id);
  if (!e) throw new Error(`No episode "${id}" in the registry`);
  if (!pinned && !related && !tiktok && !tiktokSkip) throw new Error('Nothing to mark: pass --pinned COMMENT_ID, --related VIDEO_ID, --tiktok URL or --tiktok-skip WHY');
  if (tiktokSkip) e.tiktok = { skip: String(tiktokSkip), at: new Date(now).toISOString() };
  if (tiktok && !/^https:\/\/www\.tiktok\.com\/@[\w.]+\/video\/\d+/.test(tiktok)) throw new Error(`--tiktok takes the post's URL (https://www.tiktok.com/@account/video/ID), not "${tiktok}"`);
  const at = new Date(now).toISOString();
  if (pinned) {
    if (e.comment?.id && e.comment.id !== pinned) throw new Error(`${id}'s recorded comment is ${e.comment.id}, not ${pinned}`);
    e.comment = { ...(e.comment ?? {}), id: pinned, pinnedAt: at };
  }
  if (related) {
    if (related === e.videoId) throw new Error(`${id} cannot be its own Related video`);
    e.relatedVideo = { videoId: related, at, ...(e.relatedVideo?.videoId && e.relatedVideo.videoId !== related ? { was: e.relatedVideo.videoId } : {}) };
  }
  if (tiktok) e.tiktok = { url: tiktok, id: tiktok.match(/video\/(\d+)/)[1], postedAt: e.tiktok?.url === tiktok ? e.tiktok.postedAt : at };
  return { episode: id, comment: e.comment ?? null, relatedVideo: e.relatedVideo ?? null, tiktok: e.tiktok ?? null };
}

// An App Store link that App Store Connect can attribute: pt is the team's provider token, ct the campaign (both
// shown in App Store Connect → Analytics → Campaigns). Without a provider token the link still works, unattributed.
export function link(registry, slug, campaign) {
  const app = registry.apps[slug];
  if (!app) throw new Error(`No app "${slug}" in the registry`);
  if (!app.ascAppId) throw new Error(`"${slug}" has no App Store ID`);
  const url = new URL(`https://apps.apple.com/app/id${app.ascAppId}`);
  const pt = registry.teams?.[app.team]?.providerToken;
  if (pt) url.searchParams.set('pt', pt);
  url.searchParams.set('ct', campaign.slice(0, 40));
  url.searchParams.set('mt', '8');
  return { url: url.toString(), attributed: Boolean(pt) };
}

export function status(registry, { now = new Date(), profiles = [] } = {}) {
  return Object.entries(registry.apps).map(([slug, a]) => {
    const selling = onSale(a, profileFor(profiles, slug));
    const mine = registry.episodes.filter(e => e.app === slug);
    const counts = Object.fromEntries(STATUSES.map(s => [s, mine.filter(e => e.status === s).length]).filter(([, n]) => n));
    const posted = mine.filter(onChannel).map(postedAt).filter(Boolean).sort().pop() ?? null;
    const next = posted ? new Date(new Date(posted).getTime() + (a.cadenceDays ?? 7) * DAY).toISOString().slice(0, 10) : 'now';
    // No app is ever retired from Shorts: each keeps getting new ideas while it is on sale (James, 2026-12-03).
    return { app: slug, active: a.active !== false, onSale: selling, formats: a.formats?.length ?? 0, ...counts, liveOrScheduled: mine.some(onChannel),
      lastPost: posted, nextDue: a.active === false || !selling ? null : next < now.toISOString().slice(0, 10) ? 'now' : next };
  });
}

// What app-marketing reads per app: views summed over public Shorts only (a pulled or superseded Short never
// counts, whatever views it had), and whether the app has a live or scheduled Short right now. `marketingId` is the
// app's id in app-sites (`marketing/apps/<id>.json`, matched on its `shortsSlug`).
export function views(registry, { profiles = [] } = {}) {
  return Object.keys(registry.apps).map(slug => {
    const mine = registry.episodes.filter(e => e.app === slug);
    const pub = mine.filter(e => PUBLIC.includes(e.status) && e.kind !== 'walkthrough');
    const latestViews = e => (e.metrics ?? []).filter(m => Number.isFinite(m.views)).sort((a, b) => a.at.localeCompare(b.at)).at(-1)?.views ?? 0;
    const scheduled = mine.filter(e => e.status === 'scheduled').map(e => e.publishAt).filter(Boolean).sort();
    return { app: slug, marketingId: profiles.find(p => (p.shortsSlug ?? p.id) === slug)?.id ?? null,
      shortsViews: pub.reduce((sum, e) => sum + latestViews(e), 0), publicShorts: pub.length, scheduledShorts: scheduled.length,
      liveOrScheduled: pub.length + scheduled.length > 0, nextPublic: scheduled[0] ?? null,
      held: mine.filter(e => e.status === 'held').length, excluded: mine.filter(e => ['pulled', 'superseded'].includes(e.status)).length };
  });
}

// The marketing profiles in app-sites, for the search phrase, the stage and the app's own rules.
export function loadProfiles(dir = PROFILES) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter(f => f.endsWith('.json')).sort().map(f => { try { return JSON.parse(readFileSync(join(dir, f), 'utf8')); } catch { return null; } }).filter(Boolean);
}
export const profileFor = (profiles, slug) => profiles.find(p => (p.shortsSlug ?? p.id) === slug) ?? null;

// The App Store's own search page lists results in rank order; an app's rank is where its id first appears.
export function searchRank(html, appId) {
  const ids = [...new Set([...String(html).matchAll(/\/id(\d{6,})/g)].map(m => m[1]))];
  const at = ids.indexOf(String(appId));
  return at < 0 ? null : at + 1;
}

// Apple's public search API ranks results as the store's search does. The store's search page no longer lists results
// in its HTML (2026-12-02: every query came back empty, so no phrase ever ranked and makers improvised "Pipsqueak
// Ouro"), so the page is only the fallback when the API refuses. Both rate-limit (429): wait and try again.
export async function checkPhrase(phrase, appId, { fetcher = fetch, waits = [10000, 30000], sleep = ms => new Promise(r => setTimeout(r, ms)) } = {}) {
  for (let attempt = 0; ; attempt += 1) {
    const res = await fetcher(`https://itunes.apple.com/search?term=${encodeURIComponent(phrase)}&country=us&entity=software&limit=50`);
    if (res.ok && typeof res.json === 'function') {
      const ids = ((await res.json()).results ?? []).map(r => String(r.trackId));
      const at = ids.indexOf(String(appId));
      return at < 0 ? null : at + 1;
    }
    if (res.ok || ![429, 503].includes(res.status) || attempt >= waits.length) break;
    await sleep(waits[attempt]);
  }
  for (let attempt = 0; ; attempt += 1) {
    const res = await fetcher(`https://apps.apple.com/us/iphone/search?term=${encodeURIComponent(phrase)}`, { headers: { 'User-Agent': 'Mozilla/5.0' } });
    if (res.ok) return searchRank(await res.text(), appId);
    if (![429, 503].includes(res.status) || attempt >= waits.length) throw new Error(`App Store search answered ${res.status}`);
    await sleep(waits[attempt]);
  }
}

// The app's name on the App Store (Apple's public lookup), or null.
export async function storeName(appId, { fetcher = fetch } = {}) {
  if (!appId) return null;
  const res = await fetcher(`https://itunes.apple.com/lookup?id=${encodeURIComponent(appId)}&country=us`);
  if (!res.ok) return null;
  return (await res.json()).results?.[0]?.trackName ?? null;
}

// How a Short ends (app-shorts, Rules, "Every Short says how to find the app"): a phrase the store's search finds
// the app with, or, when none does yet, the exact store name and that it is on the App Store.
export const endCard = (text, rank) => (rank ? `Search '${text}' on the App Store.` : `${text}, on the App Store.`);
// A web product (profile `platform: "web"`) is never on the App Store and no search phrase is verified for it, so its
// Short ends on its own address, the host of its `webUrl` (the first LOB Short ended on a phrase web search answers
// with other games, 2026-11-13).
export const webAddress = profile => (profile?.platform === 'web' && profile.webUrl ? new URL(profile.webUrl).host : null);
export const webEndCard = host => `Open ${host} in your browser.`;

// The phrase a Short gives: the profile's searchPhrase when app-marketing has set one (it checks it daily), else the
// first candidate the store ranks first, else the store name. Candidates, shortest first: the store name's part
// before a colon, the profile's phrase, --try, the store name, the registry and profile names. Only words from the
// app's own name count (phraseFromName): never the developer or added words, whatever they rank.
export async function phrase(registry, slug, { profiles = [], tries = [], fetcher = fetch, waits, sleep } = {}) {
  const profile = profileFor(profiles, slug);
  const app = registry.apps[slug] ?? (profile?.platform === 'web' && profile.webUrl ? profile : null);
  if (!app) throw new Error(`No app "${slug}" in the registry`);
  const fromProfile = typeof profile?.searchPhrase === 'string' ? profile.searchPhrase : profile?.searchPhrase?.phrase;
  const name = (profile?.name ?? app.name ?? '').trim();
  if (profile && !onSale(app, profile)) return { app: slug, phrase: null, rank: null, source: 'not on sale: no Short until it is', checked: [] };
  // A business with no App Store record (Vegas Microworks) ends on its site, from the registry's `site`.
  const host = webAddress(profile) ?? (!app.ascAppId && !app.team && app.site ? app.site : null);
  if (host) return { app: slug, phrase: host, rank: null, ending: 'address', endCard: webEndCard(host), source: 'web product: its address', checked: [] };
  const store = await storeName(app.ascAppId, { fetcher }) ?? name;
  const plain = n => n.replace(/[:|–—-]/g, ' ').replace(/\s+/g, ' ');
  const candidates = [...new Set([store.split(':')[0], fromProfile, ...tries, store, plain(store), name, app.name].map(c => c?.trim()).filter(Boolean))]
    .filter(c => phraseFromName(c, store, name, app.name));
  const checked = [];
  for (const candidate of candidates) {
    // One refused query (rate limit, outage) is recorded and the next candidate is tried; it never ends the check.
    let rank = null, error;
    try { rank = app.ascAppId ? await checkPhrase(candidate, app.ascAppId, { fetcher, waits, sleep }) : null; } catch (e) { error = e.message; }
    checked.push({ phrase: candidate, rank, ...(error ? { error } : {}) });
    if (rank === 1) return { app: slug, phrase: candidate, rank, ending: 'search', endCard: endCard(candidate, rank), source: candidate === fromProfile ? 'profile' : 'checked', checked };
  }
  // No name ranks first: end on the full store name, which a viewer can type and recognise in the results.
  return { app: slug, phrase: store, rank: null, ending: 'name', endCard: endCard(store, null), source: 'store name: no phrase finds the app today', checked };
}

// The pre-publish check of every scheduled Short in the registry, whether or not it has a marketing profile: on
// sale, title, phrase, a passing rules checklist against today's rules, and the business's banned words in its
// title, description, tags and captions. Shorts are never scheduled (James, 2026-11-12: "if you wanted to test a
// short you should have released it right away"), so one left scheduled more than an hour ahead is a defect.
export const SCHEDULED_GRACE_MS = 3600000;
export function check(registry, { profiles = [], sources = null, rulesFor = slug => rules(slug, { profiles, sources }), checklist = checklistProblems, now = new Date() } = {}) {
  const config = sources ?? JSON.parse(readFileSync(join(SKILL, 'assets', 'rule-sources.json'), 'utf8'));
  return registry.episodes.filter(e => e.status === 'scheduled').sort((a, b) => String(a.publishAt).localeCompare(String(b.publishAt))).map(e => {
    const profile = profileFor(profiles, e.app), pack = rulesFor(e.app);
    const words = config.banned?.[e.app] ?? [];
    const text = [e.title, e.description, ...(e.tags ?? []), ...[e.captions ?? []].flat().map(c => (typeof c === 'string' ? c : c?.text))].filter(Boolean).join('\n');
    const hits = words.filter(w => new RegExp(`\\b${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'i').test(text));
    const problems = [...findability({ ...e, legacy: false }, { profile, app: registry.apps[e.app] ?? null }),
      ...pack.missing.map(m => `${e.id}: missing rule source: ${m}`), ...checklist({ ...e, legacy: false }, pack.text),
      ...(hits.length ? [`${e.id} uses words its business's rules forbid: ${hits.join(', ')}`] : []),
      ...(e.publishAt && Date.parse(e.publishAt) - now.getTime() > SCHEDULED_GRACE_MS ? [`${e.id} is scheduled for ${e.publishAt}, more than an hour ahead: a defect. Make it public now (yt-api.mjs publish --episode ${e.id} --confirm) if everything else passes, or hold it`] : [])];
    return { episode: e.id, app: e.app, publishAt: e.publishAt ?? null, profile: profile ? profile.id : 'none: checked against its business rules', ok: !problems.length, problems };
  });
}

// A section of a Markdown file: from its "## <name>" heading to the next "## " heading, without a skill's copied
// run rules block (those are run rules, not content rules).
export function section(text, name) {
  const lines = String(text).split('\n');
  const start = lines.findIndex(l => l.replace(/^#+\s*/, '').trim().toLowerCase() === name.toLowerCase() && /^##\s/.test(l));
  if (start < 0) return null;
  const out = [];
  for (const line of lines.slice(start + 1)) {
    if (/^##\s/.test(line) || /^\*\*Run rules/.test(line) || /^When a scheduled pass runs this skill/.test(line)) break;
    out.push(line);
  }
  return out.join('\n').trim();
}

// The rules every reviewer must check a Short against: this skill's own rules, the app's or business's written
// rules (its marketing profile's `rules`, and the sources in assets/rule-sources.json), and the owner's recorded
// verdicts. A Short that breaks one fails review as a rule breach.
// A rule source with `repo` and `ref` is read from that git ref (git show), so a checkout left on another branch
// still gives the rules on main (the Pipsqueak checkout sat on a feature branch without its rule, 2026-12-02).
const gitShow = (repo, ref, file) => { try { return execFileSync('git', ['-C', repo, 'show', `${ref}:${file}`], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }); } catch { return null; } };
export function rules(slug, { profiles = [], sources = null, read = p => readFileSync(p, 'utf8'), exists = existsSync, show = gitShow } = {}) {
  const config = sources ?? JSON.parse(readFileSync(join(SKILL, 'assets', 'rule-sources.json'), 'utf8'));
  const resolve = p => (isAbsolute(p) ? p : join(SKILL, p));
  const parts = [], missing = [];
  const add = ({ file, section: name, title, repo, ref }) => {
    const path = repo ? `${repo} ${ref}:${file}` : resolve(file);
    const text = repo ? show(repo, ref, file) : exists(path) ? read(path) : null;
    if (text == null) { missing.push(path); return; }
    const body = name ? section(text, name) : text.trim();
    if (!body) { missing.push(`${path} (section "${name}")`); return; }
    parts.push(`## ${title ?? `${file}${name ? `, "${name}"` : ''}`}\n\n${body}`);
  };
  for (const s of config.always ?? []) add(s);
  const profile = profileFor(profiles, slug);
  if (profile?.rules?.length) parts.push(`## ${profile.name ?? slug}: rules from its marketing profile (app-sites marketing/apps/${profile.id}.json)\n\n${profile.rules.map(r => `- ${r}`).join('\n')}`);
  for (const s of config.apps?.[slug] ?? []) add(s);
  if (!profile?.rules?.length && !(config.apps?.[slug] ?? []).length) missing.push(`no written rules for "${slug}": add a marketing profile or an entry in assets/rule-sources.json`);
  for (const s of config.verdicts ?? []) add(s);
  return { app: slug, text: `# Rules for ${slug}\n\nA Short that breaks any line below fails review as a rule breach, not a taste note.\n\n${parts.join('\n\n')}\n`, missing };
}

function load(path) {
  return existsSync(path) ? JSON.parse(readFileSync(path, 'utf8')) : emptyRegistry();
}

// One writer at a time: makers run in parallel, so a write command holds this lock from read to write.
function lock(path, { waitMs = 60000 } = {}) {
  const file = `${path}.lock`, until = Date.now() + waitMs;
  mkdirSync(dirname(path), { recursive: true });
  for (;;) {
    try { closeSync(openSync(file, 'wx')); return () => { try { unlinkSync(file); } catch {} }; } catch (e) { if (e.code !== 'EEXIST') throw e; }
    try { if (Date.now() - statSync(file).mtimeMs > 120000) { unlinkSync(file); continue; } } catch {}
    if (Date.now() > until) throw new Error(`The registry is locked (${file}); another maker is writing`);
    Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 200);
  }
}

function save(path, registry) {
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path + '.tmp', JSON.stringify(registry, null, 2) + '\n');
  renameSync(path + '.tmp', path);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const args = process.argv.slice(2);
  const option = (name, fallback) => { const i = args.indexOf(name); return i >= 0 ? args.splice(i, 2)[1] : fallback; };
  const path = option('--registry', '/Volumes/ssd/projects/app-shorts/registry.json');
  const now = new Date(option('--now', new Date().toISOString()));
  const code = option('--code', '/Volumes/ssd/code');
  const profiles = loadProfiles(option('--profiles', PROFILES));
  const tries = (option('--try', '') ?? '').split('|').filter(Boolean);
  const checklistFile = option('--checklist', null), episodeId = option('--episode', null);
  const claimApp = option('--app', null), music = option('--music', null);
  const pinned = option('--pinned', null), related = option('--related', null), tiktok = option('--tiktok', null), tiktokSkip = option('--tiktok-skip', null);
  if (args.includes('--publish-at')) { console.error('Shorts are never scheduled: a finished Short that passes check goes public now'); process.exit(2); }
  const [command, ...rest] = args;
  const writes = ['sync', 'record', 'claim', 'mark'].includes(command) || (command === 'rules' && checklistFile && episodeId);
  const unlock = writes ? lock(path) : () => {};
  const registry = load(path);
  const print = value => console.log(JSON.stringify(value, null, 2));
  const checkRules = episode => [...checklistProblems(episode, rules(episode.app, { profiles }).text), ...reviewProblems(episode)];
  try {
  switch (command) {
    case 'roster': print(roster(code)); break;
    case 'sync': { const added = sync(registry, roster(code)); save(path, registry); print({ added, apps: Object.keys(registry.apps).length }); break; }
    case 'record': {
      const episode = JSON.parse(readFileSync(rest[0], 'utf8'));
      const app = episode.app ?? registry.episodes.find(e => e.id === episode.id)?.app;
      const result = record(registry, episode, { profile: profileFor(profiles, app), checkRules }); save(path, registry); print(result); break;
    }
    case 'mark': { const result = mark(registry, rest[0], { pinned, related, tiktok, tiktokSkip, now }); save(path, registry); print(result); break; }
    case 'claim': { const result = claimMusic(registry, { id: rest[0], app: claimApp, music, now }); save(path, registry); print(result); break; }
    case 'check': {
      const results = check(registry, { profiles, now });
      print(results);
      const bad = results.filter(r => !r.ok);
      console.error(`${results.length} scheduled Shorts checked: ${results.length - bad.length} pass, ${bad.length} fail${bad.length ? ` (${bad.map(r => r.episode).join(', ')})` : ''}`);
      if (bad.length) process.exitCode = 1;
      break;
    }
    case 'phrase': print(await phrase(registry, rest[0], { profiles, tries })); break;
    case 'notes': print(scriptNotes(JSON.parse(readFileSync(rest[0], 'utf8')))); break;
    case 'views': print(views(registry, { profiles })); break;
    case 'rules': {
      const r = rules(rest[0], { profiles });
      if (checklistFile) {
        const prior = existsSync(checklistFile) ? JSON.parse(readFileSync(checklistFile, 'utf8')) : null;
        const list = checklistTemplate(rest[0], episodeId ?? prior?.episode ?? null, r.text, prior);
        writeFileSync(checklistFile, JSON.stringify(list, null, 2) + '\n');
        const linked = episodeId && attachChecklist(registry, episodeId, checklistFile);
        if (linked) save(path, registry);
        console.log(`wrote ${list.checks.length} rules to ${checklistFile} (${list.checks.filter(c => !c.result).length} unmarked)${linked ? `; ${episodeId}'s rulesChecklist points to it` : episodeId ? `; no episode "${episodeId}" in the registry to link it to` : ''}`);
      } else console.log(r.text);
      if (r.missing.length) { console.error(`Missing rule sources: ${r.missing.join('; ')}`); process.exitCode = 1; }
      break;
    }
    case 'plan': console.error('plan is gone: Shorts are never scheduled into slots. A finished Short goes public at once; youtube-growth evaluate.mjs lists the apps to produce'); process.exitCode = 2; break;
    case 'due': print(due(registry, { now, profiles })); break;
    case 'link': print(link(registry, rest[0], rest[1] ?? 'youtube-shorts')); break;
    case 'status': print(status(registry, { now, profiles })); break;
    default:
      console.error('usage: node shorts.mjs roster|sync|record <episode.json>|phrase <app> [--try "a|b"]|claim <episode> --app A --music "a|b"|check|views|notes <script-review.json>|rules <app> [--checklist FILE --episode ID]|due|mark <episode> [--pinned ID] [--related VIDEO] [--tiktok URL]|link <app> <campaign>|status [--registry PATH] [--profiles DIR] [--now ISO]');
      process.exitCode = 2;
  }
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  } finally {
    unlock();
  }
}
