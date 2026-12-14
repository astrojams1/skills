# App voice ledger

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-12-13 | Added model trials, PCM capture, lossless mastering, audio checks, blind script review and app playback checks. | James asked for one way to make clear speech across apps after hearing thin and echoing lines in Giraffe Stretch. |

## Lessons

| date | finding | next run |
|---|---|---|
| 2026-12-13 | Some takes swapped letters, pronounced a letter as a sound or lost a first consonant. The recognizer also missed a real hum. | Test hard words before a batch. Keep the cue separate, compare to the script, then hear the final cut. |
| 2026-12-13 | In Pipsqueak, “deer” had an extra vocal sound after 850 ms of quiet. The intended “tun” example lasted 270 ms and contained only a few bursts. Both files decoded. | Review the longest internal gaps and shortest files alongside the loudness outliers. Compare intentional sound substitutions with the practice script before accepting a correction. |
| 2026-12-13 | Children heard two Pips when we mixed natural-pitch Realtime takes with raised mini TTS takes. Both used the Coral preset and matched loudness. | Audition old and new lines back to back in play order. Lock the model, voice and pitch per character in the recording check. |
