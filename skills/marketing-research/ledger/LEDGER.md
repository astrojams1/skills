# marketing-research — ledger

The skill's own record. Append rows; never rewrite them. The briefs are in `briefs/` and the practices in
`practices.md`.

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-11-26 | New skill: a weekly cloud run reads and grades case studies, success stories, platform news, papers and talks on agents in marketing, writes a dated brief, keeps a practices register, hands each business graded ideas tagged `research:`, reads their results back, and changes marketing skills here when a finding shows a better way to run. Each business's Invent step now reads the brief. | The owner, 2026-11-26: "we need to be endlessly curious agent researchers... this research arm needs to be part of our default operations each week". |
| 1.1.0 | 2026-11-26 | Each run reads the marketing system map first, and any skill change it makes updates the map and its Changes in the same PR; `test_marketing_map.py` joins the Ship checks | The owner, 2026-11-26: every marketing change updates the map, so Claude and Codex agents stay current |
| 1.2.0 | 2026-11-29 | Start a new week from the prior brief's questions. On a rerun, keep the dated brief. Reuse a source already read for another question and check it again when the claim calls for it. | A new week needs the open questions. The graded findings stay available for follow-up. |
| 1.3.0 | 2026-11-29 | Use publisher search for questions about a known site and check the source before grading it. | Find the relevant page without rereading an entire site. |
| 1.4.0 | 2026-11-30 | Step 3 also asks each `Open question:` left in the practices register's "Results back" column | `article-intake` notes a practice there for the Monday run to grade; without this step the run never read it |
| 1.5.0 | 2026-12-06 | Tightened; `tests/test_marketing_research_docs.py` checks each brief (dated Monday, `latest.md` is the newest, source minimums, two tagged ideas per business, practice ids, handoff headings), run in "A run" step 9. No behavior change | An audit of agent-facing text: rules a check can catch move into checks; history, quotes and rationale go to git history |
| 1.5.1 | 2026-12-07 | Ship no longer runs `manage.sh link` or the discovery-copy test; it runs `tests/test_no_discovery_copies.py` | The skills repo keeps no discovery copies (agent text ablation); `link` writes none here |
| 1.6.0 | 2026-12-09 | Harness anti-pattern audit: "A run" says which steps are fixed and which are judgment; step 4 drops "read it in full" for a reason (summaries drop caveats), names the test behind the source floors, and says a blocked page is logged, not a stop; step 10 says why the raw URL is checked | Anthropic's "Unhobbling agent harnesses" (2026-12-08): goal and reasons over fixed scripts for judgment work, no urging words, keep only checks with a named failure, name early stops to avoid |
| 1.6.1 | 2026-12-12 | Use evidence per question and business. Give a first verdict within seven days. | Source quotas reward filler and a late read misses weak tactics. |
| 1.7.0 | 2026-12-19 | Read private feedback gaps and joint campaign results. Test the handoff offline. | A customer question can guide research without exposing the customer. |
| 1.7.1 | 2026-12-23 | Include Astro Jams One books in the research brief and campaign checker. | A book sale has its own measure. |
| 1.7.2 | 2026-12-28 | Compare ads with dated landing pages and demand with real queries. | Ad visibility cannot establish sales. |
| 1.8.0 | 2026-12-28 | Look for audiences outside current channels in every business handoff. | Starting from our own channels missed other people already covering the problem. |

## Runs

| week | run | sources read | case studies | ideas handed off | results read back | PR | left open |
|---|---|---|---|---|---|---|---|
| 2026-11-23 | 2026-11-26, cloud | 83 (8 in part) | 9 | 13 ideas (apps 3, Vegas Microworks 3, money coaching 3, Clean Streets 2, Pipsqueak 2), 1 store task, 3 cross-business skill changes handed off; 2 skill changes made here | none: first brief, no `research:` tags yet | skills#338 | nothing left open |
| 2026-11-30 | 2026-11-30, cloud | 82 (13 in part) | 19 | 15 ideas (apps 3, Vegas Microworks 2, money coaching 2, Clean Streets 2, Pipsqueak 3, plus 3 cross-business skill changes handed off); 2 skill changes made here (youtube-growth 1.15.0, app-marketing 1.39.3) | Pipsqueak GTM-006 trying (P-021); no other `research:` tags yet | skills#349 | nothing left open |
| 2026-12-07 | 2026-12-07, cloud | 74 (some in part or from snippets) | 11 | 15 ideas (apps 3, Vegas Microworks 3, money coaching 3, Clean Streets 2, Pipsqueak 3, plus 2 cross-business skill changes handed off); 1 skill change made here (app-marketing 1.45.1) | apps: 21 P-028/P-033 ideas logged, none shipped; Vegas EXP-014 running; money coaching rent-hours running; Clean Streets faq shipped, year-end note new; Pipsqueak GTM-001 cut fired with no reply | skills#417 | Gmail policy on unsolicited commercial mail, an owner decision |
| 2026-12-07 | 2026-12-12, Codex update | 15 pages revisited or added, some in part, plus Google incident detail | Rechecked Belkins, Smartlead, Ahrefs, Neon One and others | Retained this week's handoffs | Five registers checked. Updated P-038 and P-042 and corrected the zero-reply estimate. | See file history | No new verdict on the offer or the short posts. |
| 2026-12-14 | 2026-12-14, cloud | 104 (some rereads of last week's pages) | 36 | 21 ideas (apps 2, Vegas Microworks 3, money coaching 3, Clean Streets 4, Pipsqueak 3, plus 2 cross-business handoffs); 1 skill change made here (app-marketing 1.50.2) | apps: 42 tagged ideas, none shipped; Vegas placement check handed to the outreach routine, EXP-014 read Dec 15; money coaching `one-question-replies` verdict Dec 14, placement check an owner option (test mailboxes); Clean Streets neighbor note shipped (Dec 21); Pipsqueak GTM-008 first human reply, pooled read Dec 18. None kept or retired yet | skills#488 | nothing left open by this run (money coaching's placement check waits in its own register for two test mailboxes) |
| 2026-12-21 | 2026-12-21, cloud | 102 | 44 | 10 ideas (apps 2, Vegas Microworks 2, money coaching 1, Clean Streets 3, Pipsqueak 1, plus 1 owner option) and 2 cross-business handoffs; 1 skill change made here (app-marketing 1.54.1) | P-028 retired at Vegas Microworks, money coaching and Clean Streets (no search visitors, so untested); P-021 and P-054 switched off at Pipsqueak; P-050 retired (Dec 14 and 15); P-060 stopped (Upwork bars automation); P-059 and P-045 shipped at apps, judged Dec 28 to 31; none kept yet | skills#546 | nothing left open |
| 2026-12-28 | 2026-12-28, cloud | 241 (many in part or through a page reader) | 77 | 10 ideas (apps 2, books 1, Vegas Microworks 2, money coaching 1, Clean Streets 3, Pipsqueak 1), 1 owner option, 1 app-release heads-up and 2 cross-business handoffs; 1 skill change made here (app-marketing 1.58.14) | P-047 and P-042 stopped at Clean Streets; P-058's first version retired at money coaching, its second judged Dec 28; P-064, P-065 and P-063 running; P-059 reads start Dec 29; none kept yet | skills#645 | nothing left open |

## Lessons

| date | lesson |
|---|---|
| 2026-11-26 | Four research agents in parallel (outreach, AI search, agents at work, channels) covered 83 sources in about ten minutes. Spot-check the numbers behind the top findings: Seer's "not cited" figure is 0.94% with its one large account and about 1.61% without it; only the source gave the second number. |
| 2026-11-30 | Run a rule's own test before quoting a research agent's arithmetic about it. The agent modelled "no-effect" as a plain significance test; `evaluate.mjs` also demands 3 extra downloads, so the miss rates differ. The brief quotes rates computed from the code's own test. |
| 2026-12-07 | Read each business's OKR.md before setting questions: it names the weakest number and the live efforts, so handoffs join an effort's bar instead of inventing new ones. |
| 2026-12-07 | A business's OKR.md is private-looking data in a public repository's brief: name the weakest number and link the OKR, never copy its counts. Codex review caught patron, download and send counts in skills#417; removed in a follow-up. |
| 2026-12-14 | Reread a top finding's source before grading it, even when the agent says it read it. The Boston RCT PDF came back as binary to the fetch tool; `pdftotext` on the saved file confirmed 67% attendance and 96% coaching take-up. |
| 2026-12-21 | Check Google's status feed for every search-page verdict window: the December core update was announced as started two weeks after it began. And `bin/test`'s install test clones committed HEAD, so a fix to a pre-existing failure shows only after it is committed. |
| 2026-12-28 | Reread vendor pages on the day: Sales.co had refreshed its tables since the agent's read, and the length effect had shrunk. And print the chance of zero before calling a cold email dead: at benchmark rates 30 emails draw no reply about 7 times in 10. |
