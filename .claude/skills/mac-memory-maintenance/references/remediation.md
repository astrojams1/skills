# Evidence-based remedies

## RAM

Find pressure episodes and the app families that grew. Compare process count, per-process growth, compression and
same-boot swap rates. A bigger workload, many chats or tabs, GPU or model memory and a leak each need a different
remedy.

Inspect exact executables, parents, service ownership, open files and sockets, and related active jobs. Read app or
chat status when you can. Never capture full arguments or environment variables. An idle helper may be waiting for
real requests.

A provably abandoned user-owned tool helper may get SIGTERM after you recheck its UID, PID, start time and executable
right before the signal. Wait up to 20 seconds, then check its exit and the pressure. Never force-kill; allow at most
three terminations per run, one at a time. Ambiguous candidates stay running.

Trace a helper that keeps respawning or leaking to its launcher. Fix a proven duplicate launcher, missing shutdown
hook, runaway concurrency or documented cache bound. Back up the exact configuration, make one narrow change and
check that it is valid and works. Revert a failure and stop after one failed attempt. Keep CI runners, photo exports,
sync tasks, login items and app services unless their faulty configuration is proven.

Prefer a lasting cleanup, concurrency or cache fix over nightly restarts. Check official docs before a
version-dependent change. Prepare disruptive updates or app restarts for the owner. Never quit the app hosting Codex
automatically.

## Storage

Start with the scan and its deltas, then drill into large or growing folders with bounded allocated-size
measurements. Read metadata first. Look for repeated downloads or build outputs, package caches, unbounded logs,
snapshots, backups and orphaned artifacts.

Run `python3 scripts/resources.py clean-caches` to preview, read the preview, then run it again with `--apply`. A
zero-byte result is valid.

Use a package manager's own maintenance for larger caches when it fits, such as npm cache verify or garbage
collection, or `uv cache prune`. Read the installed help or official docs first. Don't uninstall versions or
dependencies or remove offline assets without weighing the impact. Live tool servers may use npm `_npx` installs;
age alone never justifies deleting them.

**npm cache ownership.** Some entries in `/Users/astro/.npm/_cacache` were root-owned, so `npm cache verify` failed,
and noninteractive sudo is unavailable. Don't repeat a known failing verify every night. Check whether the ownership
defect persists, record the exact admin repair for the owner, and carry on. Never use `sudo npm`. Run verify again
only after ownership is fixed. Whether this defect drives disk growth is still a guess.

**Browser test leftovers.** Space Worms browser benchmarks once left hundreds of `swsim-*` profiles in `os.tmpdir()`
and Chrome code-sign app clones. To check for a repeat, resolve the current user's temp folder, measure the test
profile prefixes, and inspect the sibling `X/com.google.Chrome.code_sign_clone`.
- APFS clones share data. Never present `du` size as space you can reclaim.
- Before any action, check live executable paths, process references, open files and profile lock PIDs. Keep active
  clones and all personal browser state. Archive uncertain profile state to the SSD, verified, before removing the
  internal copy.
- Chromium's own clone cleanup helper targets only a valid six-character clone suffix. Read its current
  [source](https://chromium.googlesource.com/chromium/src/+/lkgr/chrome/browser/mac/code_sign_clone_manager.mm)
  before using it.
- The lasting fix is in the tests: SSD profiles, their own launched browser, CDP `Browser.close`, wait for exit, then
  remove only their own profile. On Chrome 155, SIGTERM and CDP close both still left a clone;
  `--disable-features=MacAppCodeSignClone` on the short-lived headless test process left none. Keep that flag scoped
  to benchmark processes. It controls update cloning, not code-signature checks. Verify with a launch, close and
  clone count. Never change global browser settings or `TMPDIR` for all apps.

Protected macOS cache folders can give incomplete `du` results, shown as a coverage warning. Don't retry privileged
scans or seek Full Disk Access just to make a run look clean. Keep the lower bound and say what the scan missed.

Reclaim browser HTTP cache only through supported maintenance, with the browser closed and the cache identity
checked. Keep cookies, sessions, passwords, history and profiles. Large app support folders and VM images are not
automatically disposable.

Inspect Codex worktrees through app artifacts and chat status. Archive only eligible inactive worktrees with the
supported tool; never delete them on disk. Histories, generated images and plugins are user data or installed tools,
not caches.

Container volumes and images, backups, snapshots, Trash and Downloads may hold valuable state. List specific
candidates and prepare their removal for the owner where data loss or restore is involved. Never blanket-prune
Docker, empty Trash or delete Time Machine or APFS snapshots unattended.

Lasting fixes include bounded logs, cache and artifact retention, repaired cleanup, removed duplicate jobs and no
repeated full downloads. Tie every change to an observed producer. Keep current outputs and ways back. Keep this
skill's own state bounded.

## Verify and record

Record the real free bytes before and after, the allocated bytes of the files removed, and deletion errors, each
apart. Concurrent writers, APFS sharing and delayed reclaim make them differ. For RAM, record pressure, compression,
swap and the target's RSS; swap may not fall at once. Check what the change affected. Only later samples prove a
lasting fix.

Keep compact `actions.jsonl` entries with time, evidence and confidence, exact target and action, backup and way
back, measurements, outcome and follow-up. Tell confirmed causes, plausible candidates and unknowns apart. Escalate a
specific open issue instead of calling the Mac fixed after one healthy snapshot.

## References

- [Apple: Activity Monitor memory usage](https://support.apple.com/en-au/guide/activity-monitor/actmntr1004/mac)
- [Apple XNU: memory pressure notifications](https://github.com/apple-oss-distributions/xnu/blob/main/doc/vm/memorystatus_notify.md)
- [OpenAI: local scheduled tasks](https://learn.chatgpt.com/docs/automations?surface=app)

## Simulator storage

Follow the simulator storage policy in `/Users/astro/AGENTS.md` and the
[simulator storage reference](/Volumes/ssd/builds/simulators/docs/storage-and-shared-qa.md) it links. Device sets
and test-clone stores must resolve to the SSD. Audit the default `~/Library/Developer/CoreSimulator/Devices`,
`XCTestDevices` and `XCPGDevices` as well as custom sets. Keep simulator logs, caches and exported runtime downloads
on the SSD where supported.

For a device-state move the owner approved:
- Avoid active jobs. Keep UUIDs, app data and stable paths, and a verified SSD rollback copy.
- Prove live boot and app access before removing the internal copy. Open the screenshot and see the app, not a boot
  logo or blank screen, and tie that check to the screenshot hash. Check open files by the original, resolved SSD and
  kept-original paths.
- Compare all original attributes exactly and keep raw before and after manifests: BSD flags (document-tracked files
  too), sticky bits and symlink times. Leave the OS-managed `com.apple.provenance` value as macOS sets it. Copy tools
  can drop these; restore them from the inactive source and compare again. `ditto` may read AppleDouble sidecars;
  keep them as files when the tree must match exactly. Any copy or hash mismatch stops the path switch.
- After rolling back a device set, check its backup again: native rediscovery can change temp-folder times.

Installed runtime images may live in the SIP-protected MobileAsset store; a mounted
`/Library/Developer/CoreSimulator/Volumes` path does not show where data sits. Never move protected assets or weaken
SIP. Check the real backing filesystem and report any internal storage left. Runtime export archives on the SSD do
not move their installed payloads.

On this Mac, CoreSimulator got EPERM on a plain SSD device set; SSD-backed APFS images work. Keep security settings,
roll back a failed live move before going on, and use image-backed storage: the image file on the SSD, its mount
checked, with separate device-set and test-clone folders inside. Before a bulk move, prove
native read and write at the destination with a disposable probe, then remove it; shell access proves nothing. Test
a mount helper with a real detach and reattach, not an already-mounted no-op. Simulator tasks run
`~/Library/Application Support/SimulatorStorage/mount.py` first; it fails closed without the SSD. Never create
replacement internal data when an image is missing.
