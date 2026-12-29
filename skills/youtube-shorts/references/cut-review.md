# Check frames against the plan

Use the edit's own shot times and output settings. Start at frame zero. Each end is the first frame
outside that shot. A shot that ends at 96 shows frame 95 last. For a fade, use the edit point once
and add the start and end of the fade to `inspect`. For a single take, use beats or the whole take.

Save the plan with the episode. Use a fraction like `"30000/1001"` for a fractional rate.
Set `audio` to true for a planned track or false for none. Add taps or other quick actions to `inspect`.

```json
{
  "width": 1080, "height": 1920, "fps": 24, "frames": 192, "audio": true,
  "shots": [
    {"id": "reach", "start": 0, "end": 96},
    {"id": "catch", "start": 96, "end": 192}
  ],
  "inspect": [90, 103]
}
```

From the skill folder, use Python 3, ffmpeg and ffprobe. Give each run a fresh output path.

```sh
python3 scripts/cut-review.py /path/to/cut.mp4 /path/to/plan.json /path/to/review
```

Open `frames.html` for the pairs, cues and shot samples. Check fine detail in the master.
`review.json` ties them to the file hash, plan, stream details and largest timing offset.
The tool checks decoded frame count, size, audio tracks, length and timing from the first frame.
At half a frame of drift, a timestamp can map to a different frame. That stops the check.
If the check fails, compare the edit and the file before changing either. For footage with uneven
frame rates, use the editor's timestamps and step across each cut in the export.

Two frames can have different times and still show the same picture. Watch the whole export.
Keep the picture and sound verdicts with the existing review. A clean decode alone leaves both open.
