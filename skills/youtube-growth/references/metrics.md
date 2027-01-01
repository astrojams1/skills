# Shorts metrics and what they mean

Researched 2026-11-04. Help Center pages carry no dates, so they are cited with the day they were read. Re-check
anything older than a year before relying on it.

## The metrics

| Metric | Where | What it says | Use |
|---|---|---|---|
| **Viewed vs. swiped away** ("How many chose to view") | Studio only | Of the times the Short was shown in the feed, how often people stayed rather than swiping | The hook. Low means the first second loses people |
| **Shown in feed** | Studio only | How often it appeared in the Shorts feed | Whether it left the seed |
| **Engaged views** | Studio, Analytics API (`engagedViews`) | The old view definition, kept when public views changed | Reach, comparable across Shorts |
| **Views** | Everywhere | Since 2025-03-31 every start or replay; since 2026-08-24 the first frame, all formats | Public number only; overstates reach |
| **Average percentage viewed** | Studio, API (`averageViewPercentage`) | Watch time as a share of length; above 100% means rewatches | The middle and the loop |
| **Average view duration** | Studio, API | Seconds watched | With length, the same story |
| **Likes, comments, shares** | Studio, API | Response per view | Per 1,000 engaged views, not raw |
| **Subscribers gained** | Studio, API | Conversions to the channel | Per 1,000 engaged views |

Sources: support.google.com/youtube/answer/12942217 (Shorts metrics, read 2026-11-04);
techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted (2025-03-26);
support.google.com/youtube/answer/2991785 and the Analytics API revision history entry of 2026-08-27 (views at
first frame; Partner Program now uses "qualified Shorts views"); developers.google.com/youtube/analytics/metrics.

## What the evidence does not support

- **Fixed benchmarks.** "70–90% viewed is good" and similar figures come from tool vendors without a published
  method; YouTube publishes none.
- **The engaged-view threshold** (how many seconds count) is unpublished; blogs disagree.
- **Posting more is rewarded.** YouTube has said frequency itself is not a ranking factor (2023, dated); vendor
  studies that show faster growth with more posts are correlational. Distinct ideas at a sustainable pace win.
- **Length.** Shorts may run to 3 minutes (since 2024-10-15), but no source shows longer doing better for app
  promotion. A Short over a minute with any copyright claim is blocked worldwide (support.google.com/youtube/answer/15424877),
  one more reason for original sound.

## Compare first reads

Run `node $G/evaluate.mjs --review` for the channel. Add `--app SLUG` for one app or business.
Compare the closest examples, including misses. Looking only at videos still public hides most misses.

The report takes the first engaged view count from day 3 up to day 7 for each original Short.
It includes automatic retirements up to the moment the Short went private. It skips walkthroughs.
Check `ageHours` for a fair pair. The readings can be days apart. A missing reading stays out of the
median. Each metric has its own count. A few viewers can swing a rate.

- **Who stopped?** Compare the share who stayed past the opening (`viewedRate`) when Studio has it.
  Engaged views count stays and exclude loops. Public starts include replays, so dividing the two
  won’t recover the missing rate.
- **Who stayed?** Compare seconds and percentage watched for similar lengths. If a drop is visible,
  [check the scene](#check-a-scene). An average alone can’t locate it.
- **Who acted?** Compare shares and new subscribers per thousand engaged views. Check the counts too.
  Compare the strongest opening with the strongest business result. Which question or piece of proof
  could explain the difference?

See YouTube’s [metric definitions](https://support.google.com/youtube/answer/12220281?hl=en)
and [Shorts discovery guide](https://support.google.com/youtube/answer/11914225?co=YOUTUBE._YTVideoType%3Dshorts&hl=en),
checked 2026-12-28.

## Check a scene

When a follow-up depends on where people lost interest, run
`node $G/yt-api.mjs retention --episode ID`. Use the ID from the first reads.
This reads one video’s available history, including a Short since made private.
It leaves the registry alone. The curve can cover more days than the first read.

Find the clue, pause, change of subject or payoff in the posted cut. Compare equal spans
on either side. What was the viewer still waiting to find out? Give the time and one
possible explanation. A dip can reflect skips, exits or fewer replays.

Each point covers one percent of the film up to `endRatio`.
`watchRatio` counts plays of that part per view. Replays can push it above one.
Seconds come from the saved master via ffprobe. If missing, use the fraction.
If there are no points, check Studio or leave the shape unknown.

For a question, `node $G/yt-api.mjs comments --video VIDEO_ID --counts` separates the
channel’s own top-level comments from viewers’ comments and unknown authors. It includes
answered threads. Replies sit outside the count. Check what viewers actually chose in
Studio before calling a vote. A private video can hide its comments.

See YouTube’s [time intervals](https://developers.google.com/youtube/analytics/dimensions#elapsedVideoTimeRatio),
[watch ratios](https://developers.google.com/youtube/analytics/metrics#audienceWatchRatio)
and [dips](https://support.google.com/youtube/answer/9314415?hl=en), checked 2026-12-31.

## Read the business result

The review shows the existing verdict for each Short. Use plain `evaluate.mjs` for the numbers and actions.
The review leaves retirement, cadence and the growth plan alone.

For apps, compare first downloads in the first 72 hours with the prior week (James, 2026-11-12).
Check the source in `basis`. For a business, check visits and leads. See `assets/rules.json` for the bars.

- **Weak** means fewer than 500 public views. The run skips the lift test (James, 2026-12-03).
- **Lifted** means the result cleared the bar. For downloads, that takes at least three extra
  and two standard deviations above expectation. **No-effect** means it fell short of the bar.
- **Pending** means the window or data is still due. **Kept-on-views** means the grace period
  passed without enough business data. The lift is unknown.

Apple does not attribute downloads to a Short. Check `overlaps` for posts near the window or its baseline.
Even a lift in a quiet week is a clue. Look for a repeat before crediting the creative choice.
