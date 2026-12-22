# Read RAM and disk measurements

## RAM

Use memory pressure, compressed memory and swap activity together. Low free RAM alone is normal.
Use `memory_pressure -Q` only to read pressure. Its free percentage differs from the Activity Monitor graph.

RSS includes shared pages and leaves out some compressed and GPU memory. Group helpers by app with their
executable paths and parent processes. Treat large processes and growth candidates as leads. Compare boot time,
PID, start time and executable identity. Never compare recycled PIDs. Compare swap counters within the same boot only.

## Disk

On this 16 GiB Mac, less than 20 GiB of free disk space is a warning. Less than 10 GiB is urgent.
These targets are local to this Mac. Check a fast fall even above them. Disk headroom helps swap, and
RAM pressure and disk space each need their own check.

If free space falls without growth in the scanned roots, inspect the current user's macOS temporary directory and
its sibling `X/com.google.Chrome.code_sign_clone`. Moving projects leaves those paths in place.
A root the scan could not measure, or could not compare with the last scan, is unknown usage, never a zero-size
deletion. APFS sharing, nested roots and snapshots keep directory sizes from adding up to exact disk use.

## Sampler setup

The sampler runs briefly every 15 minutes and does not stop processes or delete caches. The nightly agent uses its
samples for evidence. Treat fields that lack permission as unknown.

If history is missing, check the LaunchAgent and report any gaps. Leave power settings and schedules in place on
normal runs. The LaunchAgent uses an identical copy of `scripts/resources.py` at
`~/Library/Application Support/CodexResourceMaintenance/runtime/resources.py`, which avoids launchd privacy failures on the SSD.
When the collector changes, update that copy and log its SHA-256. Check a real LaunchAgent run, since an
interactive run cannot verify launchd access.
