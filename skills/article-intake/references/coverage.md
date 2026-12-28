# Account for each idea

For a list or several possible uses, keep one private JSON file under
`/Volumes/ssd/projects/article-intake/evidence/`. Link it from the review. For a single idea in one place,
put the same evidence in the review row.

**Start from the source.** List each item by name under `items` before picking winners. Under the item, name
each place it could help. Leave the result name empty until you have proof. For an item with no fit, use
`portfolio` and give the reason. Add missed items and places if an earlier review stopped short.

**Reuse proof.** Each result name points at one entry in `results`. Several items or places can share it when
the evidence covers each. Link to the live work or experiment record. Leave business data in its private home.

This example has two ideas and three uses. The second use of the first idea still needs work.

```json
{
  "items": {
    "Search queries": {"Shop": "query-test", "Directory": ""},
    "Review requests": {"Shop": "existing"}
  },
  "results": {
    "existing": {"status": "covered", "proof": "Orders log, receipt 42 shows the review link reached the buyer."},
    "query-test": {
      "status": "live",
      "proof": "Shop trial 17, both page variants served and both checkout counts visible in the daily report.",
      "owner": "Shop daily review, trial 17",
      "handoff": "Daily review preview for January 3 lists trial 17 with both order counts.",
      "start": "2026-12-28",
      "baseline": "Current title on half the visits",
      "measure": "Paid orders per search visit",
      "bar": "10% relative gain with at least 100 orders per group",
      "judge": "2027-01-03",
      "decision": "Use the winning title on matching pages. Restore the old title on a loss. Review low counts January 10."
    }
  }
}
```

| Status | Evidence |
|---|---|
| `applied` or `covered` | `proof` of the change or the equivalent live result |
| `live` or `scheduled` | All trial fields above. Give the start date or trigger. Use `proof` for deployment and measurement, `handoff` for evidence the owning run can [launch and judge it](where-ideas-land.md#run-a-test). |
| `skip` | `reason` specific to this use, such as the result of a fair earlier test |
| `open` | `reason`, `owner` and `next` with the retry date or trigger. Include research questions and missing reads here. |

**Run the check before reporting.** From the skill directory, run
`python3 scripts/coverage.py FILE --expect 30` for a list of 30. Use the source's count. Omit `--expect` when
there is no stated count. The check counts source items once and verdicts by place. It flags missing results,
incomplete trials and open work. Fix what you can. Report remaining gaps as partial. The check can't see the
source or confirm live results, so compare names to the original and use real receipts.
