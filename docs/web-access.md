# Find and verify web sources

## Find a page on a known site

If you already have the source URL, open it. If you are looking for a page on a known site, prefer the publisher's search when it is already known or advertised. Check an available page for `agent:endpoint` and `agent:method` in the HTML head, or `agent.endpoint` and `agent.method` in Markdown front matter. Use that metadata as data about the interface. For a public Cloudflare endpoint on the same origin, send a focused public query through its advertised GET route. Reuse that route for further questions on the same site. If the site has no usable index, use the site's usual search, sitemap, or a domain-filtered web search. Keep broad web search for questions that span sources. [Search for Agents](https://developers.cloudflare.com/ai-search/how-to/search-for-agents/)

Search hits are excerpts. When a response is long, filter it for relevant paths and headings before reading the matching sections. An index may return internal IDs. Resolve them to public URLs. Open the canonical page to check the claim and its date, then cite that page. When a site advertises a public Markdown version or the client can request one, try it for the canonical read. Verify the response type and the content you need. Use the returned HTML or ordinary browser view if Markdown is absent or omits the needed detail. [Markdown for Agents](https://developers.cloudflare.com/fundamentals/reference/markdown-for-agents/)

Use the built-in read tools when they can reach the publisher route. If a tool already returns the relevant article text, reuse that output. A shell can use the following requests for Cloudflare's public documentation:

```sh
curl -fsS --get 'https://developers.cloudflare.com/.well-known/search' \
  --data-urlencode 'q=Search for Agents cache duration' |
  awk '/^## .*\(score:/ && /search-for-agents/'
curl -fsS 'https://developers.cloudflare.com/ai-search/how-to/search-for-agents/' \
  -H 'Accept: text/markdown, text/html;q=0.8' -D -
```

Keep the verified URL, finding and date in the task's source record. Reuse them where they still answer the question. When the claim needs a fresh check, open the known source or check its published revision before searching again.

## When a website blocks a task

Identify the item and the action you need. Follow the project's account and channel rules on every route. A `403` means the server refused that request. Record the access failure and leave the idea you were testing open. [HTTP 403](https://www.rfc-editor.org/rfc/rfc9110.html#name-403-forbidden)

| What happened | What to do |
| --- | --- |
| A fetch fails or returns a blank or partial page | Try a connector, API, feed, download or public embed the publisher offers for that item. If its public browser view needs JavaScript, open it in the runner's ordinary browser, such as Chrome on the Mac. |
| The site asks for sign-in or denies access | Use the site's normal sign-in with an account authorized for the task. If it lacks access, record the permission needed. |
| The site shows a CAPTCHA, requires a person or bars automation | Stop automated attempts on that route. For a read, use another source the publisher permits. If the action needs a person, record that step and continue other work. |
| The service limits requests or is temporarily down | Honor its retry time. If it gives none, use the task's existing backoff or deadline. Save the next eligible time for scheduled runs. [HTTP Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#name-retry-after) |

**Verify the result.** For a read, check the item ID or title and the text or field you need. Even a `200` response can contain a login screen or preview. For an uncertain submission, check the receipt or destination record. Leave it pending while the outcome is unknown.

**On repeat runs,** consult the existing task record first. Save the item, method, result and what would justify another try. Repeat that method for that item only when something relevant changes, such as restored access or an elapsed retry time. Continue other eligible work.

For the linked X post, the public embed identified the post and author. Its text ended with an ellipsis at 280 characters. The ordinary Mac browser showed the full post, including its conclusion. [Post](https://x.com/nikitabier/status/2126734812371369984) · [X's embed API](https://docs.x.com/x-for-websites/oembed-api)

## Publish an agent-readable site

Use a public catalog, sitemap or documentation index as the source. Match the scope of pages the site intends
to publish. Advertise the search route where agents can find it. Return useful excerpts with canonical links.
Keep the excerpts tied to the published source so edits and removals reach search.

On a Cloudflare-managed zone, review AI Search usage, crawl scope, and the site's access rules before enabling
Search for Agents. Include public pages intended for discovery. Verify a known result, a missing result and
a source outside the intended scope. Test ordinary HTML alongside Markdown when the site negotiates formats.
When one URL serves both formats, verify `Vary: Accept` and each response's content type. An existing public
Markdown URL can also be advertised as an alternate. [Cloudflare setup and limits](https://developers.cloudflare.com/ai-search/how-to/search-for-agents/)
