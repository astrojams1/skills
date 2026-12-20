# Calibration

2026-12-09, the first run. A judge (Sonnet, fresh, no context) saw four of James's real emails and one draft, shuffled.
The same drafts were scored on solvely.ai's free detector (headline AI possibility, ZeroGPT engine on the free plan).

| Draft | Detector | Judge's pick | Judge's confidence |
|---|---|---|---|
| Feature list plus value pitch | not scored | the draft | 75 |
| "Warm" rewrite with "the interesting part is what comes next" | 78% (James) | the draft | 80 |
| Short casual rewrite, "so I perked up when you came on" | 87% (James) | the draft | 62 |
| "Hey Allison, I saw you on the news tonight. Im in Summerlin..." | 0.3% | the draft | 55 |
| "Watched the News 3 thing tonight. Jinjin and I do apps..." | about 1% | a real email | 45 |
| Control: five real emails, no draft | n/a | a real email | 55 |
| Cold note with a career line ("I was a designer and PM in silicon valley for 15 years...") | 99.8% | the draft, twice | 60, 55 |
| Same facts, looser ("Me and my wife came from tech, I was a designer/PM in the bay area...") | 2% | the draft once, a real email once | 55, (missed) |

These examples set the first cutoff at 60. The weekly audit can change it. Read the current value from
`FAIL_AT` in the lineup script. One control letter scored 0.2%. That single result cannot establish accuracy
on short notes. The open model
`fakespot-ai/roberta-base-ai-text-detection-v1` rated every draft human and is no use here.

Lineups now share one layout (hard wraps removed, 1.1.0): a judge named Gmail's hard wrapping as a tell before that.

The weekly audit re-checks this; change `FAIL_AT` only from its results.

## December 12 control check

The cutoff is still 55. Three held-out personal emails each appeared twice among four other real emails. No
held-out item was selected at the cutoff, though judges confidently picked a different real message in three
of six trials. Two deliberately generic pitches were each caught twice. Each lineup had a fresh Astra 6.3 judge.
These small controls test the procedure. They cannot estimate an error rate on business mail.
The sample pool still lacks verified examples of James writing a cold business ask. Include those when authorship
is known. Keep private messages out of this repository and generated drafts out of the reference set.

## December 20 control check

The cutoff stays 55. Fresh Astra 6.3 judges saw three held-out personal emails twice each among four other real
emails, and two generic pitches twice each.

| Control | Tested | Result at 55 | Result at 60 |
|---|---|---|---|
| Held-out real email picked (false alarm) | 6 | 0 | 0 |
| Generated pitch not caught (miss) | 4 | 0 | 0 |

The generic pitches are easy cases, so this says little about misses on careful drafts.

One reference sample draws confident picks. Judges named it at 76 or more in three of the six all-real lineups. In the
162 judged lineups saved on the Mac, it appeared in 73 and was picked at 55 or more in 31. The draft was caught in 24 of
those 73 (33%) and in 60 of the 89 without it (67%). Lineups choose samples by form, so the two groups are not a
controlled comparison, but a decoy can let a weak draft pass. Who typed that sample is not verified.
