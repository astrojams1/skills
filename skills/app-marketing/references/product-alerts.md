# Google Alerts for product mentions

**Catch useful mentions without filling the owner's inbox with namesakes.** The owner asked for a tested alert
for each product we market, including new ones, and approved using the results for marketing (James, 2027-01-01).

Run during Measure under the daily Mac claim. The private register lives at
`/Volumes/ssd/projects/app-marketing/private/product-alerts.json`. Keep queries and receipts there.
Use the owner's personal Google account and keep the existing delivery settings.

1. **Compare** the products with the last verified list. From the active app-sites checkout run
   `python3 "$R/product_alerts.py"`. It reads the live profiles, both catalogs and
   [the businesses](../../../docs/marketing-system.md#the-businesses). Include new releases from the store check.
   Match by store ID or product site so a rename or second listing keeps the same alert.
   Check new businesses and web products too. Skip unfinished and unmarketed profiles.
   A missing source calls for a retry. It does not prove a product has closed.
2. **Read** new Google Alerts digests in the personal mailbox since `mail_checked_through` or `mail_start`.
   Search for `from:googlealerts-noreply@google.com` and check the sender. Leave mail state alone.
   Match only product results. Check the original pages for relevance, merge duplicate links and
   pass useful evidence to the product's private campaign brief. Keep personal alerts out.
   Record the last successful read. A quiet inbox gives no evidence of precision.
3. **Check** [Google Alerts](https://www.google.com/alerts) for changes, pending work, noisy results or a due review.
   Otherwise reuse the saved proof. Use [one working tab](browser.md). Confirm the account and expand
   **Show all alerts**. Compare exact queries and equivalent coverage before adding anything.
   Edit only our entries. Preserve the owner's own searches. Check the saved list after a lost tab or
   uncertain save before retrying. Follow [web access and cleanup](../../../docs/web-access.md) on errors too.
4. **Test before saving.** Try the exact title, domain or store ID. Pair common names with a distinctive
   feature or publisher. Wait for the preview to refresh after each edit. Read every title and snippet.
   Remove unrelated results and repeated footer links, then test again. Retain known useful hits.
   For an empty preview, verify a unique identifier against the catalog and mark precision unknown until delivery.
   Keep a noisy draft pending if no precise query works. Never save an untested edit.
5. **Verify** each saved query in the expanded list after reload. Record the product, query, date and
   relevant and unrelated counts. Only then copy its changed source values from `now` into `sources`.
   Keep unresolved work in `pending`. If the register is missing, rebuild coverage from the list and sources
   before adding anything. Leave ownership unknown until verified.

At `next_review`, check all managed entries, apply the private trial's measure and set the next weekly read.
Report coverage, noise, evidence and remaining gaps in the Mac ledger. Track the expected lift under
`okr:new:apps/product-mentions` until the growth review assigns it. Use each business's own goal for follow-up work.
