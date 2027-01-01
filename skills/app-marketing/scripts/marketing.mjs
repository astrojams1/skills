#!/usr/bin/env node
// marketing.mjs
// The state of the app-marketing loop. Strategy lives in one profile per app (marketing/apps/<id>.json in the
// app-sites repository); everything that happens is an append-only line in marketing/ledger.jsonl; numbers are
// append-only lines in marketing/metrics.jsonl. A backlog item's state is never stored: it is derived from the newest
// ledger event naming it, so two runs cannot disagree and history cannot be edited away. Node 22, no dependencies.
//
//   node marketing.mjs check                        validate profiles, ledger and metrics; exit 1 on any problem
//   node marketing.mjs status                       per app: stage, numbers, what shipped, what is open
//   node marketing.mjs next [--runner cloud|mac] [--pass full|midday|reply] [--limit N] [--json]   every open item
//                                                   worth doing now, best first; includes <app>/invent weekly (daily
//                                                   while no experiment is in flight) and <app>/judge-<id> once an
//                                                   experiment's judge date has come. For the cloud runner the pass
//                                                   comes from the Pacific hour when --pass is not given: a midday or
//                                                   reply pass lists only today's deferred or failed items and the
//                                                   pass's own work (all/pitch-replies, and midday all/pitch-top-up)
//   node marketing.mjs log [FILE]                   append one event (JSON from FILE or stdin), adding v, ts, skill
//   node marketing.mjs public [--write]             App Store ratings, version, price and stage for every app (no keys)
//   node marketing.mjs lifetime [--write]           Mac only: first-time downloads since launch per live app and in all, from
//                                                   Apple's one-time historical snapshot plus the daily pulls (the goal's count)
//   node marketing.mjs history [--app ID] [--write] Mac only: each live app's whole history by month, source type and
//                                                   territory, with store-page impressions and page views (read-only;
//                                                   --write appends one `asc-history` line per app)
//   node marketing.mjs pull [--write] [--recount]   Mac only: Apple's daily reports: first-time downloads by source and
//                                                   referrer, impressions and product page views; --recount re-reads every
//                                                   instance Apple still holds and appends corrected totals
//   node marketing.mjs learn [--app ID] [--json] [--write]   each channel's results judged on downloads, and the kill
//                                                   verdicts; also pitch approaches (--write retires a dead one), and
//                                                   every experiment's state (DUE, in flight or its verdict) with the
//                                                   owner's options (ideas that need a person or money)
//   node marketing.mjs pitches [--write] [--replies] [--json]   pitch emails: each pitch's state from /api/pitches.
//                                                   Only reads (?dry=1): the app-sites Pitches workflow and the cron
//                                                   send. Proves it can read app-sites with the deployed queue's digest
//                                                   from this clone (no token needed, so it works in the cloud), else a
//                                                   GitHub token (GH_TOKEN or `gh auth token`); --replies prints
//                                                   replies' text to answer, --write appends a snapshot (no text, no
//                                                   addresses) to metrics.jsonl
//   node marketing.mjs promo --app ID --text TEXT [--locale th] [--confirm]   Mac only: promotional text on the live version
//   node marketing.mjs hn --app ID [--json]          Show HN check: eligible, earlier submissions, the pre-filled submit link
//   node marketing.mjs visits [--write] [--json]     page views on both apps sites and every web product (app-sites
//                                                   /api/visit), per app: visits (arrivals) and page views for 7 and 28
//                                                   days, by surface and by channel tag (cross-promo xp-…, pitch,
//                                                   utm, search, referral, direct); --write appends one `visits` line
//                                                   per app to metrics.jsonl. Same proof as `pitches`.
//   node marketing.mjs launches [--days N] [--write] [--json]   first opens per app per day (app-sites /api/launch,
//                                                   the first-launch app standard) beside Apple's first-time downloads
//                                                   for the same day; store installs only (TestFlight and debug apart);
//                                                   --write appends one `launches` line per app to metrics.jsonl. Same
//                                                   proof as `pitches`
//   node marketing.mjs youtube [--write]            one `youtube` snapshot per app from `shorts.mjs views` (public Shorts
//                                                   only): shortsViews, publicShorts, scheduledShorts
//   node marketing.mjs site-visits --sql | --rows FILE [--app ID] [--out PATH] [--write]   a business site's visits
//                                                   and form leads per day (rows from the Neon connector's run_sql of
//                                                   --sql) as one `site-visits` row in app-shorts' site-metrics.jsonl
//   node marketing.mjs recurring [--family F] [--lines] [--unmapped] [--json]   every problem family: days seen, first
//                                                   and last date, status (FIXED, PENDING, REOPENED, STANDING,
//                                                   RECURRING, seen); --unmapped lists problem lines in no family
//   node marketing.mjs board                        regenerate marketing/LEDGER.md and marketing/show-hn.txt
//   node marketing.mjs mirror                       Mac only: copy new events into the shared activity ledger
//
// --root PATH names the app-sites checkout (default: the git top level of the working directory).
// --registry PATH names the app-shorts registry (default /Volumes/ssd/projects/app-shorts/registry.json; absent in the
// cloud, where Shorts items are the Mac's anyway).

import { appendFileSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { createHash, createPrivateKey, sign } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { gunzipSync } from 'node:zlib';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { retiredAttempts } from './submission-evidence.mjs';
import { browserEnd } from './browser.mjs';
import { ON_CHANNEL, views } from '../../app-shorts/scripts/shorts.mjs';
import { SKILLS_GIT_ROOT, familyProblems, gitLandings, loadFamilies, logProblems, printRecurring, recurring, unmapped } from './problems.mjs';

export const EVENTS = ['start', 'action', 'finding', 'verify', 'end'];
export const STATUSES = ['running', 'ok', 'failed', 'skipped', 'deferred', 'partial'];
// Only `live` gets work. `prelaunch`: not on sale yet. `hold`: not to be worked until a named check passes (its decision
// line says which). `unfinished` and `not-marketed`: the owner took it out of marketing (World Sim, 2026-11-13: "We
// should not be marketing World Sim. That was not a completed project."). The pitch sender (astrojams1/app-sites
// packages/pitches/profiles.mjs) reads the same stage: hold sends no first email, the out stages send nothing at all.
export const STAGES = ['prelaunch', 'live', 'hold', 'unfinished', 'not-marketed'];
export const PLATFORMS = ['ios', 'web']; // absent means an App Store app
export const RUNNERS = ['cloud', 'mac'];
// Three cloud runs a day (James, 2026-11-13, "Yes, add them"; SKILL.md "Three cloud runs a day"): the Pacific start
// hour sets the kind. Before 10 the full run; 10 to 14 the midday pass; 15 or later the reply pass. The Mac pass is
// always a full run.
export const PASSES = ['full', 'midday', 'reply'];
export const pacificHour = (ms = Date.now()) => Number(new Intl.DateTimeFormat('en-US', { timeZone: 'America/Los_Angeles', hour: 'numeric', hourCycle: 'h23' }).format(new Date(ms))) % 24;
export const pacificDate = ms => new Date(ms).toLocaleDateString('en-CA', { timeZone: 'America/Los_Angeles' });
export const passForHour = hour => (hour < 10 ? 'full' : hour < 15 ? 'midday' : 'reply');
export const cloudPass = (now = Date.now()) => passForHour(pacificHour(now));
// passOf reads a run's kind from its id: mkt-cloud-midday-... and mkt-cloud-reply-... are passes, anything else full.
export const passOf = event => event.pass || /^mkt-cloud-(midday|reply)-/.exec(event.run_id || '')?.[1] || 'full';
// The work a pass does on top of today's deferred items. Logged with app "all", one action each per pass.
export const PASS_ITEMS = {
  midday: [
    { id: 'pitch-replies', title: 'Answer every unanswered pitch reply (pitches --replies --write; references/pitches.md, steps 1 and 2)', channel: 'pitches', runner: 'cloud', impact: 5, effort: 1 },
    { id: 'pitch-top-up', title: 'Top up the pitch queue if it runs dry before the sending window closes (04:59 UTC) and the day has room', channel: 'pitches', runner: 'cloud', impact: 4, effort: 2 }
  ],
  reply: [
    { id: 'pitch-replies', title: 'Answer every unanswered pitch reply (pitches --replies --write; references/pitches.md, steps 1 and 2)', channel: 'pitches', runner: 'cloud', impact: 5, effort: 1 }
  ]
};
// deferredToday: the item's newest action was deferred or failed on today's Pacific date, and its retry_after (if it
// set one) has come. Without a retry_after the next run of the day tries it again.
const deferredToday = (state, now) => {
  const last = state.last;
  if (!last || !['deferred', 'failed'].includes(last.status) || pacificDate(Date.parse(last.ts)) !== pacificDate(now)) return false;
  return !last.retry_after || now >= Date.parse(last.retry_after);
};
const REQUIRED = ['v', 'ts', 'run_id', 'skill', 'agent', 'event', 'status'];
// The only reasons a run may leave something open (James, 2026-11-10: a run fixes every issue it finds). `owner` is a
// step only the owner can take (a payment, a sign-in, an approval); `store-gate` is a store submission or review;
// `pacing` is an outside rule that forbids the act itself today (Hacker News's limits); `outside` is a service that is
// down or data that does not exist yet, after another way was tried. A Short's slot is never one: it sets publishAt.
export const BLOCKERS = ['owner', 'store-gate', 'pacing', 'outside'];
// Events from this time on must say what blocks anything they leave open; older lines are history.
const FIX_RULE_FROM = Date.parse('2026-11-11T00:00:00Z');
// From here on nothing waits on the owner (James, 2026-11-12: "every marketing skill needs to be able to run
// autonomously ... without me giving go-aheads or signing in to things"). Owner-only work is dropped and routed
// around, so `owner` no longer keeps anything open.
const AUTONOMY_FROM = Date.parse('2026-11-12T18:00:00Z');
// An end event that says work was left undone without a blocker, in the words runs have used.
const UNDONE = /\bnot (?:yet )?(?:reached|done|attempted|blocked)\b|\bthe next run (?:makes|does|will)\b|\bran out of time\b/i;
// From 2026-11-13T20:00Z (problem families work-left-undone and waits-on-owner, both seen again after their fixes): an
// end that says work was not built, made, written or sent in this run, or left for a later run, is refused like "not
// reached"; and no line of any kind waits on the owner's go-ahead or OK or names blocked_by owner.
const UNDONE_MORE = /\bnot (?:built|made|written|sent|shipped|finished)\b[^.;]{0,40}\b(?:in this run|this run|today)\b|\bleft for (?:the next|a later|another) run\b|\bnext run (?:finishes|picks (?:it|them) up)\b/i;
const GO_AHEAD = /\bgo-?ahead\b|\bowner'?s? (?:OK|approval|sign-?off)\b|\bwaits? (?:for|on) the owner\b/i;
const MORE_FROM = Date.parse('2026-11-13T20:00:00Z');
const MAX_LINE = 16 * 1024;
// Text that must never reach a committed ledger: private keys, 1Password service tokens, bearer tokens, API secrets.
const SECRET = /-----BEGIN [A-Z ]*PRIVATE KEY|ops_[A-Za-z0-9_-]{20,}|\bBearer\s+[A-Za-z0-9._-]{20,}|\bsk-[A-Za-z0-9_-]{20,}|\bghp_[A-Za-z0-9]{20,}/;
const DAY = 86400000;
const PROMO_STATES = ['READY_FOR_DISTRIBUTION', 'PREPARE_FOR_SUBMISSION', 'WAITING_FOR_REVIEW', 'IN_REVIEW', 'PENDING_DEVELOPER_RELEASE', 'PENDING_APPLE_RELEASE', 'READY_FOR_REVIEW'];

// parseLines reads a JSONL string, returning the records and one problem per unreadable line.
export function parseLines(text, label = 'ledger') {
  const records = [], problems = [];
  text.split('\n').forEach((line, index) => {
    if (!line.trim()) return;
    try { records.push(JSON.parse(line)); } catch { problems.push(`${label} line ${index + 1} is not JSON`); }
  });
  return { records, problems };
}

// leftOpenProblems enforces "fix what you find": an action left deferred, failed or skipped names its blocker, and the
// end event lists everything still open with its blocker and what the owner must do.
export function leftOpenProblems(event) {
  if (!event.ts || Date.parse(event.ts) < FIX_RULE_FROM) return [];
  const problems = [];
  const open = event.event === 'action' && ['deferred', 'failed', 'skipped'].includes(event.status) && !event.dropped;
  const autonomous = Date.parse(event.ts) >= AUTONOMY_FROM;
  const allowed = autonomous ? BLOCKERS.filter(b => b !== 'owner') : BLOCKERS;
  if (open) {
    if (autonomous && event.blocked_by === 'owner') problems.push('nothing waits on the owner since 2026-11-12: drop owner-only work (status skipped, dropped: true) and route around it');
    else if (!allowed.includes(event.blocked_by)) problems.push(`a ${event.status} action needs blocked_by, one of ${allowed.join(', ')}; anything else is fixed in this run`);
    if (!event.reason) problems.push(`a ${event.status} action needs a reason naming the blocker and each way tried`);
    if (event.blocked_by === 'pacing' && (event.channel === 'shorts' || /\/shorts\b/.test(event.item || ''))) problems.push('a Short is never left for pacing: make it now and, once it passes the gate, make it public at once');
  }
  if (event.event === 'end') {
    if (!Array.isArray(event.left_open)) problems.push('end needs left_open: every issue still open, or [] when the run fixed everything');
    else event.left_open.forEach((o, i) => {
      if (autonomous && o?.blocked_by === 'owner') problems.push(`left_open ${i + 1} waits on the owner: drop it and route around it (James, 2026-11-12)`);
      else if (!o || !o.issue || !allowed.includes(o.blocked_by) || !o.needs) problems.push(`left_open ${i + 1} needs issue, blocked_by (${allowed.join(', ')}) and needs (what unblocks it)`);
    });
    const said = [event.operation, event.next, event.reason].filter(Boolean).join(' ');
    if ((autonomous && UNDONE.test(said)) || (Date.parse(event.ts) >= MORE_FROM && UNDONE_MORE.test(said))) problems.push('end says work was left undone without a blocker: do it, or log each item deferred with blocked_by');
  }
  if (Date.parse(event.ts) >= MORE_FROM && !event.dropped) {
    if (event.event !== 'action' && event.blocked_by === 'owner') problems.push('nothing waits on the owner since 2026-11-12: drop owner-only work and route around it, on findings too');
    if (event.event === 'finding' && ['deferred', 'failed'].includes(event.status) && !BLOCKERS.filter(b => b !== 'owner').includes(event.blocked_by)) problems.push(`a ${event.status} finding needs blocked_by (${BLOCKERS.filter(b => b !== 'owner').join(', ')}) and a reason, or it is fixed in this run`);
    if (!event.closes && GO_AHEAD.test([event.operation, event.reason, event.next].filter(Boolean).join(' '))) problems.push("no step waits on the owner's go-ahead or OK (James, 2026-11-12: the skills decide): do it now, or drop it and route around it");
  }
  return problems;
}

// The ledger is append-only, so a wrong line is corrected by a new one: the same run_id and event, with `corrects` set to
// the wrong line's ts. correctedLines returns the indexes the check reads through their correction, and a problem for a
// correction that names no earlier line.
export function correctedLines(records) {
  const fixed = new Set(), problems = [];
  records.forEach((c, at) => {
    if (!c?.corrects) return;
    const i = records.findIndex((e, j) => j < at && e.run_id === c.run_id && e.event === c.event && e.ts === c.corrects);
    if (i < 0) problems.push(`ledger line ${at + 1}: corrects names no earlier ${c.event} of ${c.run_id} at ${c.corrects}`);
    else fixed.add(i);
  });
  return { fixed, problems };
}

// eventProblems returns what is wrong with one ledger event.
export function eventProblems(event) {
  const problems = REQUIRED.filter(key => event[key] === undefined || event[key] === '').map(key => `missing ${key}`);
  if (event.v !== undefined && event.v !== 1) problems.push('v must be 1');
  if (event.event && !EVENTS.includes(event.event)) problems.push(`unknown event ${event.event}`);
  if (event.status && !STATUSES.includes(event.status)) problems.push(`unknown status ${event.status}`);
  if (event.ts && Number.isNaN(Date.parse(event.ts))) problems.push('ts is not a date');
  if (event.retry_after && Number.isNaN(Date.parse(event.retry_after))) problems.push('retry_after is not a date');
  problems.push(...leftOpenProblems(event));
  if (event.event === 'action' && event.item === 'invent' && event.status === 'ok' && !event.experiment) {
    problems.push('an ok invent action needs experiment: the id of the idea built and released in this run (references/invent.md)');
  }
  if (event.event === 'action' && event.item === 'discover' && ['ok', 'partial'].includes(event.status)) {
    const d = event.discovery || {};
    for (const key of ['audience', 'story', 'proof', 'fit', 'alternative', 'next']) {
      if (typeof d[key] !== 'string' || !d[key].trim()) problems.push('discover needs ' + key);
    }
    for (const key of ['example', 'route']) {
      if (!URL.canParse(d[key]) || new URL(d[key]).protocol !== 'https:') problems.push('discover needs https ' + key);
    }
    if (!['submitted', 'handoff', 'held', 'no-fit'].includes(d.decision)) problems.push('discover needs a decision');
    if (d.decision === 'submitted' && (!event.experiment || !/^marketing\/submissions\/[a-z0-9._-]+\.jsonl$/i.test(d.receipt))) {
      problems.push('a submission needs the experiment and private receipt path');
    }
    if (d.decision !== 'submitted' && !d.reason?.trim?.()) problems.push('give the reason for this decision');
    if (d.decision === 'handoff' && !d.item) problems.push('name the handoff item');
  }
  const text = JSON.stringify(event);
  if (text.length > MAX_LINE) problems.push('event is over 16 KiB; refer to an artifact instead');
  if (SECRET.test(text)) problems.push('event looks like it contains a secret');
  return problems;
}

// profileProblems returns what is wrong with one app's profile.
export function profileProblems(profile, name = profile.id) {
  const problems = [];
  for (const key of ['id', 'name', 'stage', 'goal', 'audience', 'positioning', 'backlog']) {
    if (profile[key] === undefined) problems.push(`${name}: missing ${key}`);
  }
  if (profile.stage && !STAGES.includes(profile.stage)) problems.push(`${name}: unknown stage ${profile.stage}`);
  // The phrase every Short gives (app-shorts reads it): checked on the App Store's own search by the daily
  // `search-phrase` item. rank is where the store listed the app for it (null: not found that day).
  // A web product (platform "web") lives at webUrl, not on the App Store: no search phrase, no store items. It is
  // judged on visits and plays (the pitch link's visit counter), so it needs the https address people open.
  if (profile.platform !== undefined && !PLATFORMS.includes(profile.platform)) problems.push(`${name}: platform must be one of ${PLATFORMS.join(', ')}`);
  if (profile.platform === 'web') {
    if (!/^https:\/\/\S+$/.test(profile.webUrl || '')) problems.push(`${name}: a web product needs webUrl, the https address people open`);
    if (profile.appStoreId) problems.push(`${name}: a web product has no appStoreId; drop platform "web" once it is on the App Store`);
  }
  const sp = profile.searchPhrase;
  if (profile.stage === 'live' && profile.platform !== 'web' && !(sp && typeof sp.phrase === 'string' && sp.phrase.trim() && !Number.isNaN(Date.parse(sp.checked)))) {
    problems.push(`${name}: searchPhrase needs { phrase, rank, checked }: the phrase the App Store's search lists the app for, and the date it was checked`);
  }
  const seen = new Set();
  for (const item of profile.backlog || []) {
    const label = `${name}/${item.id || '?'}`;
    for (const key of ['id', 'title', 'channel', 'runner', 'impact', 'effort']) {
      if (item[key] === undefined) problems.push(`${label}: missing ${key}`);
    }
    if (seen.has(item.id)) problems.push(`${label}: duplicate id`);
    seen.add(item.id);
    if (item.runner && !RUNNERS.includes(item.runner)) problems.push(`${label}: runner must be cloud or mac`);
    for (const key of ['impact', 'effort']) {
      if (item[key] !== undefined && !(Number.isInteger(item[key]) && item[key] >= 1 && item[key] <= 5)) problems.push(`${label}: ${key} must be 1 to 5`);
    }
    if (item.requires && !STAGES.includes(item.requires)) problems.push(`${label}: requires must be a stage`);
    if (item.repeat_days !== undefined && !(item.repeat_days > 0)) problems.push(`${label}: repeat_days must be positive`);
    if (item.not_before !== undefined) {
      if (!/^\d{4}-\d{2}-\d{2}$/.test(item.not_before) || Number.isNaN(Date.parse(item.not_before))) problems.push(`${label}: not_before must be a YYYY-MM-DD date`);
      if (!(typeof item.pace_reason === 'string' && item.pace_reason.trim())) problems.push(`${label}: not_before holds work back; add pace_reason naming the read it waits for`);
    }
    // A run does all known work (AGENTS.md), so recurring work comes back every run. A longer rest is a throttle and
    // must say why, in the owner's terms, so it can't creep back unnoticed the way "one guide a week" did.
    if (item.repeat_days > 1 && !(typeof item.pace_reason === 'string' && item.pace_reason.trim())) {
      problems.push(`${label}: repeat_days ${item.repeat_days} holds known work back; use 1, or add pace_reason saying why it must wait`);
    }
  }
  // Work the kill rule stopped for this app (SKILL.md, Learn), keyed by channel or item id:
  // { "youtube-shorts": { "since": date, "evidence": "..." } }.
  for (const [channel, stop] of Object.entries(profile.stopped || {})) {
    if (!stop || Number.isNaN(Date.parse(stop.since)) || !stop.evidence) problems.push(`${name}: stopped.${channel} needs since (a date) and evidence (the three results)`);
  }
  // Listing tests (references/channels.md, "The App Store funnel"): every change, with the date and snapshot.
  for (const [n, t] of (profile.listingTests || []).entries()) {
    if (!['impressions', 'tap-through', 'conversion'].includes(t.stage) || !t.field || Number.isNaN(Date.parse(t.prepared)) || !t.before || !(t.live || t.version)) {
      problems.push(`${name}: listingTests[${n}] needs stage, field, prepared (a date), before (the snapshot) and live (a date) or version`);
    }
    if (t.version === 'next' && !t.live && !t.before?.listing?.version) {
      problems.push(`${name}: listingTests[${n}] has version "next" but no before.listing.version (the version live when it was prepared), so learn cannot tell when it ships`);
    }
  }
  problems.push(...ideaProblems(profile, name));
  // Only live products get work (James, 2026-11-12), and that covers what is already built: an experiment for a product
  // not live is retired (problem family not-live-product-marketed: the Giraffe Stretch leaf-letters page shipped after
  // the rule because nothing checked what was already up).
  if (profile.stage && profile.stage !== 'live') for (const x of profile.experiments || []) {
    if ((x.verdicts || []).at(-1)?.verdict !== 'retire') problems.push(`${name}: experiments/${x.id} is for a product not live (stage ${profile.stage}): take its page down and give it a retire verdict`);
  }
  if (profile.hackerNews !== undefined) {
    const hn = profile.hackerNews;
    if (!/^https:\/\//.test(hn.url || '')) problems.push(`${name}: hackerNews.url must be an https URL`);
    if (!hn.tryIt) problems.push(`${name}: hackerNews.tryIt must say how someone tries it without signing up`);
    problems.push(...hnTitleProblems(hn.title).map(p => `${name}: hackerNews.title ${p}`));
  }
  return problems;
}

// ---- Hacker News ----
// Show HN rules (news.ycombinator.com/showhn.html and /newsguidelines.html): the maker posts it and is around to
// discuss it, people can try it without signing up, the title is plain, nobody is asked to vote or comment, reposts
// are fine only when the earlier one got no real attention in the last year, and posting is not automated. The owner
// chose on 2026-11-07 to have the Mac pass post anyway, so this keeps each post to what HN asks of a person: it decides
// whether a submission is due and builds HN's own pre-filled form, and the run submits only a link and a title.

const HN_TITLE_MAX = 80;
const HN_ATTENTION = { points: 10, comments: 5 };
const HN_GAP_DAYS = 30;      // one post across all apps per month: own work "part of the time"
const HN_REPOST_DAYS = 14;   // a repost waits at least two weeks after the last submission
const HN_PER_YEAR = 2;       // the first post and at most one repost per app in any 365 days
// HN_ACCOUNT is the owner's own Hacker News account, the one signed in to the Mac's Chrome (seen 2026-11-18). Its
// stories count toward the monthly limit even when no run posted them: on 2026-11-18 the pass posted Plenty 15 days
// after the owner had posted Data Center by hand, because only the ledger was read.
export const HN_ACCOUNT = '4stro';
// A story Hacker News killed on arrival is `dead`: only its signed-in author still sees it, so the Mac's Chrome shows
// a normal post while no reader ever does. Search (hn.algolia.com) does not list dead stories; the item API does.
// On 2026-11-18 every story the account had ever posted (3 of 3, back to 2025-12-31) was dead, and two Show HNs had
// been logged as posted and live.
const HN_DEAD_RUN = 2;       // this many newest stories in a row dead: the account's posts reach no one

// hnAccountStories shapes the item API's records of the owner's account into what hnVerdict reads.
export function hnAccountStories(items) {
  return items.filter(i => i && i.type === 'story' && !i.deleted)
    .map(i => ({ objectID: String(i.id), created_at: new Date(i.time * 1000).toISOString(), dead: i.dead === true, points: i.score ?? 0, num_comments: i.descendants ?? 0, title: i.title || '' }))
    .sort((a, b) => Date.parse(b.created_at) - Date.parse(a.created_at));
}

// hnDeadRun is how many of the account's newest stories in a row are dead (0 when the newest is alive).
export function hnDeadRun(accountStories) {
  const newestFirst = [...accountStories].sort((a, b) => Date.parse(b.created_at) - Date.parse(a.created_at));
  let run = 0;
  for (const s of newestFirst) { if (!s.dead) break; run++; }
  return run;
}

// hnTitleProblems returns what is wrong with a Show HN title.
export function hnTitleProblems(title) {
  if (!title) return ['is missing'];
  const problems = [];
  if (!title.startsWith('Show HN: ')) problems.push('must start with "Show HN: "');
  if (title.length > HN_TITLE_MAX) problems.push(`is over ${HN_TITLE_MAX} characters`);
  if (/!/.test(title)) problems.push('has an exclamation mark');
  if (title.replace(/^Show HN: /, '').split(/\s+/).some(w => /^[A-Z]{5,}$/.test(w))) problems.push('shouts a word in capitals');
  if (/\b(best|ultimate|revolutionary|amazing|game[- ]chang\w*|#1|blazing)\b/i.test(title)) problems.push('has hype words');
  return problems;
}

// hnStories keeps the stories that are this app's: its URL, or a Show HN naming it.
export function hnStories(profile, hits) {
  const strip = u => String(u || '').toLowerCase().replace(/^https?:\/\/(www\.)?/, '').replace(/[/?#]+$/, '');
  const url = strip(profile.hackerNews?.url);
  const name = profile.name.toLowerCase();
  const seen = new Set();
  return hits.filter(h => {
    if (seen.has(h.objectID)) return false;
    seen.add(h.objectID);
    const title = String(h.title || '').toLowerCase();
    return (url && strip(h.url) === url) || (title.startsWith('show hn') && title.includes(name));
  }).sort((a, b) => Date.parse(a.created_at) - Date.parse(b.created_at));
}

// hnVerdict says whether this app's Show HN is due now, from its profile, its stories on HN and the ledger.
// accountStories are the owner account's stories (any app, posted by a run or by hand): each one is a post for the
// monthly limit, like a ledger post.
export function hnVerdict(profile, stories, events, now = Date.now(), accountStories = []) {
  const no = reason => ({ due: false, reason });
  if (!profile.hackerNews) return no('not marked as a developer tool for Hacker News (no hackerNews in the profile)');
  if (profile.stage !== 'live') return no('not live yet: Show HN is for things people can try now');
  const deadRun = hnDeadRun(accountStories);
  if (deadRun >= HN_DEAD_RUN) {
    return { due: false, dead: true, reason: `the owner's account's ${deadRun} newest stories are dead (killed on arrival, newest news.ycombinator.com/item?id=${[...accountStories].sort((a, b) => Date.parse(b.created_at) - Date.parse(a.created_at))[0].objectID}); a post reaches no one until Hacker News's moderators clear the account (problem family hn-posts-dead)` };
  }
  const posts = events.filter(e => e.event === 'action' && e.channel === 'hacker-news' && e.status === 'ok');
  const lastPost = posts[posts.length - 1];
  if (lastPost && now - Date.parse(lastPost.ts) < HN_GAP_DAYS * DAY) {
    return no(`a Hacker News post (${lastPost.app}) was ${Math.floor((now - Date.parse(lastPost.ts)) / DAY)} days ago; one a month across all apps`);
  }
  const lastOwn = accountStories.filter(s => now - Date.parse(s.created_at) < HN_GAP_DAYS * DAY).sort((a, b) => Date.parse(b.created_at) - Date.parse(a.created_at))[0];
  if (lastOwn) {
    return no(`the owner's account posted news.ycombinator.com/item?id=${lastOwn.objectID} ${Math.floor((now - Date.parse(lastOwn.created_at)) / DAY)} days ago; one a month across all apps`);
  }
  const recent = stories.filter(s => now - Date.parse(s.created_at) < 365 * DAY);
  const noticed = recent.find(s => s.points >= HN_ATTENTION.points || s.num_comments >= HN_ATTENTION.comments);
  if (noticed) return no(`already discussed: news.ycombinator.com/item?id=${noticed.objectID} (${noticed.points} points, ${noticed.num_comments} comments)`);
  if (recent.length >= HN_PER_YEAR) return no(`submitted ${recent.length} times in the last year; no more reposts`);
  const newest = recent[recent.length - 1];
  if (newest && now - Date.parse(newest.created_at) < HN_REPOST_DAYS * DAY) return no(`submitted ${Math.floor((now - Date.parse(newest.created_at)) / DAY)} days ago; a repost waits ${HN_REPOST_DAYS} days`);
  return { due: true, repost: recent.length > 0, reason: recent.length ? 'the earlier submission got no real attention, so one repost is allowed' : 'never submitted' };
}

// hnSubmitLink is Hacker News's own pre-filled submit form, opened in the owner's signed-in browser.
export const hnSubmitLink = (url, title) => `https://news.ycombinator.com/submitlink?u=${encodeURIComponent(url)}&t=${encodeURIComponent(title)}`;

// itemState derives a backlog item's state from the ledger. Only an `action` can change it: a `finding` that mentions
// an item ("passed over it today") is commentary. The newest action decides: `ok` finishes it
// (until repeat_days pass for recurring work), `deferred` or `failed` parks it until retry_after (default three days),
// `skipped` with `dropped: true` retires it, and anything else leaves it open.
// `shorts` is the app's entry from the app-shorts registry, when the registry is on this machine: its episodes and the
// app's cadenceDays (which youtube-growth raises when Shorts lift downloads). A Shorts item is done only while its
// Short is on the channel: one pulled, superseded or never uploaded reopens it. It then rests for the registry's
// cadence, so the pace of each app's Shorts has one owner.
export function itemState(item, events, app, now = Date.now(), shorts) {
  const episodes = Array.isArray(shorts) ? shorts : shorts?.episodes;
  // Only the recurring `shorts` item takes the cadence. A one-off Shorts item (re-title one video, say) is done once
  // its Short stands: on 2026-11-27 LOB's short-title-address, done 2026-11-14, had reopened with the 7-day cadence.
  if (item.channel === 'youtube-shorts' && item.id === 'shorts' && shorts?.cadenceDays) item = { ...item, repeat_days: shorts.cadenceDays };
  const mine = events.filter(e => e.event === 'action' && e.app === app && e.item === item.id && e.status !== 'running');
  const last = mine[mine.length - 1];
  // A Short made under another item or run (an app-shorts run, a carried job) still rests the item for the cadence:
  // on 2026-11-16 Newsworthy's item showed open because its newest `shorts` action was an 11-10 deferral, though
  // its Short of 2026-11-13 was live with a 7-day cadence.
  if (item.channel === 'youtube-shorts' && Array.isArray(episodes) && item.repeat_days) {
    const posted = episodes.filter(e => ON_CHANNEL.includes(e.status)).map(e => Date.parse(e.postedAt || e.publishAt || 0)).filter(t => t > 0 && t <= now);
    const newest = posted.length ? Math.max(...posted) : 0;
    const rest = item.repeat_days * DAY;
    if (newest && (!last || newest > Date.parse(last.ts)) && now - newest < rest - Math.min(DAY / 2, rest / 2)) {
      return { state: 'resting', last, why: 'a Short made outside this item is on the channel' };
    }
  }
  if (!last) return { state: 'open', last: null };
  const at = Date.parse(last.ts);
  if (last.status === 'skipped' && last.dropped) return { state: 'dropped', last };
  if (last.status === 'ok' || last.status === 'partial') {
    if (item.channel === 'youtube-shorts' && episodes && !shortStands(episodes, last)) return { state: 'open', last, why: 'its Short is not live or scheduled in the registry' };
    // Grace of half the interval, at most half a day, so a daily run that starts a few minutes earlier than
    // yesterday's still sees the item while a shorter repeat keeps a rest above zero.
    const rest = item.repeat_days * DAY;
    if (item.repeat_days && now - at >= rest - Math.min(DAY / 2, rest / 2)) return { state: 'open', last };
    return { state: item.repeat_days ? 'resting' : 'done', last };
  }
  if (last.status === 'deferred' || last.status === 'failed' || last.status === 'skipped') {
    const until = last.retry_after ? Date.parse(last.retry_after) : at + 3 * DAY;
    return now >= until ? { state: 'open', last } : { state: 'parked', last };
  }
  return { state: 'open', last };
}

// shortStands says whether the Short an `ok` action made is still on the channel (scheduled, live or retired, as
// app-shorts counts them): an episode named in the action, or one posted or scheduled from half a day before it on.
// The app-level `liveOrScheduled` of `shorts.mjs views` is not enough alone: an app's old legacy Short would keep the
// item done after its new Short was pulled.
export function shortStands(episodes, action) {
  const text = JSON.stringify(action);
  const since = Date.parse(action.ts) - DAY / 2;
  return episodes.some(e => ON_CHANNEL.includes(e.status) &&
    (text.includes(e.id) || (e.videoId && text.includes(e.videoId)) || Date.parse(e.publishAt || e.postedAt || 0) >= since));
}

// episodesFor returns an app's Shorts and cadence from the registry (matched by the profile's shortsSlug), or undefined
// without a registry.
export function episodesFor(registry, profile) {
  if (!registry) return undefined;
  const slug = profile.shortsSlug || profile.id;
  return { episodes: (registry.episodes || []).filter(e => e.app === slug), cadenceDays: registry.apps?.[slug]?.cadenceDays ?? 7 };
}

// ---- invent: ideas and experiments (references/invent.md) ----
// The owner, 2026-11-12: "wild creative ideas wanted". Each profile keeps `ideas` (the backlog of new ways to reach
// people, scored) and `experiments` (each idea built and released, with a measure, a judge date and verdicts). `next`
// offers <app>/invent every week, and the next day again while no experiment is in flight, so a product always has one
// live test. It offers <app>/judge-<id> once a judge date has come. `learn` prints each experiment's state.

export const JUDGE_DAYS = 14;
export const VERDICTS = ['keep', 'change', 'retire'];
export const NEEDS = ['person', 'money'];
const isDate = v => typeof v === 'string' && !Number.isNaN(Date.parse(v));

// experimentState: `due` once the judge date has come with no final verdict, `in flight` before it, else the verdict.
// A `change` verdict sends it back in flight with a new judge date.
export function experimentState(x, now = Date.now()) {
  const last = (x.verdicts || []).at(-1);
  if (last && last.verdict !== 'change') return { state: last.verdict, last };
  return { state: now >= Date.parse(x.judge) ? 'due' : 'in flight', last };
}

export const inFlight = (profile, now = Date.now()) => (profile.experiments || []).some(x => ['due', 'in flight'].includes(experimentState(x, now).state));

export function ideaProblems(profile, name = profile.id) {
  const problems = [], ids = new Set();
  for (const idea of profile.ideas || []) {
    const label = `${name}: ideas/${idea.id || '?'}`;
    for (const key of ['id', 'title', 'pattern', 'reaches', 'size', 'effort', 'moves']) if (idea[key] === undefined || idea[key] === '') problems.push(`${label}: missing ${key}`);
    if (ids.has(idea.id)) problems.push(`${label}: duplicate id`);
    ids.add(idea.id);
    if (idea.effort !== undefined && !(Number.isInteger(idea.effort) && idea.effort >= 1 && idea.effort <= 5)) problems.push(`${label}: effort must be 1 to 5`);
    if (idea.needs !== undefined && !NEEDS.includes(idea.needs)) problems.push(`${label}: needs must be one of ${NEEDS.join(', ')}`);
    if (idea.needs && !(idea.cost && idea.returns)) problems.push(`${label}: an idea that needs a ${idea.needs} goes on the owner's options list with cost and returns`);
  }
  const seen = new Set();
  for (const x of profile.experiments || []) {
    const label = `${name}: experiments/${x.id || '?'}`;
    for (const key of ['id', 'idea', 'pattern', 'url', 'measure']) if (!x[key]) problems.push(`${label}: missing ${key}`);
    if (seen.has(x.id)) problems.push(`${label}: duplicate id`);
    seen.add(x.id);
    if (x.url && !/^https:\/\/\S+$/.test(x.url)) problems.push(`${label}: url must be the live https address`);
    if (!isDate(x.shipped) || !isDate(x.judge)) { problems.push(`${label}: shipped and judge must be dates`); continue; }
    // The wait runs from the ship date, or from the one change when there was one.
    const verdicts = x.verdicts || [];
    const changedOn = verdicts.find(v => v?.verdict === 'change' && isDate(v.on))?.on;
    const wait = (Date.parse(x.judge) - Date.parse(changedOn || x.shipped)) / DAY;
    if (Date.parse(x.judge) < Date.parse(x.shipped)) problems.push(`${label}: judge comes before shipped`);
    if (wait > JUDGE_DAYS && !(typeof x.judge_reason === 'string' && x.judge_reason.trim())) problems.push(`${label}: judge is ${Math.round(wait)} days after ${changedOn ? 'the change' : 'shipped'}; use ${JUDGE_DAYS}, or add judge_reason saying why it needs longer`);
    verdicts.forEach((v, i) => {
      if (!VERDICTS.includes(v?.verdict) || !isDate(v?.on) || !v?.evidence) problems.push(`${label}: verdicts[${i}] needs on (a date), verdict (${VERDICTS.join(', ')}) and evidence`);
    });
    if (verdicts.filter(v => v?.verdict === 'change').length > 1) problems.push(`${label}: an experiment changes once; the next verdict is keep or retire`);
    const last = verdicts.at(-1);
    if (last?.verdict === 'change' && isDate(last.on) && Date.parse(x.judge) <= Date.parse(last.on)) problems.push(`${label}: after a change, set a new judge date`);
  }
  return problems;
}

// experimentItems are the discovery, invent and judge items `next` adds for one profile; they live in no backlog.
export function experimentItems(profile, now = Date.now()) {
  const invent = { id: 'invent', title: 'Invent: write new ideas, then build and release the best as an experiment', channel: 'invent', runner: 'cloud', impact: 5, effort: 3,
    repeat_days: inFlight(profile, now) ? 7 : 1, how: 'references/invent.md, "The Invent step"' };
  const judges = (profile.experiments || []).filter(x => experimentState(x, now).state === 'due')
    .map(x => ({ id: `judge-${x.id}`, title: `Judge experiment: ${x.idea} (${x.measure})`, channel: 'invent', runner: 'cloud', impact: 5, effort: 1, judgeOnly: true, how: 'references/invent.md, "Judging an experiment"' }));
  // The search for an audience stays due even with a site test in flight or a closed mailbox.
  const discover = { id: 'discover', title: 'Find who already reaches this audience and work invited story leads (references/discovery.md)',
    channel: 'discovery', runner: 'cloud', impact: 5, effort: 2, repeat_days: 7,
    how: 'references/discovery.md. Check prior replies, receipts and verdicts. Record the source, route, decision and next read.' };
  return [discover, invent, ...judges];
}

// ownerOptions lists the ideas that need a person or money: the report's options line for the owner.
export const ownerOptions = profile => (profile.ideas || []).filter(i => i.needs && !['shipped', 'retired'].includes(i.status));

// rank orders the open items across apps by expected downloads per unit of work. Each app's `weight` is its share of
// attention, and an app that was worked on recently waits behind one that was not, so no app starves.
// A channel the kill rule stopped for an app gets no more work there (SKILL.md, Learn).
// Only a live product gets work (James, 2026-11-12: "we need to market everything", clarified "every app/service that
// is live, i mean"): a profile whose `stage` is not `live` lists no item, invent and judge items included.
// A midday or reply pass (`pass`, cloud only) lists only items deferred or failed earlier today, then its own work.
// missingProfiles: apps live on the App Store (either site's store.json) with no marketing profile. Every released app
// on both teams runs a full campaign (the owner, 2026-11-06), and a profile written a day late cost Importron, Hanzi
// Cards and Data Center a day of items and of Apple numbers (problem family live-app-without-profile).
export function missingProfiles(profiles, storeApps) {
  const known = new Set(profiles.map(p => String(p.appStoreId || '')));
  return storeApps.filter(a => a.status === 'available' && !known.has(String(a.id)));
}

export function rank(profiles, events, { runner, now = Date.now(), registry, pass = 'full', run_id, storeApps = [] } = {}) {
  const items = [];
  const passing = runner === 'cloud' && pass !== 'full';
  if (!passing && (!runner || runner === 'cloud')) for (const a of missingProfiles(profiles, storeApps)) {
    if (run_id && events.some(e => e.event === 'action' && e.run_id === run_id && e.app === 'all' && e.item === `profile-${a.id}`)) continue;
    items.push({ app: 'all', id: `profile-${a.id}`, title: `Write the marketing profile for ${a.name} (live on the App Store, ${a.site} site, id${a.id}), then its baseline on the Mac`, channel: 'strategy', runner: 'cloud', score: 100, how: 'SKILL.md, "One strategy per app": write marketing/apps/<id>.json; check validates it' });
  }
  for (const profile of profiles) {
    if (profile.stage !== 'live') continue;
    const appEvents = events.filter(e => e.event === 'action' && e.app === profile.id && e.item && e.status === 'ok');
    const lastWorked = appEvents.length ? Date.parse(appEvents[appEvents.length - 1].ts) : 0;
    const idleDays = lastWorked ? Math.min((now - lastWorked) / DAY, 7) : 7;
    const episodes = episodesFor(registry, profile);
    const finished = id => ['done', 'resting'].includes(itemState(profile.backlog.find(b => b.id === id) || { id }, events, profile.id, now, episodes).state);
    for (const item of [...profile.backlog, ...experimentItems(profile, now)]) {
      if (runner && item.runner !== runner) continue;
      if (item.requires && item.requires !== profile.stage) continue;
      if (profile.stopped?.[item.channel] || profile.stopped?.[item.id]) continue;
      if (item.after && !item.after.every(finished)) continue;
      // An item whose turn comes on a known date (after a read that would overlap) stays off the list until that Pacific
      // day, so no run has to log it as a problem first (2026-12-24: space-worms/secondary-category).
      if (item.not_before && new Date(now).toLocaleDateString('en-CA', { timeZone: 'America/Los_Angeles' }) < item.not_before) continue;
      // A judge item is open while its experiment is due; writing the verdict into the profile closes it.
      const state = itemState(item, events, profile.id, now, episodes);
      if (passing ? !deferredToday(state, now) : !item.judgeOnly && state.state !== 'open') continue;
      const score = (item.impact / item.effort) * (profile.weight || 1) * (1 + idleDays / 7);
      items.push({ app: profile.id, id: item.id, title: item.title, channel: item.channel, runner: item.runner, score: Math.round(score * 100) / 100, how: item.how });
    }
  }
  // The pass's own work, listed until this run (run_id) logs an action for it.
  if (passing) for (const item of PASS_ITEMS[pass] || []) {
    if (run_id && events.some(e => e.event === 'action' && e.run_id === run_id && e.app === 'all' && e.item === item.id)) continue;
    items.push({ app: 'all', id: item.id, title: item.title, channel: item.channel, runner: item.runner, score: item.impact / item.effort, how: 'SKILL.md, "Three cloud runs a day"' });
  }
  return items.sort((a, b) => b.score - a.score || a.app.localeCompare(b.app) || a.id.localeCompare(b.id));
}

// ---- Apple's Analytics Reports ----
// Each report comes as daily instances. An instance can hold several dates (late data, corrections), and the instance
// with the newest processing date replaces every date it holds: Apple says to use the latest instance and never to add
// a date's rows across instances (developer.apple.com/documentation/analytics-reports/data-completeness-corrections).
// So every count is kept per date, the newest instance wins a date, and totals are sums over unique dates.

// tsvTable reads one report segment: its rows as objects keyed by lower-case column name.
function tsvTable(tsv, label) {
  const [head, ...lines] = tsv.trim().split('\n');
  const columns = head.split('\t').map(c => c.trim().toLowerCase());
  if (!columns.includes('date') || !columns.includes('counts')) throw new Error(`The ${label} report has no Date or Counts column`);
  return lines.filter(Boolean).map(line => { const cell = line.split('\t'); return Object.fromEntries(columns.map((c, i) => [c, cell[i] ?? ''])); });
}
const bump = (map, key, n) => { map[key] = (map[key] || 0) + n; };

// downloadRows reads "App Downloads Standard": first-time downloads and redownloads by day, and first-time downloads by
// source type (App Store search, App Store browse, Web referrer, App referrer, Unavailable...) by day and in all.
// When the report names the storefront (Territory, a country code), first-time downloads are also kept by territory:
// on 2026-11-18 35 of 62 came from outside the United States while every listing was en-US only, and nothing stored it.
export function downloadRows(tsv) {
  const out = { days: {}, sources: {} };
  for (const row of tsvTable(tsv, 'downloads')) {
    const count = Number(row.counts) || 0, kind = row['download type'].toLowerCase();
    const day = (out.days[row.date] ||= { first: 0, re: 0 });
    if (kind.includes('first')) {
      day.first += count;
      const from = row['source type'] || 'Unknown';
      bump((day.sources ||= {}), from, count);
      bump(out.sources, from, count);
      if (row.territory) bump((day.territories ||= {}), row.territory, count);
    } else if (kind.includes('redownload')) day.re += count;
  }
  return out;
}

// referrerRows reads a Detailed report ("App Downloads Detailed" or "App Store Discovery and Engagement Detailed"): by
// day, first-time downloads or product page views from each app or web referrer ("Web referrer: ouro-apps.vercel.app",
// "App referrer: com.google.ios.youtube"). Apple withholds Detailed rows under its privacy threshold, so a missing
// referrer is "not shown", never zero.
export function referrerRows(tsv, kind = 'downloads') {
  const out = { days: {} };
  for (const row of tsvTable(tsv, `${kind} detailed`)) {
    const wanted = kind === 'downloads' ? String(row['download type']).toLowerCase().includes('first') : row.event === 'Page view';
    const type = row['source type'] || '';
    // Campaigns can appear without a named referrer, and the same date can
    // be revised. Keep only known site campaign shapes. Absent stays unknown.
    if (wanted && kind === 'downloads' && /^web-[a-z0-9-]{1,26}$/.test(row.campaign || '')) {
      bump(((out.days[row.date] ||= {}).campaigns ||= {}), row.campaign, Number(row.counts) || 0);
    }
    if (!wanted || !/referrer/i.test(type)) continue;
    bump(((out.days[row.date] ||= {}).referrers ||= {}), `${type}: ${row['source info'] || 'unknown'}`, Number(row.counts) || 0);
  }
  return out;
}

// discoveryRows reads "App Store Discovery and Engagement Standard": impressions, product page views and taps by day,
// and page views by source type.
export function discoveryRows(tsv) {
  const out = { days: {} };
  for (const row of tsvTable(tsv, 'discovery')) {
    const count = Number(row.counts) || 0;
    const day = (out.days[row.date] ||= { impressions: 0, pageViews: 0, taps: 0 });
    if (row.event === 'Impression') {
      day.impressions += count;
      if (row.territory) bump((day.impressionTerritories ||= {}), row.territory, count);
    }
    else if (row.event === 'Tap') day.taps += count;
    else if (row.event === 'Page view') {
      day.pageViews += count;
      bump((day.pageViewSources ||= {}), row['source type'] || 'Unknown', count);
    }
  }
  return out;
}

// The reports a pull reads, the metrics source each is stored under, and how to read it.
export const REPORTS = [
  { name: 'App Downloads Standard', source: 'asc-analytics', read: downloadRows },
  { name: 'App Downloads Detailed', source: 'asc-downloads-detailed', read: tsv => referrerRows(tsv, 'downloads') },
  { name: 'App Store Discovery and Engagement Standard', source: 'asc-discovery', read: discoveryRows },
  { name: 'App Store Discovery and Engagement Detailed', source: 'asc-discovery-detailed', read: tsv => referrerRows(tsv, 'page views') }
];

// addDay adds one segment's counts for a day into another (segments of one instance are parts of one batch).
function addDay(into, day) {
  for (const [key, value] of Object.entries(day)) {
    if (typeof value === 'number') into[key] = (into[key] || 0) + value;
    else { into[key] ||= {}; for (const [k, n] of Object.entries(value)) bump(into[key], k, n); }
  }
  return into;
}

// newestPerDay merges instances ({ processingDate, days }): segments of one instance add up, and for each date the
// instance with the newest processing date replaces the older ones.
export function newestPerDay(instances) {
  const byInstance = new Map();
  for (const i of instances) {
    const days = byInstance.get(i.processingDate) || {};
    for (const [date, day] of Object.entries(i.days)) addDay((days[date] ||= {}), day);
    byInstance.set(i.processingDate, days);
  }
  const merged = {};
  for (const date of [...byInstance.keys()].sort()) Object.assign(merged, byInstance.get(date));
  return merged;
}

// mergedDays gives an app's days for one report from every stored line, newer lines replacing a date (lines are
// appended in time order, so file order is processing order).
export function mergedDays(metrics, app, source = 'asc-analytics') {
  const days = {};
  for (const m of metrics) if (m.app === app && m.source === source && m.days) Object.assign(days, m.days);
  return days;
}

// snapshotHistory is an app's snapshot days: the ones Apple serves now over the copy metrics.jsonl keeps. Apple stops
// serving a one-time snapshot after some weeks, and the days it held are still true.
export function snapshotHistory(metrics, app, fetched) {
  return { ...mergedDays(metrics, app, 'asc-snapshot'), ...(fetched || {}) };
}

const sumOf = (days, key) => Object.values(days).reduce((n, d) => n + (d[key] || 0), 0);
function totalsOf(days, key) {
  const out = {};
  for (const d of Object.values(days)) for (const [k, n] of Object.entries(d[key] || {})) bump(out, k, n);
  return out;
}

// withTerritories adds a by-territory total only when the days carry one (lines pulled before 1.32.16 do not).
const withTerritories = (values, key, totals) => (Object.keys(totals).length ? { ...values, [key]: totals } : values);

// territoryShare reads first-time downloads by territory between two days (inclusive): the total that names a
// territory, how many came from `home`, and the rest by territory, largest first. It is how a listing-language
// experiment is judged: the same window before and after the language went live.
export function territoryShare(days, from, to, home = 'US') {
  const totals = {};
  for (const [date, d] of Object.entries(days)) if (date >= from && date <= to) for (const [k, n] of Object.entries(d.territories || {})) bump(totals, k, n);
  const named = Object.values(totals).reduce((a, b) => a + b, 0);
  const abroad = Object.entries(totals).filter(([k]) => k !== home).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
  return { named, home: totals[home] || 0, abroad: named - (totals[home] || 0), byTerritory: Object.fromEntries(abroad) };
}

// reportValues turns an app's merged days for one report into the values a metrics line carries. Totals come only from
// unique days, so a date Apple repeats in a later instance is counted once.
export function reportValues(source, days) {
  if (source === 'asc-analytics') return withTerritories({ downloads: sumOf(days, 'first'), redownloads: sumOf(days, 're'), sources: totalsOf(days, 'sources') }, 'territories', totalsOf(days, 'territories'));
  if (source === 'asc-discovery') return withTerritories({ impressions: sumOf(days, 'impressions'), pageViews: sumOf(days, 'pageViews'), pageViewSources: totalsOf(days, 'pageViewSources') }, 'impressionTerritories', totalsOf(days, 'impressionTerritories'));
  if (source === 'asc-downloads-detailed') return withTerritories({ downloadReferrers: totalsOf(days, 'referrers') }, 'firstByCampaign', totalsOf(days, 'campaigns'));
  if (source === 'asc-discovery-detailed') return { pageViewReferrers: totalsOf(days, 'referrers') };
  return {};
}

// downloadsMismatch says when an app's newest downloads total disagrees with the sum of its unique days, as it did when
// pulls added a repeated date again (Füd showed 5 for 3).
export function downloadsMismatch(metrics, app) {
  const days = mergedDays(metrics, app);
  if (!Object.keys(days).length) return null;
  const shown = latest(metrics, app).downloads, unique = sumOf(days, 'first');
  return shown === unique ? null : { shown, unique };
}

// ---- files ----

function rootOf(args) {
  if (args.root) return args.root;
  const got = spawnSync('git', ['rev-parse', '--show-toplevel'], { encoding: 'utf8' });
  if (got.status !== 0) throw new Error('Run inside the app-sites checkout or pass --root');
  return got.stdout.trim();
}
const dirOf = root => join(root, 'marketing');
function loadProfiles(root) {
  const dir = join(dirOf(root), 'apps');
  return readdirSync(dir).filter(f => f.endsWith('.json')).sort().map(f => JSON.parse(readFileSync(join(dir, f), 'utf8')));
}
function loadJsonl(path, label) {
  return existsSync(path) ? parseLines(readFileSync(path, 'utf8'), label) : { records: [], problems: [] };
}
const loadEvents = root => loadJsonl(join(dirOf(root), 'ledger.jsonl'), 'ledger').records;
// Both sites' store.json (refreshed by app-sites' store-sync), as one list of { site, id, name, status }.
export function loadStoreApps(root) {
  return ['astrojams', 'ouro'].flatMap(site => {
    const file = join(root, 'sites', site, 'src/data/store.json');
    if (!existsSync(file)) return [];
    return Object.entries(JSON.parse(readFileSync(file, 'utf8')).apps || {}).map(([id, a]) => ({ site, id, name: a.name, status: a.status }));
  });
}
const loadMetrics = root => loadJsonl(join(dirOf(root), 'metrics.jsonl'), 'metrics').records;
const loadPitchQueue = root => loadJsonl(join(dirOf(root), 'pitches.jsonl'), 'pitches');
// Untagged agent test loads the visit counter could not tell apart, recorded by the run that made them (append-only).
const loadExcludedVisits = root => loadJsonl(join(dirOf(root), 'visits-excluded.jsonl'), 'visits-excluded');
export function excludedVisitProblems(records) {
  return records.flatMap((x, i) => {
    const bad = [];
    if (!/^\d{4}-\d{2}-\d{2}$/.test(x.day || '')) bad.push('day (YYYY-MM-DD, Pacific)');
    if (!x.site || typeof x.site !== 'string') bad.push('site');
    if (typeof x.section !== 'string') bad.push('section ("" for a home page)');
    if (!x.source || typeof x.source !== 'string') bad.push('source');
    if (!Number.isInteger(x.n) || x.n < 1) bad.push('n (a whole number of loads)');
    if (!x.reason || !x.run_id) bad.push('reason and run_id (which run made the loads)');
    return bad.length ? [`visits-excluded.jsonl line ${i + 1} needs ${bad.join(', ')}`] : [];
  });
}
const REGISTRY = '/Volumes/ssd/projects/app-shorts/registry.json';
const MAC_HOME = '/Volumes/ssd/projects/app-marketing';
function loadRegistry(args = {}) {
  const path = typeof args.registry === 'string' ? args.registry : REGISTRY;
  return existsSync(path) ? JSON.parse(readFileSync(path, 'utf8')) : undefined;
}

// runnerOf reads the runner from an event, or from its run id (mkt-mac-..., mkt-cloud-...).
export const runnerOf = event => event.runner || /^mkt-(cloud|mac)-/.exec(event.run_id || '')?.[1];

// endProblems refuses an end that leaves due work undone: every item `next` still lists for the runner was neither
// done nor logged with an allowed blocker in this run (James, 2026-11-10 and 2026-11-12).
export function endProblems(event, profiles, events, { now = Date.now(), registry, storeApps = [] } = {}) {
  if (event.event !== 'end' || Date.parse(event.ts) < AUTONOMY_FROM) return [];
  const runner = runnerOf(event);
  if (!runner) return [];
  // The Mac pass ends twice: its core stage (mkt-mac-...) before Shorts are made, and the Shorts stage
  // (mkt-mac-shorts-...), so a slow or failed Short never holds up the rest. Each answers for its own items.
  const shortsStage = /^mkt-mac-shorts-/.test(event.run_id || '');
  const due = rank(profiles, events, { runner, now, registry, pass: passOf(event), run_id: event.run_id, storeApps })
    .filter(i => runner !== 'mac' || (i.channel === 'youtube-shorts') === shortsStage);
  return due.length ? [`end leaves ${due.length} due ${runner} item(s) undone: ${due.map(i => `${i.app}/${i.id}`).join(', ')}. Do each, or log it as an action with blocked_by`] : [];
}

// passProblems keeps a midday or reply pass to its work (SKILL.md, "Three cloud runs a day"): an item action in a pass
// is the pass's own work (app "all") or an item an earlier run deferred or failed today.
export function passProblems(event, profiles, events, { now = Date.now(), registry } = {}) {
  const pass = passOf(event);
  if (event.event !== 'action' || !event.item || pass === 'full' || runnerOf(event) !== 'cloud') return [];
  if (event.app === 'all' && (PASS_ITEMS[pass] || []).some(i => i.id === event.item)) return [];
  const profile = profiles.find(p => p.id === event.app);
  const item = profile && [...profile.backlog, ...experimentItems(profile, now)].find(b => b.id === event.item);
  const earlier = events.filter(e => e.run_id !== event.run_id);
  if (item && deferredToday(itemState(item, earlier, profile.id, now, episodesFor(registry, profile)), now)) return [];
  return [`a ${pass} pass does only today's deferred or failed items and ${(PASS_ITEMS[pass] || []).map(i => `all/${i.id}`).join(', ')}; ${event.app}/${event.item} is full-run work`];
}

// A live form proves where to pitch. A private receipt proves which pitch got through.
function discoveryEvidence(root, event, profiles, logging = false) {
  if (event.event !== 'action' || event.item !== 'discover' || !['ok', 'partial'].includes(event.status)) return [];
  const d = event.discovery || {};
  const profile = profiles.find(p => p.id === event.app);
  if (!profile) return ['discover needs one product'];
  // Handed-off tasks can be removed after they run. Check them while logging.
  if (logging && d.decision === 'handoff' && !profile.backlog.some(b => b.id === d.item && b.runner === 'mac')) {
    return ['missing Mac handoff item'];
  }
  if (d.decision !== 'submitted') return [];
  const trial = profile.experiments?.find(x => x.id === event.experiment);
  if (!trial || !trial.receipt || trial.receipt !== d.receipt || !/^marketing\/submissions\/[a-z0-9._-]+\.jsonl$/i.test(d.receipt)) {
    return ['missing experiment with this receipt'];
  }
  const { records: rows, problems } = loadJsonl(join(root, d.receipt), 'receipt');
  const first = rows[0];
  const object = profile.appStoreId || profile.webUrl?.replace(/\/$/, '');
  if (problems.length || !object || first?.stage !== 'prepared' || first.object !== object ||
      d.receipt !== 'marketing/submissions/' + first.effect + '.jsonl' ||
      !rows.some(r => r.stage === 'decision' && r.acknowledged === true && r.effect === first.effect &&
        r.scope === first.scope && r.job === first.job && r.slot === first.slot && r.host === first.host)) {
    return ['no acknowledged receipt for this product'];
  }
  return [];
}

// appendEvent stamps, validates and appends one event.
export function appendEvent(root, input, { registry } = {}) {
  const event = { v: 1, ts: new Date().toISOString(), skill: 'app-marketing', ...input };
  const events = loadEvents(root);
  if (event.event === 'end' && runnerOf(event) === 'mac' && !event.corrects) {
    event.browser = browserEnd(event, events);
  }
  const profiles = loadProfiles(root);
  const problems = [...eventProblems(event), ...discoveryEvidence(root, event, profiles, true)];
  if (event.event === 'end' && !event.corrects && runnerOf(event)) {
    const run = events.filter(e => e.run_id === event.run_id);
    if (run.some(e => e.event === 'end')) problems.push('run already ended. Use corrects for a correction or a new run ID for a follow-up');
    if (!run.some(e => e.event === 'start')) problems.push('missing start for this run');
    if (!run.some(e => ['action', 'finding'].includes(e.event))) problems.push('log the action or the finding that left no work due');
    if (!run.some(e => e.event === 'verify')) problems.push('log a verify event for this run with the outcome or evidence that nothing was due');
  }
  if (event.event === 'end') problems.push(...endProblems(event, profiles, events, { now: Date.parse(event.ts), registry, storeApps: loadStoreApps(root) }));
  // check refuses an app with no profile, so log refuses it first; name another business in targets instead.
  const known = event.app && event.app !== 'all' ? profiles.find(p => p.id === event.app) : null;
  if (event.app && event.app !== 'all' && !known) problems.push(`unknown app ${event.app} (no marketing profile; name it in targets)`);
  // Work goes only to live products (James, 2026-11-12, SKILL.md "Market every live product"); a product not yet live
  // gets nothing until its profile's stage is live.
  if (known && known.stage !== 'live' && event.event === 'action' && event.item) problems.push(`${event.app} is not live (stage ${known.stage}): no marketing work until it is`);
  problems.push(...passProblems(event, profiles, events, { now: Date.parse(event.ts), registry }));
  // A correction must name an earlier line, as check requires; log refuses what check would later fail.
  if (event.corrects && !events.some(e => e.run_id === event.run_id && e.event === event.event && e.ts === event.corrects)) problems.push(`corrects names no earlier ${event.event} of ${event.run_id} at ${event.corrects}`);
  // Repeating problems (SKILL.md): the family key, valid closing lines, and no recurring family met and left as it was.
  problems.push(...logProblems(event, events, loadFamilies(), { metrics: loadJsonl(join(dirOf(root), 'metrics.jsonl'), 'metrics').records, git: gitLandings({ skills: SKILLS_GIT_ROOT, 'app-sites': root }) }));
  if (problems.length) throw new Error('Not logged: ' + problems.join('; '));
  appendFileSync(join(dirOf(root), 'ledger.jsonl'), JSON.stringify(event) + '\n');
  return event;
}

// ---- commands ----

async function cmdCheck(root) {
  for (const row of retiredAttempts(root)) {
    console.log('Retired, delivery unknown. Skip lookup and retry: ' + row.effect + ' (' + row.scope + ')');
  }
  const problems = [];
  const profiles = loadProfiles(root);
  profiles.forEach(p => problems.push(...profileProblems(p)));
  const excluded = loadExcludedVisits(root);
  problems.push(...excluded.problems, ...excludedVisitProblems(excluded.records));
  // The pitch queue is checked with the site's own rules (packages/pitches/rules.mjs), the ones the sender applies.
  const queue = loadPitchQueue(root);
  problems.push(...queue.problems);
  const rules = join(root, 'packages/pitches/rules.mjs');
  if (queue.records.length && existsSync(rules)) {
    const { validateQueue } = await import(pathToFileURL(rules).href);
    problems.push(...validateQueue(queue.records.map((r, i) => ({ line: i + 1, ...r })), profiles).map(p => `pitches.jsonl ${p}`));
  }
  const ledger = loadJsonl(join(dirOf(root), 'ledger.jsonl'), 'ledger');
  problems.push(...ledger.problems);
  const corrected = correctedLines(ledger.records);
  problems.push(...corrected.problems);
  ledger.records.forEach((e, i) => { if (!corrected.fixed.has(i)) [...eventProblems(e), ...discoveryEvidence(root, e, profiles)].forEach(p => problems.push(`ledger line ${i + 1}: ${p}`)); });
  const ids = new Set(profiles.map(p => p.id));
  ledger.records.forEach((e, i) => { if (!corrected.fixed.has(i) && e.app && e.app !== 'all' && !ids.has(e.app)) problems.push(`ledger line ${i + 1}: unknown app ${e.app}`); });
  const families = loadFamilies();
  problems.push(...familyProblems(families));
  ledger.records.forEach((e, i) => { if (!corrected.fixed.has(i)) logProblems(e, ledger.records.slice(0, i), families).forEach(p => problems.push(`ledger line ${i + 1}: ${p}`)); });
  const metrics = loadJsonl(join(dirOf(root), 'metrics.jsonl'), 'metrics');
  problems.push(...metrics.problems);
  metrics.records.forEach((m, i) => { if (!m.at || !m.app || !m.source) problems.push(`metrics line ${i + 1}: needs at, app and source`); });
  for (const p of profiles) {
    const off = downloadsMismatch(metrics.records, p.id);
    if (off) problems.push(`${p.id}: downloads shows ${off.shown} but its unique days add up to ${off.unique}; run pull --recount --write on the Mac`);
  }
  if (problems.length) { console.error(problems.join('\n')); process.exit(1); }
  console.log(`ok: ${profiles.length} apps, ${ledger.records.length} events, ${metrics.records.length} snapshots, ${queue.records.length} pitch queue lines`);
}

// latest merges an app's newest value of every metric, newest snapshot winning.
export function latest(metrics, app) {
  const merged = {};
  for (const m of metrics.filter(x => x.app === app)) Object.assign(merged, m.values);
  return merged;
}

function summary(profiles, events, metrics, registry) {
  return profiles.map(p => {
    const states = p.backlog.map(i => ({ ...i, ...itemState(i, events, p.id, Date.now(), episodesFor(registry, p)) }));
    const count = s => states.filter(i => i.state === s).length;
    return { id: p.id, name: p.name, stage: p.stage, numbers: latest(metrics, p.id), done: count('done') + count('resting'), open: count('open'), parked: count('parked'), states };
  });
}

function cmdStatus(root, args) {
  const events = loadEvents(root);
  for (const app of summary(loadProfiles(root), events, loadMetrics(root), loadRegistry(args))) {
    console.log(`${app.name} (${app.stage}): ${app.done} done, ${app.open} open, ${app.parked} parked`);
    console.log('  numbers: ' + (JSON.stringify(app.numbers) === '{}' ? 'none yet' : JSON.stringify(app.numbers)));
  }
  const last = events[events.length - 1];
  console.log('last event: ' + (last ? `${last.ts} ${last.run_id} ${last.event} ${last.status}` : 'none'));
}

function cmdNext(root, args) {
  if (args.pass !== undefined && !PASSES.includes(args.pass)) throw new Error(`--pass must be one of ${PASSES.join(', ')}`);
  const pass = args.runner === 'cloud' ? args.pass || cloudPass() : 'full';
  const items = rank(loadProfiles(root), loadEvents(root), { runner: args.runner, registry: loadRegistry(args), pass, run_id: args.run, storeApps: loadStoreApps(root) }).slice(0, Number(args.limit) || Infinity);
  if (args.json) return console.log(JSON.stringify(items, null, 2));
  if (args.runner === 'cloud') console.log(`pass: ${pass} (Pacific hour ${pacificHour()}; run id mkt-cloud-${pass === 'full' ? '' : pass + '-'}<UTC timestamp>)`);
  items.forEach(i => console.log(`${String(i.score).padStart(6)}  ${i.app}/${i.id} [${i.runner}, ${i.channel}]  ${i.title}`));
  if (!items.length) console.log('Nothing open for this runner: add ideas to a profile\'s backlog.');
}

function cmdLog(root, file, args) {
  const text = file ? readFileSync(file, 'utf8') : readFileSync(0, 'utf8');
  const event = appendEvent(root, JSON.parse(text), { registry: loadRegistry(args) });
  console.log(`logged ${event.event} ${event.status} ${event.item || ''}`.trim());
}

async function cmdPublic(root, args) {
  const profiles = loadProfiles(root);
  const out = [];
  for (const p of profiles.filter(x => x.appStoreId)) {
    const res = await fetch(`https://itunes.apple.com/lookup?id=${p.appStoreId}&country=us&t=${Date.now()}`);
    if (!res.ok) throw new Error(`Apple's lookup returned ${res.status} for ${p.id}`);
    const hit = (await res.json()).results[0];
    const values = hit
      ? { live: true, version: hit.version, price: hit.price, ratingCount: hit.userRatingCount || 0, rating: hit.averageUserRating || 0, storeName: hit.trackName }
      : { live: false };
    out.push({ at: new Date().toISOString(), app: p.id, source: 'itunes-lookup', values });
    if (args.write && hit && p.stage === 'prelaunch') {
      p.stage = 'live';
      writeFileSync(join(dirOf(root), 'apps', `${p.id}.json`), JSON.stringify(p, null, 2) + '\n');
    }
  }
  if (args.write) out.forEach(m => appendFileSync(join(dirOf(root), 'metrics.jsonl'), JSON.stringify(m) + '\n'));
  console.log(JSON.stringify(out, null, 1));
}

// youtubeSnapshots turns `shorts.mjs views` into one metrics line per app with a profile. Views count public Shorts
// only, so a pulled or superseded Short never adds to an app's total.
export function youtubeSnapshots(registry, profiles, at = new Date().toISOString()) {
  return views(registry, { profiles }).filter(v => v.marketingId)
    .map(v => ({ at, app: v.marketingId, source: 'youtube', values: { shortsViews: v.shortsViews, publicShorts: v.publicShorts, scheduledShorts: v.scheduledShorts } }));
}

function cmdYoutube(root, args) {
  const registry = loadRegistry(args);
  if (!registry) throw new Error('No app-shorts registry on this machine (pass --registry PATH)');
  const lines = youtubeSnapshots(registry, loadProfiles(root));
  if (args.write) lines.forEach(m => appendFileSync(join(dirOf(root), 'metrics.jsonl'), JSON.stringify(m) + '\n'));
  console.log(JSON.stringify(lines, null, 1));
}

// ---- business site visits and leads (youtube-growth judges a business's Shorts on them) ----

export const SITE_METRICS = '/Volumes/ssd/projects/app-shorts/site-metrics.jsonl';
// SITE_VISITS_SQL is the Vegas Microworks aggregate, read with the Neon connector's run_sql on project
// lucky-hat-15341181: visits per Pacific day from site_visits, and form leads per Pacific day from interest (row 1
// is a deploy test). Counts only; no name, contact or path leaves the database.
// Days before the counter's first row are left out: no row there means "not counted", never zero visits.
export const SITE_VISITS_SQL = `with t as (select (now() at time zone 'America/Los_Angeles')::date as today),
d as (select g::date as day from t, generate_series(greatest(t.today - 13, coalesce((select min(day) from site_visits), t.today)),
  t.today, interval '1 day') as g)
select to_char(d.day, 'YYYY-MM-DD') as day,
  (select count(*) from site_visits v where v.day = d.day)::int as visits,
  (select count(*) from interest i where i.id > 1 and (i.created_at at time zone 'America/Los_Angeles')::date = d.day)::int as leads
from d order by 1`;

// siteVisitsRow turns the query's rows into one `site-visits` metrics row ({ app, source, at, days: { date: { visits,
// leads } } }), the shape youtube-growth's evaluate.mjs reads; the newest row wins each day, so today's partial count
// is corrected by tomorrow's run.
export function siteVisitsRow(app, rows, at = new Date().toISOString()) {
  const list = Array.isArray(rows) ? rows : rows?.rows;
  if (!Array.isArray(list) || !list.length) throw new Error('site-visits needs the query rows: a JSON array of { day, visits, leads }');
  const days = {};
  for (const r of list) {
    const visits = Number(r.visits), leads = Number(r.leads);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(r.day)) || !Number.isInteger(visits) || visits < 0 || !Number.isInteger(leads) || leads < 0) throw new Error(`site-visits: bad row ${JSON.stringify(r)}`);
    days[r.day] = { visits, leads };
  }
  return { at, app, source: 'site-visits', days };
}

function cmdSiteVisits(args) {
  if (args.sql) return console.log(SITE_VISITS_SQL);
  if (!args.rows || args.rows === true) throw new Error('Usage: marketing.mjs site-visits --sql | --rows FILE [--app vegas-microworks] [--out PATH] [--write]');
  const row = siteVisitsRow(typeof args.app === 'string' ? args.app : 'vegas-microworks', JSON.parse(readFileSync(args.rows === '-' ? 0 : args.rows, 'utf8')));
  if (args.write) appendFileSync(typeof args.out === 'string' ? args.out : SITE_METRICS, JSON.stringify(row) + '\n');
  console.log(JSON.stringify(row));
}

// ---- App Store Connect (Mac only: the key never leaves 1Password and this process) ----

function vaultEnv() {
  const raw = readFileSync('/Volumes/ssd/1password-token.md', 'utf8');
  const token = raw.match(/ops_[A-Za-z0-9_-]+/)?.[0];
  if (!token) throw new Error('The documented token file holds no service-account token');
  return { ...process.env, OP_SERVICE_ACCOUNT_TOKEN: token };
}
function opField(ref, field) {
  const got = spawnSync('op', ['read', `${ref.replace(/\/$/, '')}/${field}`], { env: vaultEnv(), encoding: 'utf8' });
  if (got.status !== 0) throw new Error(`op read failed for ${ref}/${field}`);
  return got.stdout.trim();
}
function ascToken(ref) {
  const body = opField(ref, 'credential').replace(/-----(BEGIN|END) PRIVATE KEY-----/g, '').replace(/\s+/g, '');
  const pem = `-----BEGIN PRIVATE KEY-----\n${body.match(/.{1,64}/g).join('\n')}\n-----END PRIVATE KEY-----\n`;
  const b64 = value => Buffer.from(JSON.stringify(value)).toString('base64url');
  const now = Math.floor(Date.now() / 1000);
  const head = b64({ alg: 'ES256', kid: opField(ref, 'key id'), typ: 'JWT' });
  const claims = b64({ iss: opField(ref, 'issuer id'), iat: now, exp: now + 1100, aud: 'appstoreconnect-v1' });
  const signature = sign('sha256', Buffer.from(`${head}.${claims}`), { key: createPrivateKey(pem), dsaEncoding: 'ieee-p1363' }).toString('base64url');
  return `${head}.${claims}.${signature}`;
}
function ascClient(ref) {
  const token = ascToken(ref);
  return async (path, method = 'GET', body) => {
    const res = await fetch(`https://api.appstoreconnect.apple.com${path}`, {
      method, headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined
    });
    const text = await res.text();
    if (!res.ok) { const err = new Error(`${method} ${path.split('?')[0]} returned ${res.status}: ${text.slice(0, 300)}`); err.status = res.status; throw err; }
    return text ? JSON.parse(text) : {};
  };
}

// analyticsRequest finds the app's ongoing report request, creating it the first time. Apple starts producing reports
// a day or two after the request exists, and only for the days after it.
async function analyticsRequest(api, appId) {
  const existing = (await api(`/v1/apps/${appId}/analyticsReportRequests?limit=20`)).data || [];
  const ongoing = existing.find(r => r.attributes.accessType === 'ONGOING' && !r.attributes.stoppedDueToInactivity);
  if (ongoing) return { id: ongoing.id, created: false };
  const made = await api('/v1/analyticsReportRequests', 'POST', { data: { type: 'analyticsReportRequests', attributes: { accessType: 'ONGOING' }, relationships: { app: { data: { type: 'apps', id: appId } } } } });
  return { id: made.data.id, created: true };
}

// processedThrough is the newest report instance already stored for an app and report. Instances are compared by their
// own processing date, never by the days inside them. Lines written before this field fall back to their throughDay.
export function processedThrough(metrics, app, source = 'asc-analytics') {
  return metrics.filter(m => m.app === app && m.source === source).map(m => m.processedThrough ?? m.throughDay).filter(Boolean).sort().pop();
}

// reportInstances downloads a report's daily instances processed after `processedAfter` (every instance Apple still
// holds when it is undefined), each read into days. `none` says why there is nothing.
async function reportInstances(api, requestId, spec, processedAfter) {
  const reports = (await api(`/v1/analyticsReportRequests/${requestId}/reports?filter[name]=${encodeURIComponent(spec.name)}&limit=5`)).data || [];
  if (!reports.length) return { instances: [], none: 'not offered for this app yet' };
  const all = [];
  let next = `/v1/analyticsReports/${reports[0].id}/instances?filter[granularity]=DAILY&limit=200`;
  while (next) {
    const page = await api(next);
    all.push(...(page.data || []));
    next = page.links?.next ? page.links.next.replace('https://api.appstoreconnect.apple.com', '') : null;
  }
  if (!all.length) return { instances: [], none: spec.name.endsWith('Detailed') ? 'no instances (a new request, or Apple withholds Detailed rows under its privacy threshold)' : 'no instances yet' };
  const fresh = all.filter(i => !processedAfter || i.attributes.processingDate > processedAfter);
  const instances = [];
  for (const instance of fresh) {
    const segments = (await api(`/v1/analyticsReportInstances/${instance.id}/segments?limit=50`)).data || [];
    for (const segment of segments) {
      const res = await fetch(segment.attributes.url);
      if (!res.ok) throw new Error(`${spec.name} segment download returned ${res.status}`);
      instances.push({ processingDate: instance.attributes.processingDate, days: spec.read(gunzipSync(Buffer.from(await res.arrayBuffer())).toString('utf8')).days });
    }
    if (!segments.length) instances.push({ processingDate: instance.attributes.processingDate, days: {} });
  }
  return { instances, none: fresh.length ? null : 'no new instance since the last pull' };
}

// lifetimeDownloads adds up an app's first-time downloads since launch (the owner's goal of 2026-11-18 counts
// "Lifetime, all apps": 1,000 across Ouro and astrojams). `daily` and `monthly` are the days of Apple's one-time
// historical snapshot at each granularity ({ date: { first } }), and `ongoing` the days the daily pulls hold. A day is
// counted once: the snapshot's daily value, or the ongoing value for a day the snapshot lacks. A month counts from the
// monthly rows only where no day of it is known; the month the daily days begin in counts for what the days miss.
export function lifetimeDownloads(daily = {}, monthly = {}, ongoing = {}) {
  const days = { ...ongoing, ...daily };
  const dates = Object.keys(days).sort();
  const dayTotal = dates.reduce((n, d) => n + (days[d].first || 0), 0);
  const byMonth = {};
  for (const d of dates) byMonth[d.slice(0, 7)] = (byMonth[d.slice(0, 7)] || 0) + (days[d].first || 0);
  const firstMonth = dates.length ? dates[0].slice(0, 7) : null;
  let monthTotal = 0, monthsCounted = 0;
  const monthSums = {};
  for (const [date, row] of Object.entries(monthly)) monthSums[date.slice(0, 7)] = (monthSums[date.slice(0, 7)] || 0) + (row.first || 0);
  for (const [month, n] of Object.entries(monthSums)) {
    if (firstMonth === null || month < firstMonth) { monthTotal += n; monthsCounted++; }
    else if (month === firstMonth && n > byMonth[month]) { monthTotal += n - byMonth[month]; monthsCounted++; }
  }
  const months = Object.keys(monthSums).sort();
  const from = [months[0] && (firstMonth === null || months[0] < firstMonth) ? months[0] : null, dates[0]].filter(Boolean).sort()[0] || null;
  return { downloads: dayTotal + monthTotal, from, through: dates[dates.length - 1] || months[months.length - 1] || null, days: dates.length, monthsBeforeDays: monthsCounted };
}

// snapshotDays reads every instance of one snapshot report (App Downloads Standard unless `spec` names another) at one
// granularity into days.
async function snapshotDays(api, requestId, granularity, spec = REPORTS[0]) {
  const reports = (await api(`/v1/analyticsReportRequests/${requestId}/reports?filter[name]=${encodeURIComponent(spec.name)}&limit=5`)).data || [];
  if (!reports.length) return null;
  const instances = [];
  let next = `/v1/analyticsReports/${reports[0].id}/instances?filter[granularity]=${granularity}&limit=200`;
  while (next) {
    const page = await api(next);
    instances.push(...(page.data || []));
    next = page.links?.next ? page.links.next.replace('https://api.appstoreconnect.apple.com', '') : null;
  }
  if (!instances.length) return null;
  const read = [];
  for (const instance of instances) {
    const segments = (await api(`/v1/analyticsReportInstances/${instance.id}/segments?limit=50`)).data || [];
    for (const segment of segments) {
      const res = await fetch(segment.attributes.url);
      if (!res.ok) throw new Error(`snapshot segment download returned ${res.status}`);
      read.push({ processingDate: instance.attributes.processingDate, days: spec.read(gunzipSync(Buffer.from(await res.arrayBuffer())).toString('utf8')).days });
    }
  }
  return newestPerDay(read);
}

// historySummary turns an app's whole history (Apple's one-time snapshot, daily where it has days and monthly before,
// plus the daily pulls) into one row per month: first-time downloads, by source type and by territory, and the store
// page's impressions and page views where the discovery report has that month. It answers "where did this app's
// downloads come from" for any app, so a lesson from one app (Füd, 278 of the first 343) can be checked on the others.
// Apple's Standard reports carry no search terms and no named referrer; the report says so instead of guessing.
export function historySummary(days = {}, monthly = {}, discovery = {}) {
  const months = {};
  const row = m => (months[m] ||= { month: m, first: 0, sources: {}, territories: {}, impressions: 0, pageViews: 0, daily: false, monthly: false });
  for (const [date, d] of Object.entries(days)) {
    const r = row(date.slice(0, 7));
    r.daily = true;
    r.first += d.first || 0;
    for (const [k, n] of Object.entries(d.sources || {})) bump(r.sources, k, n);
    for (const [k, n] of Object.entries(d.territories || {})) bump(r.territories, k, n);
  }
  for (const [date, d] of Object.entries(monthly)) {
    const r = row(date.slice(0, 7));
    if (r.daily) continue;
    r.monthly = true;
    r.first += d.first || 0;
    for (const [k, n] of Object.entries(d.sources || {})) bump(r.sources, k, n);
    for (const [k, n] of Object.entries(d.territories || {})) bump(r.territories, k, n);
  }
  for (const [date, d] of Object.entries(discovery)) {
    const r = row(date.slice(0, 7));
    r.impressions += d.impressions || 0;
    r.pageViews += d.pageViews || 0;
  }
  const rows = Object.values(months).sort((a, b) => a.month.localeCompare(b.month));
  const total = { first: 0, sources: {}, territories: {}, impressions: 0, pageViews: 0 };
  for (const r of rows) {
    total.first += r.first; total.impressions += r.impressions; total.pageViews += r.pageViews;
    for (const [k, n] of Object.entries(r.sources)) bump(total.sources, k, n);
    for (const [k, n] of Object.entries(r.territories)) bump(total.territories, k, n);
  }
  return { months: rows, total };
}

const topOf = (counts, n = 5) => Object.entries(counts).sort((a, b) => b[1] - a[1]).slice(0, n).map(([k, v]) => `${k} ${v}`).join(', ') || 'none named';

// cmdHistory prints historySummary for each live app (or --app), read-only; --write appends one `asc-history` line per
// app (the totals and months, no keys) so cloud runs can read it.
async function cmdHistory(root, args) {
  const profiles = loadProfiles(root).filter(p => p.appStoreId && p.ascVault && p.stage === 'live' && (!args.app || p.id === args.app));
  const metrics = loadMetrics(root);
  for (const p of profiles) {
    const api = ascClient(p.ascVault);
    const requests = (await api(`/v1/apps/${p.appStoreId}/analyticsReportRequests?limit=20`)).data || [];
    const snapshot = requests.find(r => r.attributes.accessType === 'ONE_TIME_SNAPSHOT');
    const discoverySpec = REPORTS.find(r => r.source === 'asc-discovery');
    const daily = snapshot ? (await snapshotDays(api, snapshot.id, 'DAILY')) || {} : {};
    const monthly = snapshot ? (await snapshotDays(api, snapshot.id, 'MONTHLY')) || {} : {};
    const discDaily = snapshot ? (await snapshotDays(api, snapshot.id, 'DAILY', discoverySpec)) || {} : {};
    const discMonthly = snapshot ? (await snapshotDays(api, snapshot.id, 'MONTHLY', discoverySpec)) || {} : {};
    const discovery = { ...discMonthly, ...mergedDays(metrics, p.id, 'asc-discovery'), ...discDaily };
    for (const d of Object.keys(discMonthly)) if (Object.keys(discovery).some(k => k !== d && k.slice(0, 7) === d.slice(0, 7))) delete discovery[d];
    const h = historySummary({ ...mergedDays(metrics, p.id), ...snapshotHistory(metrics, p.id, daily) }, monthly, discovery);
    console.log(`${p.id}: ${h.total.first} first-time downloads in Apple's history${snapshot ? '' : ' (no snapshot request yet: run lifetime first)'}`);
    console.log(`  by source: ${topOf(h.total.sources, 8)}`);
    console.log(`  by territory: ${topOf(h.total.territories, 10)}`);
    console.log(`  store page: ${h.total.impressions} impressions, ${h.total.pageViews} page views where reported`);
    for (const m of h.months) console.log(`  ${m.month}${m.monthly ? ' (monthly rows)' : ''}: ${m.first} first${m.impressions ? `, ${m.impressions} impressions, ${m.pageViews} page views` : ''}; ${topOf(m.sources, 4)}; ${topOf(m.territories, 4)}`);
    console.log('  a month not listed had no rows in Apple\'s reports; not in these reports: search terms, and referrers under Apple\'s privacy threshold (Detailed rows withheld)');
    if (args.write) appendFileSync(join(dirOf(root), 'metrics.jsonl'), JSON.stringify({ at: new Date().toISOString(), app: p.id, source: 'asc-history', values: { historyDownloads: h.total.first, historySources: h.total.sources, historyTerritories: h.total.territories }, months: h.months.map(({ month, first, sources, territories, impressions, pageViews }) => ({ month, first, sources, territories, impressions, pageViews })) }) + '\n');
  }
}

// cmdLifetime: lifetime first-time downloads per live app and in all, from Apple's one-time historical snapshot (made
// on first use; Apple takes a day or two to produce it) plus the days the daily pulls hold. Never fails a run over a
// snapshot that is not ready: it says so and counts what the daily pulls have.
async function cmdLifetime(root, args) {
  const profiles = loadProfiles(root).filter(p => p.appStoreId && p.ascVault && p.stage === 'live');
  const metrics = loadMetrics(root);
  let total = 0, waiting = 0;
  for (const p of profiles) {
    const api = ascClient(p.ascVault);
    const requests = (await api(`/v1/apps/${p.appStoreId}/analyticsReportRequests?limit=20`)).data || [];
    let snapshot = requests.find(r => r.attributes.accessType === 'ONE_TIME_SNAPSHOT');
    if (!snapshot) snapshot = (await api('/v1/analyticsReportRequests', 'POST', { data: { type: 'analyticsReportRequests', attributes: { accessType: 'ONE_TIME_SNAPSHOT' }, relationships: { app: { data: { type: 'apps', id: p.appStoreId } } } } })).data;
    const daily = await snapshotDays(api, snapshot.id, 'DAILY'), monthly = await snapshotDays(api, snapshot.id, 'MONTHLY');
    const history = snapshotHistory(metrics, p.id, daily), saved = !daily && !monthly && Object.keys(history).length > 0;
    const ready = Boolean(daily || monthly || saved);
    if (!ready) waiting++;
    const life = lifetimeDownloads(history, monthly || {}, mergedDays(metrics, p.id));
    total += life.downloads;
    const values = { lifetimeDownloads: life.downloads, lifetimeFrom: life.from, lifetimeThrough: life.through, lifetimeSnapshot: ready };
    console.log(`${p.id}: ${life.downloads} first-time downloads${life.from ? ` from ${life.from} to ${life.through}` : ''}${ready ? ` (${saved ? 'saved snapshot' : 'snapshot'}: ${life.days} days${life.monthsBeforeDays ? `, ${life.monthsBeforeDays} earlier months` : ''})` : ' (snapshot not ready: only the days the daily pulls hold)'}`);
    if (args.write) appendFileSync(join(dirOf(root), 'metrics.jsonl'), JSON.stringify({ at: new Date().toISOString(), app: p.id, source: 'asc-lifetime', values }) + '\n');
    // The snapshot's days, stored once, let youtube-growth judge Shorts that went public before the daily pulls began
    // (a day the snapshot covers but does not list had no downloads). Written again only when it adds days.
    const stored = metrics.filter(m => m.app === p.id && m.source === 'asc-snapshot').flatMap(m => Object.keys(m.days || {}));
    if (args.write && daily && Object.keys(daily).some(d => !stored.includes(d)))
      appendFileSync(join(dirOf(root), 'metrics.jsonl'), JSON.stringify({ at: new Date().toISOString(), app: p.id, source: 'asc-snapshot', throughDay: Object.keys(daily).sort().pop(), days: daily }) + '\n');
  }
  console.log(`Lifetime first-time downloads, all live apps: ${total} of the goal of 1,000${waiting ? ` (${waiting} of ${profiles.length} apps still wait for Apple's historical snapshot, so this is a floor)` : ''}`);
}

async function cmdPull(root, args) {
  const profiles = loadProfiles(root).filter(p => p.appStoreId && p.ascVault && p.stage === 'live');
  const metrics = loadMetrics(root);
  for (const p of profiles) {
    const api = ascClient(p.ascVault);
    const request = await analyticsRequest(api, p.appStoreId);
    if (request.created) console.log(`${p.id}: analytics report request created; Apple's first reports take a day or two`);
    for (const spec of REPORTS) {
      const before = reportValues(spec.source, mergedDays(metrics, p.id, spec.source));
      const { instances, none } = await reportInstances(api, request.id, spec, args.recount ? undefined : processedThrough(metrics, p.id, spec.source));
      if (!instances.length) { console.log(`${p.id}: ${spec.name}: ${none}`); continue; }
      const days = newestPerDay(instances);
      const line = { at: new Date().toISOString(), app: p.id, source: spec.source, report: spec.name, throughDay: Object.keys(days).sort().pop(),
        processedThrough: instances.map(i => i.processingDate).sort().pop(), days };
      if (args.recount) line.recount = true;
      line.values = reportValues(spec.source, mergedDays([...metrics, line], p.id, spec.source));
      if (spec.source === 'asc-analytics') line.values.downloadsAdded = line.values.downloads - (before.downloads || 0);
      metrics.push(line);
      if (args.write) appendFileSync(join(dirOf(root), 'metrics.jsonl'), JSON.stringify(line) + '\n');
      console.log(JSON.stringify({ app: p.id, report: spec.name, throughDay: line.throughDay, ...line.values }));
    }
  }
}

// promoVersions picks the versions whose promotional text matters: the one on sale (the newest ready for distribution;
// Apple reports replaced versions in the same state, and on 2026-11-20 a promo call rewrote four of Füd's old ones) and
// any version on its way.
export function promoVersions(versions) {
  const stateOf = v => v.attributes.appVersionState || v.attributes.appStoreState;
  const onSale = versions.filter(v => stateOf(v) === 'READY_FOR_DISTRIBUTION')
    .sort((a, b) => String(b.attributes.createdDate || '').localeCompare(String(a.attributes.createdDate || '')))[0];
  return versions.filter(v => PROMO_STATES.includes(stateOf(v)) && (stateOf(v) !== 'READY_FOR_DISTRIBUTION' || v === onSale));
}

// promoLocalization picks the listing language to change. It never falls back to English: a typo must not overwrite it.
export function promoLocalization(localizations, locale = 'en-US') {
  const found = localizations.find(l => l.attributes.locale === locale);
  if (!found) throw new Error(`no ${locale} localization`);
  return found;
}

// cmdPromo changes promotional text on the live version and on any version on its way, which would otherwise bring its
// own older text with it when it ships. Apple allows this at any time, without review. A version Apple refuses is
// reported, not fatal, so long as the live one took the change.
async function cmdPromo(root, args) {
  const p = loadProfiles(root).find(x => x.id === args.app);
  if (!p) throw new Error(`Unknown app ${args.app}`);
  if (!args.text || args.text.length > 170) throw new Error('Promotional text must be 1 to 170 characters');
  if (args.locale === true) throw new Error('Name the listing language, such as --locale th');
  const locale = args.locale || 'en-US';
  if (!args.confirm) return console.log(`Would set ${p.id} (${locale}): ${args.text}\nAdd --confirm to write it.`);
  const api = ascClient(p.ascVault);
  const versions = promoVersions((await api(`/v1/apps/${p.appStoreId}/appStoreVersions?filter[platform]=IOS&limit=5`)).data || []);
  const results = [];
  for (const version of versions) {
    const row = { version: version.attributes.versionString, state: version.attributes.appVersionState || version.attributes.appStoreState };
    try {
      const locs = (await api(`/v1/appStoreVersions/${version.id}/appStoreVersionLocalizations?limit=50`)).data || [];
      const loc = promoLocalization(locs, locale);
      row.before = loc.attributes.promotionalText;
      await api(`/v1/appStoreVersionLocalizations/${loc.id}`, 'PATCH', { data: { type: 'appStoreVersionLocalizations', id: loc.id, attributes: { promotionalText: args.text } } });
      row.after = (await api(`/v1/appStoreVersionLocalizations/${loc.id}`)).data.attributes.promotionalText;
      row.ok = row.after === args.text;
    } catch (error) { row.ok = false; row.error = error.message.slice(0, 200); }
    results.push(row);
  }
  console.log(JSON.stringify({ app: p.id, locale, results }, null, 1));
  if (!results.some(r => r.ok && r.state === 'READY_FOR_DISTRIBUTION')) process.exit(1);
}

// ---- learn: every channel is judged on downloads (SKILL.md, Learn) ----

const dateOf = ms => new Date(ms).toISOString().slice(0, 10);
const plusDays = (date, n) => dateOf(Date.parse(`${date}T00:00:00Z`) + n * DAY);
const SHORT_HOURS = 72;      // a Short is read on the 72 hours after it goes public
const BURST_DAYS = 7;        // Shorts for one app inside each other's 72 hours are one result, at most a week long
const BASELINE_DAYS = 7;     // against the 7 days before
const GUIDE_MATURE_DAYS = 56; // guides are judged from 8 weeks after the app's first one, in 4-week blocks
const GUIDE_BLOCK_DAYS = 28;
const STORE_DAYS = 7;        // a store text change: the 7 days after it against the 7 before

// lifted is the download effect test every channel shares: at least 2 more downloads than expected, and at least
// half again as many.
export const lifted = (after, expected) => after - expected >= Math.max(2, expected / 2);

// searchBrowse is a day's first-time downloads from App Store search and browse. Days stored before per-day sources
// existed only have a total; those count in full and the result says so.
function searchBrowse(day) {
  if (!day) return { n: 0, whole: false };
  if (!day.sources) return { n: day.first || 0, whole: Boolean(day.first) };
  return { n: (day.sources['App Store search'] || 0) + (day.sources['App Store browse'] || 0), whole: false };
}
function span(days, from, to, pick) {
  let n = 0, whole = false, count = 0;
  for (let d = from; d < to; d = plusDays(d, 1)) { const got = pick(days[d]); n += got.n; whole ||= got.whole; count += 1; }
  return { n, whole, count };
}
const referrals = (refDays, from, to, test) => {
  let n = 0;
  for (const [date, day] of Object.entries(refDays || {})) if (date >= from && date < to) for (const [k, v] of Object.entries(day.referrers || {})) if (test(k)) n += v;
  return n;
};
const round1 = n => Math.round(n * 10) / 10;

// shortsResults reads each Short (or burst of Shorts) on the app's search and browse first-time downloads in the 72
// hours after it went public against the 7 days before. A YouTube referrer download in the window is an effect too.
export function shortsResults(episodes, days, refDays = {}, now = Date.now()) {
  const dates = Object.keys(days).sort();
  if (!dates.length) return [];
  const first = dates[0], through = dates[dates.length - 1];
  const shown = episodes.map(e => {
    const at = Date.parse(e.postedAt || e.publishAt || '');
    const gone = e.pulledAt ? Date.parse(e.pulledAt) : now;
    return Number.isNaN(at) || at > Math.min(gone, now) ? null : { id: e.id, at };
  }).filter(Boolean).sort((a, b) => a.at - b.at);
  const bursts = [];
  for (const short of shown) {
    const open = bursts[bursts.length - 1];
    if (open && short.at < open.lastAt + SHORT_HOURS * 3600000 && short.at < open.startAt + BURST_DAYS * DAY) { open.ids.push(short.id); open.lastAt = short.at; }
    else bursts.push({ ids: [short.id], startAt: short.at, lastAt: short.at });
  }
  return bursts.map(b => {
    const start = dateOf(b.startAt), end = plusDays(dateOf(b.lastAt), SHORT_HOURS / 24);
    const base = span(days, start > first ? (plusDays(start, -BASELINE_DAYS) > first ? plusDays(start, -BASELINE_DAYS) : first) : start, start, searchBrowse);
    const result = { shorts: b.ids, start, end, mature: through >= plusDays(end, -1) };
    if (base.count < 3) return { ...result, judged: false, why: 'fewer than 3 days of downloads before it' };
    if (!result.mature) return { ...result, judged: false, why: `its window closes ${end}; data runs to ${through}` };
    const after = span(days, start, end, searchBrowse);
    const expected = base.n / base.count * after.count;
    const youtube = referrals(refDays, start, end, k => /youtube/i.test(k));
    return { ...result, judged: true, after: after.n, expected: round1(expected), youtube, effect: youtube > 0 || lifted(after.n, expected),
      basis: after.whole || base.whole ? 'some days count all first-time downloads (no per-day sources stored)' : 'App Store search and browse' };
  });
}

// guideResults reads guides and site pages on web-referrer first-time downloads, in 4-week blocks from 8 weeks after
// the app's first guide. Any web-referrer download in a block is an effect.
export function guideResults(firstGuide, days, refDays = {}) {
  const dates = Object.keys(days).sort();
  if (!firstGuide || !dates.length) return [];
  const through = dates[dates.length - 1], out = [];
  for (let start = plusDays(firstGuide.slice(0, 10), GUIDE_MATURE_DAYS); plusDays(start, GUIDE_BLOCK_DAYS - 1) <= through; start = plusDays(start, GUIDE_BLOCK_DAYS)) {
    const end = plusDays(start, GUIDE_BLOCK_DAYS);
    const web = span(days, start, end, d => ({ n: d?.sources?.['Web referrer'] || 0, whole: false })).n;
    const named = referrals(refDays, start, end, k => k.startsWith('Web referrer'));
    out.push({ start, end, judged: true, web: Math.max(web, named), effect: Math.max(web, named) > 0 });
  }
  return out;
}

// storeResults reads each store text change (an `ok` action with `changed`) on the app's search and browse
// first-time downloads in the 7 days after it against the 7 before, with impressions and page views for context.
export function storeResults(changes, days, discovery = {}) {
  const all = [...Object.keys(days), ...Object.keys(discovery)].sort();
  const through = all[all.length - 1];
  return changes.map(c => {
    const at = c.ts.slice(0, 10), start = plusDays(at, 1), end = plusDays(start, STORE_DAYS);
    const result = { item: c.item, changed: c.changed, at, mature: Boolean(through) && through >= plusDays(end, -1) };
    if (!result.mature) return { ...result, judged: false, why: `its window closes ${end}` };
    const sum = (from, to) => ({
      downloads: span(days, from, to, searchBrowse).n,
      impressions: span(discovery, from, to, d => ({ n: d?.impressions || 0 })).n,
      pageViews: span(discovery, from, to, d => ({ n: d?.pageViews || 0 })).n
    });
    const before = sum(plusDays(at, -STORE_DAYS), at), after = sum(start, end);
    return { ...result, judged: true, before, after, effect: lifted(after.downloads, before.downloads) };
  });
}

// killVerdict: three mature results in a row with no download effect stop the work (James's rule as the skill applies
// it, 2026-11-12: the effort moves to what brings downloads).
export function killVerdict(results) {
  const judged = results.filter(r => r.judged);
  const lastThree = judged.slice(-3);
  const label = r => r.web !== undefined ? `${r.start}: ${r.web} web-referrer downloads`
    : r.before ? `${r.at}: ${r.after.downloads} search+browse downloads vs ${r.before.downloads} the week before`
    : `${r.start}: ${r.after} search+browse downloads vs ${r.expected} expected`;
  if (lastThree.length === 3 && lastThree.every(r => !r.effect)) return { verdict: 'stop', evidence: lastThree.map(label).join('; ') };
  return { verdict: judged.some(r => r.effect) ? 'working' : 'keep', judged: judged.length };
}

// funnel compares the last 7 days with the 7 before: impressions, product page views and search and browse downloads.
export function funnel(days, discovery = {}) {
  const all = [...Object.keys(days), ...Object.keys(discovery)].sort();
  if (!all.length) return null;
  const end = plusDays(all[all.length - 1], 1);
  const week = (from, to) => ({ impressions: span(discovery, from, to, d => ({ n: d?.impressions || 0 })).n,
    pageViews: span(discovery, from, to, d => ({ n: d?.pageViews || 0 })).n, downloads: span(days, from, to, searchBrowse).n,
    web: span(days, from, to, d => ({ n: d?.sources?.['Web referrer'] || 0 })).n });
  return { through: plusDays(end, -1), last7: week(plusDays(end, -7), end), previous7: week(plusDays(end, -14), plusDays(end, -7)) };
}

// ---- the App Store funnel: which listing stage is weakest (references/channels.md, "The App Store funnel") ----
// Published reference rates, cited in channels.md. Page views count only App Store search and browse, because
// impressions happen only there: a visit from a website, another app or an unknown source has no impression.
export const FUNNEL_REF = {
  tapThrough: { low: 0.06, high: 0.12 },   // impression to page view: Adapty, 6 to 12%
  conversion: { low: 0.086, high: 0.27 },  // page view to first-time download: AppTweak US 2025 8.56%; Adapty 25 to 27%
  installRate: 0.038,                      // impression to download: AppTweak US 2025 3.8%; Adapty 3.6 to 3.8%
  minImpressions: 100,                     // fewer and the 6% floor predicts under 6 page views: too small to judge
  minPageViews: 20,                        // fewer and the 25% average predicts under 5 downloads: too small to judge
  windowDays: 14
};
const STORE_SOURCES = ['App Store search', 'App Store browse'];
const storeViews = d => STORE_SOURCES.reduce((n, s) => n + (d?.pageViewSources?.[s] || 0), 0);
const pct = r => r === null ? 'n/a' : `${round1(r * 100)}%`;

// The next listing change for each weak stage, and when it can be live (changes may overlap; channels.md says how to read them).
export const STAGE_NEXT = {
  impressions: { field: 'keywords', live: 'next version',
    change: 'Keywords: spend all 100 characters on searched terms the name and subtitle do not already carry, leaning to the broadest terms people search that the app truly fits (channels.md, "Where the downloads came from"; also check the category)' },
  'tap-through': { field: 'subtitle', live: 'next version',
    change: 'Subtitle: say the one reason to tap, as search shows it beside the icon and first screenshot (then the first screenshot caption)' },
  conversion: { field: 'promotionalText', live: 'today',
    change: 'Promotional text, live today through `promo`; then the description opening and screenshot order for the next version' }
};

// funnelTotals sums a span of days: impressions, page views (all, and App Store search and browse only) and search
// and browse first-time downloads.
function funnelTotals(days, discovery, from, to) {
  const t = { impressions: 0, pageViews: 0, storePageViews: 0, downloads: 0 };
  for (let d = from; d <= to; d = plusDays(d, 1)) {
    t.impressions += discovery[d]?.impressions || 0;
    t.pageViews += discovery[d]?.pageViews || 0;
    t.storePageViews += storeViews(discovery[d]);
    t.downloads += searchBrowse(days[d]).n;
  }
  return t;
}
const rates = t => ({
  tapThrough: t.impressions ? t.storePageViews / t.impressions : null,
  conversion: t.storePageViews ? t.downloads / t.storePageViews : null,
  installRate: t.impressions ? t.downloads / t.impressions : null
});

// funnelStage reads up to 14 days that both the downloads and the discovery report cover, and names the weakest
// stage. Too few impressions to judge, or every judged stage in range, means reach is what limits.
export function funnelStage(days, discovery, ref = FUNNEL_REF) {
  const v = Object.keys(discovery).sort(), dl = Object.keys(days).sort();
  if (!v.length) return null;
  let from = dl.length ? (dl[0] > v[0] ? dl[0] : v[0]) : v[0];
  const to = dl.length ? (dl[dl.length - 1] < v[v.length - 1] ? dl[dl.length - 1] : v[v.length - 1]) : v[v.length - 1];
  if (from > to) return { from: v[0], to: v[v.length - 1], stage: 'impressions', why: 'the downloads and discovery reports share no day yet', next: STAGE_NEXT.impressions };
  if (plusDays(to, 1 - ref.windowDays) > from) from = plusDays(to, 1 - ref.windowDays);
  const t = funnelTotals(days, discovery, from, to), r = rates(t);
  const judged = { tapThrough: t.impressions >= ref.minImpressions, conversion: t.storePageViews >= ref.minPageViews };
  const out = { from, to, ...t, otherPageViews: t.pageViews - t.storePageViews, ...r, judged };
  let stage, why;
  if (!judged.tapThrough) [stage, why] = ['impressions', `${t.impressions} impressions in ${from} to ${to}: too few to judge tap-through or conversion`];
  else if (r.tapThrough < ref.tapThrough.low) [stage, why] = ['tap-through', `tap-through ${pct(r.tapThrough)} is under the ${pct(ref.tapThrough.low)} floor`];
  else if (judged.conversion && r.conversion < ref.conversion.low) [stage, why] = ['conversion', `conversion ${pct(r.conversion)} is under the ${pct(ref.conversion.low)} floor`];
  else [stage, why] = ['impressions', `tap-through ${pct(r.tapThrough)} is in range and conversion ${judged.conversion ? `${pct(r.conversion)} is in range` : 'is too small to judge'}, so reach limits`];
  return { ...out, stage, why, next: STAGE_NEXT[stage] };
}

// liveDate is when a listing test went live: its own `live` date, or the first public lookup that shows its version.
function liveDate(test, lookups) {
  if (test.live) return test.live.slice(0, 10);
  // version 'next' is whichever version follows the one live when it was prepared (before.listing.version).
  // Without that version nothing can be told apart: on 2026-11-20 fourteen tests queued with no before.listing.version
  // were read as live the day they were queued, because any version at all "followed" an unknown one.
  if (test.version === 'next' && !test.before?.listing?.version) return null;
  const shipped = v => test.version === 'next' ? v && v !== test.before?.listing?.version : v === test.version;
  const seen = lookups.find(m => m.at?.slice(0, 10) >= String(test.prepared).slice(0, 10) && shipped(m.values?.version));
  return seen ? seen.at.slice(0, 10) : null;
}

// STALE_QUEUE_DAYS is how long a merged listing change may wait unsubmitted. The daily app-release run ships one by
// itself (app-release references/daily-review-run.md, "A listing change ships"), so an older one means that run failed.
export const STALE_QUEUE_DAYS = 3;

// listingTestResults reads each listing test in the profile's `listingTests` on its own stage: the 7 days after it
// went live against the 7 before, readable from 8 days after (14 for a fuller read). An effect is the stage's count
// lifting by the shared rule: at least 2 more and half again as many, at a better rate. A test not yet live shows the
// date it was queued, and is `stale` once it has waited more than STALE_QUEUE_DAYS without a `submitted` date.
export function listingTestResults(tests = [], days, discovery, lookups = [], now = Date.now()) {
  const all = [...Object.keys(days), ...Object.keys(discovery)].sort(), through = all[all.length - 1];
  return tests.map(test => {
    const live = liveDate(test, lookups);
    const base = { stage: test.stage, field: test.field, prepared: test.prepared, version: test.version || null, live };
    if (!live) {
      const waited = Math.floor((now - Date.parse(String(test.prepared).slice(0, 10))) / 86400000);
      const stale = !test.submitted && waited > STALE_QUEUE_DAYS;
      const why = test.submitted ? `queued ${String(test.prepared).slice(0, 10)}, submitted ${String(test.submitted).slice(0, 10)}; waiting for App Review`
        : `queued ${String(test.prepared).slice(0, 10)}, not submitted after ${waited} days${stale ? ': STALE, read the app-release daily run evidence for this app and fix what stopped it' : '; the 09:05 app-release run ships it'}`;
      return { ...base, judged: false, waited, stale, why };
    }
    const firstRead = plusDays(live, STORE_DAYS + 1);
    if (!through || through < plusDays(live, STORE_DAYS)) return { ...base, firstRead, judged: false, why: `first read ${firstRead}` };
    const before = funnelTotals(days, discovery, plusDays(live, -STORE_DAYS), plusDays(live, -1));
    const after = funnelTotals(days, discovery, plusDays(live, 1), plusDays(live, STORE_DAYS));
    const [rb, ra] = [rates(before), rates(after)];
    const effect = test.stage === 'impressions' ? lifted(after.impressions, before.impressions)
      : test.stage === 'tap-through' ? lifted(after.storePageViews, before.storePageViews) && ra.tapThrough > (rb.tapThrough || 0)
      : lifted(after.downloads, before.downloads) && ra.conversion > (rb.conversion || 0);
    return { ...base, firstRead, judged: true, before, after, effect };
  });
}

// funnelItem is the backlog item for the weak stage: the next listing change to try, scored first among listing work.
// It comes back daily, because learn re-reads the stage every run and a queued test can wait for its version.
export function funnelItem(f) {
  return { id: `funnel-${f.stage}`, title: `Funnel: lift ${f.stage} (${f.next.field})`, channel: 'app-store', runner: 'mac', impact: 5, effort: 2, repeat_days: 1,
    how: `learn names ${f.stage} the weakest stage (${f.why}, ${f.from} to ${f.to}). ${f.next.change}. Live ${f.next.live}. Ship it even while another test is in flight; record it in listingTests with the before snapshot and name any overlap.` };
}

// rescoreFunnel puts the weak stage's item in the backlog at impact 5 and drops other stages' funnel items to 2.
export function rescoreFunnel(profile, f) {
  const item = funnelItem(f), backlog = (profile.backlog || []).map(b => b.id?.startsWith('funnel-') && b.id !== item.id ? { ...b, impact: 2 } : b);
  const at = backlog.findIndex(b => b.id === item.id);
  if (at >= 0) backlog[at] = { ...backlog[at], ...item }; else backlog.push(item);
  return { ...profile, backlog };
}

export function learnApp(profile, events, metrics, registry, now = Date.now(), pitchQueue = []) {
  const days = mergedDays(metrics, profile.id), refDays = mergedDays(metrics, profile.id, 'asc-downloads-detailed');
  const discovery = mergedDays(metrics, profile.id, 'asc-discovery');
  const mine = events.filter(e => e.event === 'action' && e.app === profile.id && e.status === 'ok');
  const shorts = shortsResults(episodesFor(registry, profile)?.episodes || [], days, refDays, now);
  const guides = guideResults(mine.find(e => e.channel === 'seo')?.ts, days, refDays);
  const changes = storeResults(mine.filter(e => e.channel === 'app-store' && e.changed), days, discovery);
  const byItem = {};
  for (const c of changes) (byItem[c.item] ||= []).push(c);
  const directories = guideResults(mine.find(e => e.channel === 'directories')?.ts, days, refDays);
  const coverage = coverageResults(pitchQueue.filter(r => r.type === 'outcome' && r.kind === 'coverage' && pitchApp(pitchQueue, r.pitch) === profile.id), days);
  const verdicts = { 'youtube-shorts': killVerdict(shorts), seo: killVerdict(guides), directories: killVerdict(directories), pitches: killVerdict(coverage) };
  for (const [item, list] of Object.entries(byItem)) verdicts[item] = killVerdict(list);
  const lookups = metrics.filter(m => m.app === profile.id && m.source === 'itunes-lookup');
  const experiments = (profile.experiments || []).map(x => ({ id: x.id, idea: x.idea, pattern: x.pattern, measure: x.measure, url: x.url, judge: x.judge, ...experimentState(x, now) }));
  return { app: profile.id, stageOf: profile.stage, experiments, options: ownerOptions(profile), funnel: funnel(days, discovery), stage: funnelStage(days, discovery),
    listingTests: listingTestResults(profile.listingTests, days, discovery, lookups, now), referrers: totalsOf(refDays, 'referrers'), shorts, guides, directories, coverage, store: changes, verdicts,
    shortsRead: registry ? 'registry read' : 'no registry on this machine: Shorts not judged' };
}

function cmdLearn(root, args) {
  const profiles = loadProfiles(root).filter(p => !args.app || p.id === args.app);
  const events = loadEvents(root), metrics = loadMetrics(root), registry = loadRegistry(args);
  const queue = loadPitchQueue(root).records;
  const out = profiles.map(p => learnApp(p, events, metrics, registry, Date.now(), queue));
  const approaches = approachResults(queue, latestPitches(metrics));
  for (const r of out) {
    // The weak stage's next listing change goes into the backlog first among listing work.
    const i = profiles.findIndex(x => x.id === r.app);
    if (r.stage && args.write) {
      profiles[i] = rescoreFunnel(profiles[i], r.stage);
      writeFileSync(join(dirOf(root), 'apps', `${r.app}.json`), JSON.stringify(profiles[i], null, 2) + '\n');
    }
    const p = profiles[i];
    for (const [key, v] of Object.entries(r.verdicts)) {
      if (v.verdict !== 'stop' || p.stopped?.[key]) continue;
      r.newStops = [...(r.newStops || []), key];
      if (args.write) {
        p.stopped = { ...(p.stopped || {}), [key]: { since: dateOf(Date.now()), evidence: v.evidence } };
        writeFileSync(join(dirOf(root), 'apps', `${p.id}.json`), JSON.stringify(p, null, 2) + '\n');
      }
    }
  }
  // A pitch approach with 30 sent first emails and no positive reply is retired (references/pitches.md, "Learn").
  for (const a of approaches.filter(x => x.verdict === 'retire')) {
    a.evidence = `${a.sent} first emails sent, ${a.replies} replied, ${a.positive} positive, ${a.optOuts} opted out, ${a.visits} page visits`;
    if (args.write) appendFileSync(join(dirOf(root), 'pitches.jsonl'), JSON.stringify({ type: 'retire', ts: new Date().toISOString(), run_id: args.run || 'learn', approach: a.approach, evidence: a.evidence }) + '\n');
  }
  if (args.json) return console.log(JSON.stringify({ apps: out, approaches }, null, 2));
  for (const a of approaches) {
    console.log(`pitch approach ${a.approach}: ${a.verdict} (${a.sent} sent, ${a.replies} replied, ${a.positive} positive, ${a.optOuts} opted out, ${a.visits} visits)${a.verdict === 'retire' ? (args.write ? ': retired in pitches.jsonl; write a different approach' : ': rerun with --write to retire it') : ''}`);
  }
  for (const r of out) {
    const f = r.funnel;
    console.log(`${r.app}: ${f ? `last 7 days to ${f.through}: ${f.last7.impressions} impressions, ${f.last7.pageViews} page views, ${f.last7.downloads} search+browse downloads, ${f.last7.web} web-referrer (week before: ${f.previous7.impressions}, ${f.previous7.pageViews}, ${f.previous7.downloads}, ${f.previous7.web})` : 'no Apple numbers yet'}`);
    // Where the downloads came from, once a pull has stored territories: the first read of a listing-language change.
    const byDay = mergedDays(metrics, r.app), dated = Object.keys(byDay).filter(d => byDay[d].territories).sort();
    if (dated.length) {
      const share = territoryShare(byDay, dated[0], dated[dated.length - 1]);
      console.log(`  countries ${dated[0]} to ${dated[dated.length - 1]}: ${share.named} first-time downloads, ${share.home} US, ${share.abroad} elsewhere${share.abroad ? ` (${Object.entries(share.byTerritory).slice(0, 8).map(([k, n]) => `${k} ${n}`).join(', ')}${Object.keys(share.byTerritory).length > 8 ? ', ...' : ''})` : ''}`);
    }
    const sv = latestVisits(metrics, r.app);
    console.log(`  site visits ${sv ? `to ${sv.through}: ${sv.values.siteVisits7} in 7 days, ${sv.values.siteVisits28} in 28 (${channelLine(sv.channels) || 'no channel yet'})` : 'not read yet: run visits --write in the measure step'}`);
    const s = r.stage;
    console.log(`  funnel ${s ? `${s.from} to ${s.to}: weakest ${s.stage} (${s.why}); tap-through ${s.judged ? pct(s.tapThrough) : 'n/a'}, conversion ${s.judged?.conversion ? pct(s.conversion) : `${s.judged ? pct(s.conversion) : 'n/a'} (too small to judge)`}; next: ${s.next.change}, live ${s.next.live}` : 'no discovery numbers yet'}`);
    for (const t of r.listingTests) console.log(`  ${t.stale ? 'STALE ' : ''}listing test ${t.stage}/${t.field}${t.version ? ` ${t.version}` : ''} (queued ${String(t.prepared).slice(0, 10)}): ${t.judged ? (t.effect ? 'effect' : 'no effect') : t.why}`);
    for (const [key, v] of Object.entries(r.verdicts)) console.log(`  ${key}: ${v.verdict}${v.evidence ? ` (${v.evidence})` : ` (${v.judged} judged)`}`);
    for (const x of r.experiments) {
      const said = x.state === 'due' ? `DUE since ${x.judge}: judge it on ${x.measure}` : x.state === 'in flight' ? `in flight, judge on ${x.judge} (${x.measure})` : `${x.state} on ${x.last.on}: ${x.last.evidence}`;
      console.log(`  experiment ${x.id} [${x.pattern}] ${said}`);
    }
    // Only live products get work (SKILL.md), so a product out of marketing is never told invent is due.
    if (r.stageOf && r.stageOf !== 'live') console.log(`  experiment: none in flight; stage ${r.stageOf}, so no invent until it is live`);
    else if (!r.experiments.some(x => ['due', 'in flight'].includes(x.state))) console.log('  experiment: none in flight, so invent is due (references/invent.md)');
    for (const o of r.options) console.log(`  owner option ${o.id}: ${o.title} (needs a ${o.needs}; cost ${o.cost}; likely ${o.returns})`);
    if (r.newStops) console.log(`  STOP ${r.newStops.join(', ')}${args.write ? ': written to the profile' : ': rerun with --write to record it in the profile'}`);
  }
}

// ---- pitch emails (references/pitches.md) ----
// The queue is marketing/pitches.jsonl (approaches, pitches, answers, outcomes, retirements), checked by the site's
// own rules. What was sent and what came back lives in the site's database; `pitches --write` keeps a snapshot of it in
// metrics.jsonl (states, reply kinds and visit counts; never text or addresses) for `learn`.

export const PITCHES_URL = 'https://astrojams-apps.vercel.app/api/pitches';
const RETIRE_AFTER = 30;   // first emails in one approach with no positive reply (the owner's kill rule, 2026-11-12)
const COVERAGE_DAYS = 7;   // coverage is read on the 7 days after it against the 7 before

const pitchApp = (queue, id) => queue.find(r => r.type === 'pitch' && r.id === id)?.app;

// latestPitches is the newest snapshot of every pitch, from the `pitches` lines in metrics.jsonl.
export function latestPitches(metrics) {
  const byId = new Map();
  for (const m of metrics.filter(x => x.source === 'pitches')) for (const p of m.pitches || []) byId.set(p.id, p);
  return [...byId.values()];
}

// approachResults judges each approach across every app: first emails sent, pitches with a real reply, positive
// outcomes (a run's `positive` or `coverage` outcome line), opt-outs and visits. 30 sent with none positive retires it.
export function approachResults(queue, snapshot = []) {
  const state = new Map(snapshot.map(p => [p.id, p]));
  const out = new Map();
  const get = id => out.get(id) || out.set(id, { approach: id, sent: 0, replies: 0, positive: 0, optOuts: 0, visits: 0, retired: false }).get(id);
  for (const a of queue.filter(r => r.type === 'approach')) get(a.id);
  const good = new Set(queue.filter(r => r.type === 'outcome' && ['positive', 'coverage'].includes(r.kind)).map(r => r.pitch));
  for (const p of queue.filter(r => r.type === 'pitch')) {
    const a = get(p.approach), s = state.get(p.id);
    if (s?.first?.status === 'sent') a.sent += 1;
    if ((s?.replies || []).some(r => r.kind === 'other')) a.replies += 1;
    if ((s?.replies || []).some(r => r.kind === 'no')) a.optOuts += 1;
    if (good.has(p.id)) a.positive += 1;
    a.visits += s?.visits || 0;
  }
  for (const r of queue.filter(x => x.type === 'retire')) get(r.approach).retired = true;
  return [...out.values()].map(a => ({ ...a, verdict: a.retired ? 'retired' : a.positive ? 'working' : a.sent >= RETIRE_AFTER ? 'retire' : 'keep' }));
}

// coverageResults reads each piece of coverage a pitch earned on the app's downloads: web-referrer first-time
// downloads in the 7 days after it, and search and browse downloads against the 7 days before. Either is an effect.
export function coverageResults(outcomes, days) {
  const dates = Object.keys(days).sort();
  const through = dates[dates.length - 1];
  return outcomes.map(o => {
    const start = (o.at || o.ts).slice(0, 10), end = plusDays(start, COVERAGE_DAYS);
    const result = { pitch: o.pitch, url: o.url, start, end, mature: Boolean(through) && through >= plusDays(end, -1) };
    if (!result.mature) return { ...result, judged: false, why: `its window closes ${end}` };
    const web = span(days, start, end, d => ({ n: d?.sources?.['Web referrer'] || 0 })).n;
    const before = span(days, plusDays(start, -COVERAGE_DAYS), start, searchBrowse).n, after = span(days, start, end, searchBrowse).n;
    return { ...result, judged: true, web, before, after, effect: web > 0 || lifted(after, before) };
  });
}

// pitchSnapshot turns the endpoint's detail into one metrics line per app: counts as values, and each pitch's state.
export function pitchSnapshot(detail, at = new Date().toISOString()) {
  const apps = new Map();
  for (const p of detail.pitches || []) {
    const line = apps.get(p.app) || apps.set(p.app, { at, app: p.app, source: 'pitches', values: { pitchesSent: 0, pitchFollowUps: 0, pitchReplies: 0, pitchOptOuts: 0, pitchVisits: 0 }, pitches: [] }).get(p.app);
    const v = line.values;
    if (p.first?.status === 'sent') v.pitchesSent += 1;
    if (p.followUp?.status === 'sent') v.pitchFollowUps += 1;
    if (p.replies.some(r => r.kind === 'other')) v.pitchReplies += 1;
    if (p.replies.some(r => r.kind === 'no')) v.pitchOptOuts += 1;
    v.pitchVisits += p.visits || 0;
    line.pitches.push({ id: p.id, approach: p.approach, first: p.first && { status: p.first.status, at: p.first.at }, followUp: p.followUp && { status: p.followUp.status, at: p.followUp.at },
      replies: p.replies.map(r => ({ kind: r.kind, at: r.at, answered: r.answered, ...(r.waiting === false ? { waiting: false } : {}) })), visits: p.visits || 0 });
  }
  return [...apps.values()];
}

function githubToken() {
  if (process.env.GH_TOKEN || process.env.GITHUB_TOKEN) return process.env.GH_TOKEN || process.env.GITHUB_TOKEN;
  const got = spawnSync('gh', ['auth', 'token'], { encoding: 'utf8' });
  if (got.status !== 0 || !got.stdout.trim()) throw new Error('pitches needs a GitHub token that can read astrojams1/app-sites: set GH_TOKEN or sign gh in');
  return got.stdout.trim();
}

// queueProof is `Queue <sha256 of marketing/pitches.jsonl at the deployed commit>`, read from this clone. The endpoint
// takes it as proof the caller can read the private repository, so a run needs no GitHub token for its own results.
export const queueProof = bytes => `Queue ${createHash('sha256').update(bytes).digest('hex')}`;
function deployedQueue(root, commit) {
  if (!/^[0-9a-f]{7,40}$/.test(commit || '')) return null;
  const show = () => spawnSync('git', ['-C', root, 'show', `${commit}:marketing/pitches.jsonl`], { maxBuffer: 64 << 20 });
  let got = show();
  if (got.status !== 0) { spawnSync('git', ['-C', root, 'fetch', '-q', 'origin', 'main']); got = show(); }
  return got.status === 0 ? got.stdout : null;
}

// Marketing runs only read: every call carries dry=1. Sending is the Pitches workflow's and the cron's (app-sites).
async function cmdPitches(root, args) {
  const base = args.url || PITCHES_URL;
  const url = `${base}?${args.replies ? 'replies' : 'detail'}=1&dry=1`;
  const open = await fetch(`${base}?dry=1`).then(r => r.json()).catch(() => ({}));
  const queue = deployedQueue(root, open.commit);
  let res = await fetch(url, { headers: { Authorization: queue ? queueProof(queue) : `Bearer ${githubToken()}` } });
  if (res.status === 401 && queue) res = await fetch(url, { headers: { Authorization: `Bearer ${githubToken()}` } });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(`/api/pitches answered ${res.status}: ${body.error || 'no detail'}`);
  if (args.write) for (const line of pitchSnapshot(body)) appendFileSync(join(dirOf(root), 'metrics.jsonl'), JSON.stringify(line) + '\n');
  if (args.json) return console.log(JSON.stringify(body, null, 2));
  console.log(`ready: ${JSON.stringify(body.ready)}${body.paused ? ' (paused)' : ''}; deployed ${String(body.commit || 'unknown').slice(0, 7)}; counts: ${JSON.stringify(body.counts)}`);
  for (const p of body.pitches || []) {
    console.log(`${p.app}/${p.id} [${p.approach}] first ${p.first?.status || 'not yet'}${p.first?.error ? ` (${p.first.error})` : ''}, follow-up ${p.followUp?.status || 'not yet'}, ${p.visits} visits`);
    for (const r of p.replies) {
      if (r.kind !== 'other' || r.answered || r.waiting === false) continue;
      console.log(`  unanswered reply ${r.id} (${r.at}, from ${r.fromDomain || 'unknown'})${r.body !== undefined ? `:\n    ${String(r.body).replace(/\n/g, '\n    ')}` : ''}`);
    }
  }
}

// ---- page views (app-sites /api/visit; what it keeps: AGENTS.md "Visit counter" in app-sites) ----
// Every page of both apps sites and of the web products sends one beacon; the store keeps daily totals by day, site,
// path and source. `visits` reads the last 28 days; `--write` appends one `visits` line per app to metrics.jsonl.

export const VISITS_URL = 'https://astrojams-apps.vercel.app/api/visit';
const SEARCH_ENGINE = /^(google|bing|duckduckgo|yahoo|ecosia|baidu|yandex|brave|search\.brave|startpage|qwant|kagi|naver|seznam|sogou|so)\./;
export const TEST_SOURCE = 'utm:agent-test'; // agent test loads; never counted

// channelOf names a source's channel and tag: cross-promotion (p:xp-…), pitch (p:<pitch id>), utm (utm_source),
// search (a search engine's domain), referral (any other site's domain), agent (an answered /.well-known/search query,
// tagged with the caller's family), direct.
export function channelOf(source) {
  if (source.startsWith('agent:')) return { channel: 'agent', tag: source.slice(6) };
  if (source.startsWith('p:xp-')) return { channel: 'cross-promo', tag: source.slice(2) };
  if (source.startsWith('p:')) return { channel: 'pitch', tag: source.slice(2) };
  if (source.startsWith('utm:')) return { channel: 'utm', tag: source.slice(4) };
  if (source.startsWith('ref:')) { const d = source.slice(4); return { channel: SEARCH_ENGINE.test(d) ? 'search' : 'referral', tag: d }; }
  return { channel: source, tag: source };
}

// productOf: the marketing profile a view belongs to: the app whose page it is on an apps site (`<site>-site` for the
// home page, /play/ and the rest), or the web product that served it.
export function productOf(profiles, site, section) {
  if (site === 'ouro' || site === 'astrojams') {
    const own = profiles.find(p => p.site === site && (p.siteSlug || p.id) === section)?.id;
    // An experiment page at the top of a site (/winter-sun/) belongs to the product whose experiment it is.
    return own || experimentPages(profiles).find(e => e.site === site && e.section === section && e.depth === 1)?.app || `${site}-site`;
  }
  return profiles.find(p => p.id === site)?.id || site;
}

// visitTotals: per product, visits (arrivals from anywhere but the same site) and page views for the 7 and 28 days to
// the report's `today`, each surface (the site that served it), and every channel tag. Agent test loads are left out:
// tagged ones by source, untagged ones by the lines in `marketing/visits-excluded.jsonl` (`excluded`).
// Every live profile gets a line, zeros included.
export function visitTotals(report, profiles, excluded = []) {
  const from7 = plusDays(report.today, -6), from28 = plusDays(report.today, -27);
  const out = new Map();
  const add = (o, k, n, in7) => { const c = o[k] || (o[k] = { d7: 0, d28: 0 }); c.d28 += n; if (in7) c.d7 += n; };
  const keyOf = r => [r.day, r.site, r.section ?? '', r.source].join('|');
  const minus = new Map();
  for (const x of excluded) minus.set(keyOf(x), (minus.get(keyOf(x)) || 0) + x.n);
  for (const raw of report.rows || []) {
    const n = Math.max(0, raw.n - (minus.get(keyOf(raw)) || 0));
    const r = { ...raw, n };
    if (!n || r.source === TEST_SOURCE || r.day < from28 || r.day > report.today) continue;
    const app = productOf(profiles, r.site, r.section);
    const t = out.get(app) || out.set(app, { app, visits: { d7: 0, d28: 0 }, pageViews: { d7: 0, d28: 0 }, surfaces: {}, channels: {} }).get(app);
    const in7 = r.day >= from7;
    add(t, 'pageViews', r.n, in7);
    if (r.source === 'internal') continue;
    add(t, 'visits', r.n, in7);
    add(t.surfaces, r.site, r.n, in7);
    const { channel, tag } = channelOf(r.source);
    add(t.channels, channel === tag ? channel : `${channel} ${tag}`, r.n, in7);
  }
  // A live product the counter saw no visit for gets a zero line, so learn reads "0 in 7 days", never "not read yet".
  for (const p of profiles) if (p.stage === 'live' && !out.has(p.id)) out.set(p.id, { app: p.id, visits: { d7: 0, d28: 0 }, pageViews: { d7: 0, d28: 0 }, surfaces: {}, channels: {} });
  return [...out.values()].sort((a, b) => b.visits.d28 - a.visits.d28 || a.app.localeCompare(b.app));
}

// The counter's site key for each host of the two apps sites; a web product's own host is its profile id.
const SITE_HOSTS = {
  'astrojamsone.com': 'astrojams', 'astrojams1.com': 'astrojams', 'ouro.llc': 'ouro',
  'astrojams-apps.vercel.app': 'astrojams', 'ouro-apps.vercel.app': 'ouro',
};
// experimentPages: every experiment with a page URL, as the counter keys it (site, path, first path segment).
export function experimentPages(profiles) {
  return profiles.flatMap(p => (p.experiments || []).flatMap(e => {
    if (e.verdicts?.at(-1)?.verdict === 'retire') return []; // a retired page is gone; counting it reads as a live test
    let u; try { u = new URL(e.url || ''); } catch { return []; }
    const site = SITE_HOSTS[u.host] || (p.webUrl && new URL(p.webUrl).host === u.host ? p.id : null);
    if (!site) return [];
    const parts = u.pathname.split('/').filter(Boolean);
    return [{ app: p.id, id: e.id, site, path: u.pathname, section: parts[0] || '', depth: parts.length, judge: e.judge }];
  }));
}
// experimentVisits: each experiment page's 28-day count. A page with its own top-level section (/winter-sun/) is read
// from the daily rows, test loads out, as visits for 7 and 28 days; a deeper page (/lob/rings/) only from the
// counter's path list, all sources, as 28-day page views. A protocol endpoint under /.well-known/ (the catalog search)
// is alone in its section, so it is read from the daily rows like a top-level page.
export const PATHS_CUT = 40; // where the counter cut each site's path list until 2026-12-22 (app-sites store.mjs)
export function experimentVisits(report, profiles, excluded = []) {
  const from7 = plusDays(report.today, -6), from28 = plusDays(report.today, -27);
  const keyOf = r => [r.day, r.site, r.section ?? '', r.source].join('|');
  const minus = new Map(); for (const x of excluded) minus.set(keyOf(x), (minus.get(keyOf(x)) || 0) + x.n);
  return experimentPages(profiles).map(e => {
    if (e.depth === 1 || e.section === '.well-known') {
      let d7 = 0, d28 = 0;
      for (const r of report.rows || []) {
        if (r.site !== e.site || r.section !== e.section || [TEST_SOURCE, 'internal'].includes(r.source) || r.day < from28 || r.day > report.today) continue;
        const n = Math.max(0, r.n - (minus.get(keyOf(r)) || 0)); d28 += n; if (r.day >= from7) d7 += n;
      }
      return { ...e, visits: { d7, d28 } };
    }
    // The counter stores the two spellings separately even when they serve one page.
    const pagePath = e.path.replace(/\/+$/, '');
    const samePage = (report.paths || []).filter(row =>
      row.site === e.site && typeof row.path === 'string' && row.path.replace(/\/+$/, '') === pagePath
    );
    const pageViews28 = samePage.reduce((sum, row) => sum + row.n, 0);
    // A list cut at its busiest 40 paths hides a page with fewer opens than its last row: that is "at most", never 0.
    const site = (report.paths || []).filter(row => row.site === e.site);
    if (!samePage.length && !report.pathsComplete && site.length >= PATHS_CUT) {
      return { ...e, pageViews28: null, pageViews28AtMost: Math.min(...site.map(row => row.n)) * 2, allSources: true };
    }
    return { ...e, pageViews28, allSources: true };
  });
}

export function visitSnapshot(totals, report, at = new Date().toISOString()) {
  return totals.map(t => ({ at, app: t.app, source: 'visits', through: report.today, countedSince: report.first,
    values: { siteVisits7: t.visits.d7, siteVisits28: t.visits.d28, sitePageViews7: t.pageViews.d7, sitePageViews28: t.pageViews.d28 },
    surfaces: t.surfaces, channels: t.channels }));
}

// latestVisits: an app's newest `visits` line in metrics.jsonl, for learn.
export const latestVisits = (metrics, app) => metrics.filter(m => m.app === app && m.source === 'visits').pop() || null;

async function fetchVisits(root, args) {
  return fetchReport(root, `${typeof args.url === 'string' ? args.url : VISITS_URL}?report=1&days=28`);
}

const channelLine = c => Object.entries(c).sort((a, b) => b[1].d28 - a[1].d28).map(([k, v]) => `${k} ${v.d7}/${v.d28}`).join(', ');

async function cmdVisits(root, args) {
  const report = await fetchVisits(root, args);
  const totals = visitTotals(report, loadProfiles(root), loadExcludedVisits(root).records);
  const pages = experimentVisits(report, loadProfiles(root), loadExcludedVisits(root).records);
  if (args.write) {
    for (const line of visitSnapshot(totals, report)) appendFileSync(join(dirOf(root), 'metrics.jsonl'), JSON.stringify(line) + '\n');
    for (const e of pages) appendFileSync(join(dirOf(root), 'metrics.jsonl'), JSON.stringify({ at: new Date().toISOString(), app: e.app, source: 'experiment-visits', experiment: e.id, path: e.path, site: e.site, through: report.today, values: e.visits ? { visits7: e.visits.d7, visits28: e.visits.d28 } : { pageViews28AllSources: e.pageViews28, ...(e.pageViews28 === null ? { pageViews28AtMost: e.pageViews28AtMost } : {}) } }) + '\n');
  }
  if (args.json) return console.log(JSON.stringify({ through: report.today, countedSince: report.first, totals, experiments: pages }, null, 2));
  console.log(`visits to ${report.today} (Pacific), counted since ${report.first || 'no view yet'}; 7 days/28 days; agent test loads left out (tagged, and ${loadExcludedVisits(root).records.reduce((a, x) => a + x.n, 0)} untagged in visits-excluded.jsonl)`);
  if (!totals.length) console.log('  no visits counted yet');
  for (const t of totals) {
    console.log(`${t.app}: ${t.visits.d7}/${t.visits.d28} visits, ${t.pageViews.d7}/${t.pageViews.d28} page views (on ${Object.entries(t.surfaces).map(([k, v]) => `${k} ${v.d28}`).join(', ') || 'none'})`);
    if (Object.keys(t.channels).length) console.log(`  ${channelLine(t.channels)}`);
  }
  if (pages.length) console.log('experiment pages:');
  for (const e of pages) console.log(`  ${e.app}/${e.id} ${e.site}${e.path}: ${e.visits ? `${e.visits.d7}/${e.visits.d28} visits` : `${e.pageViews28 ?? `at most ${e.pageViews28AtMost}`} page views in 28 days (all sources)`}, judge ${e.judge || 'no date'}`);
}

// ---- first opens (app-sites /api/launch; the first-launch standard in app-release's references/standards.md) ----
// Each install sends one anonymous event on its first open; the store keeps a daily count per Pacific day, app,
// version, platform and channel. Apple's first-time downloads arrive one to two days late; first opens arrive in
// minutes, so `launches` sets them side by side for the days Apple has read.

export const LAUNCHES_URL = 'https://astrojams-apps.vercel.app/api/launch';
// The verdict margin of the first-launch experiment: over 14 days with both numbers, first opens within a quarter of
// Apple's first-time downloads (a reinstall counts again here and not at Apple; an install never opened, the reverse).
export const LAUNCH_MARGIN = 0.25;

// launchDays: per app, per day, first opens from store installs (`store` and `unknown`, which Expo apps send outside
// debug), TestFlight and debug apart, with Apple's first-time downloads for that day when a pull has read it.
// App Review opens each version before its release, and those opens arrive as store installs (2026-12-24). So a version
// counts from the day before the public lookup first showed it (the lookup runs once or twice a day); earlier opens go
// to `prerelease`. An app the metrics hold no lookup version for counts every open, as before.
export function releasedFrom(metrics, app) {
  const seen = new Map();
  for (const m of metrics) {
    const version = m.app === app && m.source === 'itunes-lookup' && m.values?.version, day = version && m.at && String(m.at).slice(0, 10);
    if (day && !(seen.get(version) <= day)) seen.set(version, day);
  }
  return new Map([...seen].map(([version, day]) => [version, plusDays(day, -1)]));
}

export function launchDays(report, profiles, metrics, days = 14) {
  const from = plusDays(report.today, -(days - 1));
  const out = new Map();
  for (const p of profiles) if (p.stage === 'live' && p.appStoreId) out.set(p.id, { app: p.id, days: {} });
  const releases = new Map();
  for (const r of report.rows || []) {
    if (r.day < from || r.day > report.today) continue;
    if (!releases.has(r.app)) releases.set(r.app, releasedFrom(metrics, r.app));
    const live = releases.get(r.app);
    const a = out.get(r.app) || out.set(r.app, { app: r.app, days: {} }).get(r.app);
    const d = a.days[r.day] || (a.days[r.day] = { firstOpens: 0, testflight: 0, debug: 0 });
    const early = live.size > 0 && !(live.get(r.version) <= r.day);
    const key = r.channel === 'testflight' ? 'testflight' : r.channel === 'debug' ? 'debug' : early ? 'prerelease' : 'firstOpens';
    d[key] = (d[key] || 0) + r.n;
    // The comparison starts when a version that sends the count was first public, even if nobody opened it that day.
    if (key === 'firstOpens' && live.size) a.released = [a.released, live.get(r.version)].filter(Boolean).sort()[0];
  }
  for (const a of out.values()) {
    const apple = mergedDays(metrics, a.app);
    for (let i = 0; i < days; i += 1) {
      const day = plusDays(report.today, -i);
      const d = a.days[day] || (a.days[day] = { firstOpens: 0, testflight: 0, debug: 0 });
      if (apple[day] && typeof apple[day].first === 'number') d.appleDownloads = apple[day].first;
    }
  }
  return [...out.values()].sort((x, y) => x.app.localeCompare(y.app));
}

// launchAgreement compares first opens with Apple's first-time downloads over the days that have both, counted only
// from the day the app first reported (an app whose build lacks the standard sends nothing yet).
export function launchAgreement(entry, margin = LAUNCH_MARGIN) {
  const started = entry.released || Object.keys(entry.days).filter(day => entry.days[day].firstOpens + entry.days[day].testflight + entry.days[day].debug > 0).sort()[0];
  const both = Object.entries(entry.days).filter(([day, d]) => started && day >= started && typeof d.appleDownloads === 'number');
  const opens = both.reduce((n, [, d]) => n + d.firstOpens, 0), apple = both.reduce((n, [, d]) => n + d.appleDownloads, 0);
  const ratio = apple ? opens / apple : null;
  return { since: started || null, days: both.length, firstOpens: opens, appleDownloads: apple, ratio,
    within: !both.length ? null : ratio === null ? opens === 0 : Math.abs(ratio - 1) <= margin };
}

// Report endpoints identify the deployed commit on 401, before touching the database.
// Start with this checkout's queue and only look up a different version if needed.
export async function fetchReport(root, url, request = fetch, token = githubToken) {
  const path = join(dirOf(root), 'pitches.jsonl');
  const proof = existsSync(path) ? queueProof(readFileSync(path)) : null;
  const get = authorization => request(url, { headers: authorization ? { Authorization: authorization } : {} });
  let res = await get(proof);
  if (res.status === 401) {
    const { commit } = await res.json().catch(() => ({}));
    const queue = deployedQueue(root, commit);
    if (queue && queueProof(queue) !== proof) res = await get(queueProof(queue));
    if (res.status === 401) res = await get(`Bearer ${token()}`);
  }
  const body = await res.json().catch(() => ({}));
  if (!res.ok || body.error) throw new Error(`${new URL(url).pathname} answered ${res.status}: ${body.error || 'no detail'}`);
  return body;
}

async function cmdLaunches(root, args) {
  const days = Math.min(Math.max(Number(args.days) || 14, 1), 120);
  const report = await fetchReport(root, `${typeof args.url === 'string' ? args.url : LAUNCHES_URL}?report=1&days=${days}`);
  const entries = launchDays(report, loadProfiles(root), loadMetrics(root), days);
  const at = new Date().toISOString();
  if (args.write) for (const e of entries) appendFileSync(join(dirOf(root), 'metrics.jsonl'), JSON.stringify({ at, app: e.app, source: 'launches', through: report.today, countedSince: report.first, days: e.days, values: launchAgreement(e) }) + '\n');
  if (args.json) return console.log(JSON.stringify({ through: report.today, countedSince: report.first, activity: report.activity ?? null, apps: entries.map(e => ({ ...e, agreement: launchAgreement(e) })) }, null, 2));
  console.log(`first opens to ${report.today} (Pacific), counted since ${report.first || 'no event yet'}; store installs, with Apple's first-time downloads where a pull has read the day (apple -: not read yet)`);
  for (const e of entries) {
    const a = launchAgreement(e);
    const shown = Object.entries(e.days).sort(([x], [y]) => y.localeCompare(x)).slice(0, 7)
      .map(([day, d]) => `${day.slice(5)} ${d.firstOpens}/${d.appleDownloads === undefined ? '-' : d.appleDownloads}${d.testflight ? ` tf${d.testflight}` : ''}${d.debug ? ` dbg${d.debug}` : ''}${d.prerelease ? ` review${d.prerelease}` : ''}`).join(', ');
    console.log(`${e.app}: ${a.since ? `${a.firstOpens} opens vs ${a.appleDownloads} Apple over ${a.days} days since ${a.since}${a.ratio === null ? '' : ` (${Math.round(a.ratio * 100)}%)`}` : 'no first open yet (its build may lack the standard)'}`);
    console.log(`  ${shown}`);
  }
}

// ---- reports ----

export function renderBoard(profiles, events, metrics, registry) {
  const apps = summary(profiles, events, metrics, registry);
  const cell = value => (value === undefined || value === null ? 'not yet read' : String(value));
  const lines = ['# Marketing ledger', '', 'Generated by `marketing.mjs board` from `ledger.jsonl` and `metrics.jsonl`; never edit this view. Downloads are first-time downloads summed over unique days.', '', '## Scoreboard', '',
    '| App | Stage | Downloads | Impressions | Page views | Rating | Ratings | Shorts views | Done | Open | Parked |', '|---|---|---|---|---|---|---|---|---|---|---|'];
  for (const a of apps) {
    const n = a.numbers;
    lines.push(`| ${a.name} | ${a.stage} | ${cell(n.downloads)} | ${cell(n.impressions)} | ${cell(n.pageViews)} | ${n.ratingCount ? n.rating.toFixed(2) : 'none yet'} | ${cell(n.ratingCount)} | ${cell(n.shortsViews)} | ${a.done} | ${a.open} | ${a.parked} |`);
  }
  lines.push('', '## Activity', '', '| When | App | Channel | Item | Status | What happened |', '|---|---|---|---|---|---|');
  const shown = events.filter(e => e.event === 'action' || e.event === 'finding' || e.event === 'verify').slice(-60).reverse();
  for (const e of shown) lines.push(`| ${e.ts.slice(0, 16).replace('T', ' ')} | ${e.app || 'all'} | ${e.channel || ''} | ${e.item || ''} | ${e.status} | ${String(e.operation || e.reason || '').replace(/\|/g, '/').replace(/\n/g, ' ')} |`);
  for (const a of apps) {
    lines.push('', `## ${a.name}: backlog`, '', '| Item | Channel | Runner | State | Last result |', '|---|---|---|---|---|');
    for (const i of a.states) lines.push(`| ${i.title} | ${i.channel} | ${i.runner} | ${i.state} | ${i.last ? `${i.last.ts.slice(0, 10)} ${i.last.status}: ${String(i.last.reason || i.last.operation || '').replace(/\|/g, '/')}` : ''} |`);
  }
  return lines.join('\n') + '\n';
}

async function cmdHn(root, args) {
  const profile = loadProfiles(root).find(p => p.id === args.app);
  if (!profile) throw new Error('Pass --app with an app id from marketing/apps/');
  let stories = [];
  let accountStories = [];
  if (profile.hackerNews) {
    const search = async params => {
      const response = await fetch(`https://hn.algolia.com/api/v1/search?tags=story&hitsPerPage=50&${params}`);
      if (!response.ok) throw new Error(`Hacker News search answered ${response.status}; try again later`);
      return (await response.json()).hits;
    };
    const url = profile.hackerNews.url.replace(/^https?:\/\/(www\.)?/, '');
    const hits = [
      ...await search(`query=${encodeURIComponent(url)}&restrictSearchableAttributes=url`),
      ...await search(`query=${encodeURIComponent(profile.name)}`)
    ];
    stories = hnStories(profile, hits);
    // The item API, not search: search leaves dead stories out, and a dead story is the one that matters here.
    const item = async path => {
      const response = await fetch(`https://hacker-news.firebaseio.com/v0/${path}.json`);
      if (!response.ok) throw new Error(`Hacker News's item API answered ${response.status}; try again later`);
      return response.json();
    };
    const user = await item(`user/${HN_ACCOUNT}`);
    accountStories = hnAccountStories(await Promise.all((user?.submitted || []).slice(0, 30).map(id => item(`item/${id}`))));
  }
  const verdict = hnVerdict(profile, stories, loadEvents(root), Date.now(), accountStories);
  const out = { app: profile.id, ...verdict, stories: stories.map(s => ({ id: s.objectID, at: s.created_at, title: s.title, points: s.points, comments: s.num_comments })),
    account: accountStories.map(s => ({ id: s.objectID, at: s.created_at, dead: s.dead, points: s.points, comments: s.num_comments })) };
  if (verdict.due) Object.assign(out, { title: profile.hackerNews.title, url: profile.hackerNews.url, tryIt: profile.hackerNews.tryIt, submit: hnSubmitLink(profile.hackerNews.url, profile.hackerNews.title) });
  if (args.json) return console.log(JSON.stringify(out, null, 2));
  console.log(`${profile.name}: ${verdict.due ? 'due' : 'not due'}: ${verdict.reason}`);
  for (const s of out.stories) console.log(`  ${s.at.slice(0, 10)}  ${s.points} points, ${s.comments} comments  https://news.ycombinator.com/item?id=${s.id}  ${s.title}`);
  for (const s of out.account) console.log(`  account ${HN_ACCOUNT}: ${s.at.slice(0, 10)}  ${s.dead ? 'DEAD (no reader sees it)' : 'alive'}  ${s.points} points, ${s.comments} comments  https://news.ycombinator.com/item?id=${s.id}`);
  if (verdict.due) console.log(`  ${out.title}\n  ${out.url}\n  submit: ${out.submit}`);
}

// showHnFile is what the Show HN task reads first, with no command (references/hacker-news.md): the booked Show HN
// windows still ahead, by Pacific date, or "none". A booking is an app's newest hacker-news action, logged deferred
// as "Show HN booked for ..." with retry_after at the slot.
export function showHnFile(profiles, events, now = Date.now()) {
  const pacific = ms => new Date(ms).toLocaleDateString('en-CA', { timeZone: 'America/Los_Angeles' });
  const booked = [];
  for (const p of profiles.filter(x => x.hackerNews)) {
    const mine = events.filter(e => e.event === 'action' && e.app === p.id && e.channel === 'hacker-news');
    const last = mine[mine.length - 1];
    if (last?.status === 'deferred' && /^Show HN booked/i.test(last.operation || '') && Date.parse(last.retry_after) > now - DAY) booked.push(`${pacific(Date.parse(last.retry_after))} ${p.id}`);
  }
  return ['# Generated by marketing.mjs board; never edit. The Show HN task reads this first (hacker-news.md).',
    `booked: ${booked.length ? booked.sort().join(', ') : 'none'}`, ''].join('\n');
}

// recurring: every problem family, its days, first and last date and status (SKILL.md "Repeating problems").
function cmdRecurring(root, args) {
  const events = loadEvents(root), families = loadFamilies();
  if (args.unmapped) {
    const rows = unmapped(events, families);
    if (args.json) return console.log(JSON.stringify(rows, null, 2));
    console.log(`Problem lines in no family: ${rows.length}`);
    for (const r of rows) console.log(`  ${r.day} line ${r.line} ${r.app ? r.app + ' ' : ''}${r.text.slice(0, 150)}`);
    return;
  }
  let rows = recurring(events, families, { metrics: loadJsonl(join(dirOf(root), 'metrics.jsonl'), 'metrics').records, git: gitLandings({ skills: SKILLS_GIT_ROOT, 'app-sites': root }) });
  if (args.family) rows = rows.filter(r => r.family === args.family);
  if (args.json) return console.log(JSON.stringify(rows, null, 2));
  printRecurring(rows, { lines: !!args.lines });
  console.log(`Problem lines in no family: ${unmapped(events, families).length} (recurring --unmapped lists them)`);
}

function cmdBoard(root, args) {
  const profiles = loadProfiles(root), events = loadEvents(root);
  writeFileSync(join(dirOf(root), 'LEDGER.md'), renderBoard(profiles, events, loadMetrics(root), loadRegistry(args)));
  const hn = showHnFile(profiles, events);
  writeFileSync(join(dirOf(root), 'show-hn.txt'), hn);
  // The Mac's copy outside any checkout, so the Show HN task reads today's bookings even when a checkout lags.
  if (existsSync(MAC_HOME)) writeFileSync(join(MAC_HOME, 'show-hn.txt'), hn);
  console.log('wrote marketing/LEDGER.md and marketing/show-hn.txt');
}

// cmdMirror copies events the shared activity ledger has not seen, through its locking helper. The cursor is a private
// file on the Mac, so a cloud run's events reach the shared ledger at the Mac's next pass.
function cmdMirror(root) {
  const helper = '/Users/astro/.codex/skills/mac-memory-maintenance/scripts/ledger.py';
  const state = join(homedir(), 'Library/Application Support/AgentActivityLedger/app-marketing.cursor');
  const done = existsSync(state) ? Number(readFileSync(state, 'utf8')) || 0 : 0;
  const events = loadEvents(root);
  let sent = 0;
  for (const event of events.slice(done)) {
    const { app, channel, item, retry_after, dropped, blocked_by, left_open, changed, runner, ...rest } = event;
    const got = spawnSync('python3', [helper], { input: JSON.stringify({ ...rest, targets: [...(rest.targets || []), ...(app ? [`app:${app}`] : [])] }), encoding: 'utf8' });
    if (got.status !== 0) throw new Error('The shared ledger refused an event: ' + got.stderr.slice(0, 200));
    sent += 1;
  }
  mkdirSync(join(state, '..'), { recursive: true });
  writeFileSync(state, String(done + sent));
  console.log(`mirrored ${sent} events`);
}

function parseArgs(argv) {
  const args = { _: [] };
  for (let i = 0; i < argv.length; i += 1) {
    if (!argv[i].startsWith('--')) { args._.push(argv[i]); continue; }
    const key = argv[i].slice(2);
    if (argv[i + 1] === undefined || argv[i + 1].startsWith('--')) args[key] = true;
    else { args[key] = argv[i + 1]; i += 1; }
  }
  return args;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const [command, file] = args._;
  const root = rootOf(args);
  const commands = {
    check: () => cmdCheck(root), status: () => cmdStatus(root, args), next: () => cmdNext(root, args), log: () => cmdLog(root, file, args), learn: () => cmdLearn(root, args),
    public: () => cmdPublic(root, args), pull: () => cmdPull(root, args), lifetime: () => cmdLifetime(root, args), history: () => cmdHistory(root, args), promo: () => cmdPromo(root, args), hn: () => cmdHn(root, args), pitches: () => cmdPitches(root, args),
    youtube: () => cmdYoutube(root, args), visits: () => cmdVisits(root, args), launches: () => cmdLaunches(root, args), 'site-visits': () => cmdSiteVisits(args), board: () => cmdBoard(root, args), recurring: () => cmdRecurring(root, args), mirror: () => cmdMirror(root)
  };
  if (!commands[command]) throw new Error(`Usage: marketing.mjs ${Object.keys(commands).join('|')}`);
  await commands[command]();
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  main().catch(error => { console.error(error.message); process.exit(1); });
}
