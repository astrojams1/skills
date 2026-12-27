# App voice ledger

## Versions

| version | date | change | why |
|---|---|---|---|
| 1.0.0 | 2026-12-13 | Added model trials, PCM capture, lossless mastering, audio checks, blind script review and app playback checks. | James asked for one way to make clear speech across apps after hearing thin and echoing lines in Giraffe Stretch. |
| 1.1.0 | 2026-12-13 | Flag copied speech and let timed recordings reject overlong takes. | A held F pulsed in Giraffe Stretch, and one trial kept going for over 19 minutes. |

## Lessons

| date | finding | next run |
|---|---|---|
| 2026-12-13 | Some takes swapped letters, pronounced a letter as a sound or lost a first consonant. The recognizer also missed a real hum. | Test hard words before a batch. Keep the cue separate, compare to the script, then hear the final cut. |
| 2026-12-13 | In Pipsqueak, “deer” had an extra vocal sound after 850 ms of quiet. The intended “tun” example lasted 270 ms and contained only a few bursts. Both files decoded. | Review the longest internal gaps and shortest files alongside the loudness outliers. Compare intentional sound substitutions with the practice script before accepting a correction. |
| 2026-12-13 | Children heard two Pips when we mixed natural-pitch Realtime takes with raised mini TTS takes. Both used the Coral preset and matched loudness. | Audition old and new lines back to back in play order. Lock the model, voice and pitch per character in the recording check. |
| 2026-12-13 | A clear lead-in masked repeated noise in a held consonant. Some raw takes already had that pulse. | Set the take length from the cue. Listen to the sound alone before and after editing. Retake short holds and check intentional bursts separately. |
| 2026-12-23 | In Giraffe Stretch, favoring the shortest pause made “pig start” sound like “pick start” and buried the word the child needed. | Listen to the whole question at game speed. Stress the target syllable and leave room for the last consonant before the next word. Compare with the standalone word at matched loudness. |
| 2026-12-24 | In Giraffe Stretch, a recognizer heard P for F and a vowel for L when long consonants were shortened for “Which letter makes the … sound?” | Listen again in the new sentence. A fresh F and cuts of L and R from earlier spoken phrases preserved the consonants. The independent transcript identified all ten sounds in the final questions. |
| 2026-12-27 | In Giraffe Stretch, the two games used different F, L and R takes. Extending F to fit a two-second animation added a harsh hiss. The other seven consonants had different edits. | Copy the same approved sound into both questions and adjust only the surrounding speech. Match animation to the recording. Compare the decoded samples, then listen to both questions. |
| 2026-12-27 | Copying identical samples into both Giraffe Stretch questions still stored each sound twice and let a later edit change one game. The lesson also had four redundant S and M clips. | Supersedes the copying advice above. Give each sound one bundled file and one lookup that all games and lessons use. Assemble the surrounding words at playback. Reject per-game takes at build time, then compare the samples each player actually receives. |
