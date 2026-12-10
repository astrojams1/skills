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

So a pick at 60 or more matches the detector's fails, and 55 is the judge's guessing level. A public-domain Lincoln
letter scored 0.2% on the detector, so it does tell people from AI on short text. The open model
`fakespot-ai/roberta-base-ai-text-detection-v1` rated every draft human and is no use here.

The weekly audit re-checks this; change `FAIL_AT` only from its results.
