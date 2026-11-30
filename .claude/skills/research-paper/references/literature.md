# Literature search protocol

Goal: find three things. The works a reviewer in the chosen audience would expect to see cited. The closest prior
work, possibly one that already did what we claim. And the standard baselines. Bias toward finding the paper
that kills the claim: that is cheaper to find now than after submission.

## Sources (in order of reliability for resolving records)

1. arXiv API: `https://export.arxiv.org/api/query?search_query=all:<terms>&max_results=25&sortBy=relevance`
   Returns Atom XML with id, title, authors, published, summary. Best for method-family queries.
2. Semantic Scholar API: `https://api.semanticscholar.org/graph/v1/paper/search?query=<q>&limit=20&fields=title,year,authors,externalIds,citationCount,abstract`
   Best for citation counts and finding the canonical version (DOI) of a known paper. Rate-limited; back off.
3. Web search (WebSearch tool): for surveys, blog posts naming the standard baselines, and for very recent
   work. Every web hit must then be resolved through 1 or 2 before it enters `refs.bib`.
4. Crossref: `https://api.crossref.org/works?query=<q>&rows=10` for DOIs of venue papers.

When you already know the publisher or proceedings site, its public index can help you find the page.
Use the [web access guide](https://github.com/astrojams1/skills/blob/main/docs/web-access.md) for discovery
and reading. Resolve the DOI or arXiv ID before citing the work.

Use the skill's scripts: `arxiv_search.py` (queries → compact hits + raw Atom saved), `arxiv_bib.py` (ids →
correct BibTeX + abstracts). For full text, `curl -sS https://arxiv.org/html/<id>` is the reliable route
(WebFetch rate-limits); for non-arXiv papers, Crossref (`api.crossref.org/works?query.bibliographic=`) gives
the DOI for a hand-written entry. Save raw responses under `paper/<slug>/literature/` so the search is
reproducible. Semantic Scholar needs an API key.

## Query plan

Write 8-15 queries before running any, covering:

- the task ("3D scene reconstruction from two views", "object pose from images")
- the method family ("analysis by synthesis", "vision language model tool use", "LLM code interpreter")
- the constraint the thesis depends on ("training-free", "zero-shot", "low cost")
- the application ("robot perception", "world model for manipulation")
- the benchmark style ("synthetic benchmark symmetries scoring")
- the exact phrase of the thesis, in case it exists ("cheapest world model")
- surveys of the field (last 2-3 years)

Run them all; keep a table: query, source, hits, kept (count). Add follow-up queries from the titles found
(snowballing) until two consecutive queries return nothing new.

## Selection

Keep a hit if any of these is true. Drop it otherwise.

- It is a plausible closest work.
- It is a baseline the audience expects.
- It defines a term or metric used.
- It is a survey that scopes the field.
- It directly contradicts or supports a claim.

Aim for a working list of 30-60, prune to the cited set in stage 15.

## Annotating

For each kept work, give the full title, first author, year and venue or arXiv id. Add one sentence on what it
does, and one on its relation to ours (same/different/baseline/definition). Mark the 3-8 closest.

## Bib hygiene

- Build `refs.bib` from resolved records only. Each entry has `eprint` + `archivePrefix={arXiv}` or `doi`.
  The `check_refs.py` script rejects entries without one and verifies that every `\cite` key exists.
- Keys: `firstauthorYEARkeyword` (e.g. `kerbl2023gaussian`).
- Titles in braces to protect capitals. Authors as "Last, First and Last, First".
- Never cite from memory. If a known paper cannot be resolved (API down), leave a `% TODO resolve` comment
  and log an issue; the strict build fails until resolved.

## Reading depth

Abstract-level for the long list. Read the full HTML or PDF for the 3-8 closest works and for any baseline
you compare numbers against. Quote their protocol in `04-novelty.md`.
