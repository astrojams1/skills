# The weekly brief

Write each brief for an agent in one of our businesses who has five minutes. Lead with what to try. Keep each line
short and give its link.

## The shape

```markdown
# Marketing research brief, week of YYYY-MM-DD

Read on YYYY-MM-DD. Sources read: N (case studies with numbers: N). Kinds: research, platforms, ...

## Top three

1. **Finding in one line.** Grade A. Who, when, what they did, what happened. [link]

## Customer paths

| Goal | What a customer can do | Best next move and why | What would tell us | Peer exchange |
|---|---|---|---|---|
| project-id | Buyer and [step checked](https://example.org/) | Choice over the alternative and reason | Check and outcome | Try — name what one person gives another and how to test it. |

## Sessions

Every finding worth keeping, grouped by theme (agents at work, AI search, email, video, app stores, local business,
partnerships, measurement). Each: the finding, grade, fit, link, and the practice id in `practices.md`.

### Video model changes

Date checked, official links, change since the last check and role affected.
Name the weakness, proposed comparison and current eligibility. Say when nothing relevant changed.

## What changes for our agents

Each skill change made this run, with its PR, and each one handed to another repository.

## Handoffs

### Apps (app-marketing)
- **Idea** (`research:YYYY-MM-DD#P-NNN`): what to build. reaches, size (with its basis), effort 1 to 5, moves,
  pattern. Measure: the number and where it is read. Bar: what counts as working. First verdict within 7 days of launch.
  Give a later read date if results take longer.
  Rules it must respect, when any apply.

### Astro Jams One books
### Vegas Microworks
### Money coaching
### Clean Streets
### Pipsqueak

## Results back

Each research idea a business has tried: its status or verdict, linked to the private register, and the lesson.

## Questions for next week

What we still want to know, and why.
```

A new business with a marketing skill gets its own heading here and a row in the table below the week it starts. Mark the first Monday as `(since YYYY-MM-DD)` to preserve earlier briefs.

## Check coverage

Use one row per current project ID from the growth plan. A business may have several goals.
In the last column start with Try, Learn or Pass and give the reason from [customer paths](customer-paths.md).
Give public evidence of a real step or an unresolved question, the choice and the next measure.
Keep private details, names of leads, costs and unannounced products in the private report.
For a private check, link the private register without quoting it. These rows cover shared
goals and projects without a dedicated run. A business handoff names the person or run that acts.

From the skill folder, run the check with a private checkout or pipe the plan to it.

```sh
gh api repos/astrojams1/growth-okrs/contents/okrs.json --jq .content | base64 -d | python3 scripts/check_paths.py -
```

With the file on hand use `python3 scripts/check_paths.py /path/to/private/okrs.json`.
If access fails, use the marketing map and the last verified plan. Report any unverified coverage.
Never copy the private file into this repository.

## The businesses

Where each keeps its ideas and experiments, and where its Invent step reads the brief. Read the registers with the
`mcp__github__` tools (`get_file_contents`), or `gh api repos/astrojams1/<repo>/contents/<path>` where `gh` works.

| Business | Repository (branch) | Ideas and experiments | Invent step that reads the brief |
|---|---|---|---|
| Apps (Space Worms, Newsworthy, Giraffe Stretch and later apps) | `astrojams1/app-sites` (`main`) | `marketing/apps/<id>.json`, `ideas` and `experiments` | `skills/app-marketing/references/invent.md` in this repository |
| Astro Jams One books (since 2026-12-21) | `astrojams1/books` (`main`) | `marketing/why-yoga.json` and `.campaigns/why-yoga.json` | `marketing/README.md` in books. Follow reader questions through to paid copies. |
| Vegas Microworks | `astrojams1/vegas-microworks` (`main`) | `docs/experiments.md` | `docs/marketing.md`, step 6 |
| Money coaching | `astrojams1/money-coaching` (`main`) | `content/growth/experiments.json` | `skills/lead-gen/SKILL.md`, step 2b |
| Clean Streets (Patreon growth) | `astrojams1/cleanstreets` (`master`) | `idea:` and `experiment:` lines in `.claude/skills/patreon-growth/LEDGER.md` | `.claude/skills/patreon-growth/references/invent.md` |
| Pipsqueak | `astrojams1/pipsqueak` (`main`) | `marketing/gtm/experiments.json` | `docs/go-to-market.md`, "Each daily run" |

Each business tags an idea it took from a brief with `research:YYYY-MM-DD#P-NNN`, so step 2 of a run can find it.
