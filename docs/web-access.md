# When a website blocks a task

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
