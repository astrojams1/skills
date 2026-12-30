#!/usr/bin/env python3
"""Keep one unattended Mac build or simulator session inside the daily job's shared lock."""
import argparse
import fcntl
import json
import os
import signal
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

SSD = Path("/Volumes/ssd")
LOCK = SSD / "projects/app-release-daily/state/heavy.lock"
POOL = SSD / "builds/simulators"
MOUNT = "/Users/astro/Library/Application Support/SimulatorStorage/mount.py"


class Busy(Exception):
    """The command has not started. The caller can retry after the Mac settles."""


def report(event, **fields):
    fields.setdefault("at", datetime.now(timezone.utc).isoformat())
    print(json.dumps(dict(macQA=event, **fields)), file=sys.stderr, flush=True)


@contextmanager
def exclusive(path):
    with path.open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Busy(f"{path.name} in use") from None
        yield


def read(*args):
    return subprocess.check_output(args, text=True, timeout=30).strip()


def swapouts():
    for line in read("/usr/bin/vm_stat").splitlines():
        if line.startswith("Swapouts:"):
            return int(line.split()[1].rstrip("."))
    raise ValueError("missing swap counter")


def load_reason(booted=False):
    level = read("/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level")
    # A running simulator can keep the Mac at warning even when swapping
    # has stopped. Do not churn through reboots in that case.
    if level != "1" and not (booted and level == "2"):
        return f"memory pressure {level}"
    # iostat's first row is the average since boot. Sample the last second instead.
    before = swapouts()
    sample = read("/usr/sbin/iostat", "-c", "2", "-w", "1", "-n", "0").splitlines()[-1].split()
    if swapouts() != before:
        return "active swap"
    idle = int(sample[2])
    if idle < 20:  # leave two of this 10-core Mac's cores free for startup
        return f"CPU idle {idle}%"


def start_reason(*, before_boot=False):
    names = [Path(line.strip()).name for line in read("/bin/ps", "-axo", "comm=").splitlines()]
    jobs = set(names) & {"launchd_sim", "xcodebuild", "xctest"}
    # One unrelated CI worker was enough to overlap an iPad start and
    # starve its Calendar launch. A CI invocation may see its own worker.
    allowance = 1 if not before_boot or os.environ.get("GITHUB_ACTIONS") == "true" else 0
    if names.count("Runner.Worker") > allowance:
        jobs.add("CI job in progress")
    return ", ".join(sorted(jobs)) if jobs else load_reason()


def wait_ready(probe, *, after_boot=False):
    """Older QA scripts wrap this function and forward only after_boot."""
    _wait_until_quiet(probe, phase="startup" if after_boot else "build")


def _wait_until_quiet(probe, *, phase):
    # A device switch can look idle for one second while the Mac is still
    # swapping. Check the entire gap, including the time between CPU samples.
    needed = 1 if phase == "build" else 2
    last_swap = None
    until = time.monotonic() + {"build": 120, "preflight": 120, "startup": 300, "shutdown": 30}[phase]
    previous = None
    quiet = 0
    while True:
        reason = probe()
        if phase == "preflight" and not reason:
            current = swapouts()
            if last_swap is not None and current != last_swap:
                reason = "active swap between samples"
            last_swap = current
        quiet = 0 if reason else quiet + 1
        if quiet >= needed:
            return
        if reason and reason != previous:
            report("waiting", phase=phase, reason=reason)
            previous = reason
        if time.monotonic() >= until:
            reason = reason or "waiting for stable load"
            # Callers retry exit 75 automatically. A cold boot that saturated
            # the host must not trigger another cold boot on the next retry.
            if phase == "shutdown":
                report("shutdown_busy", reason=reason)
                return
            if phase == "startup":
                raise RuntimeError(f"simulator did not settle after boot ({reason})")
            raise Busy(reason)
        time.sleep(5)


def simctl(device_set, *args, timeout=120):
    route = [] if device_set == "default" else ["--set", str(POOL / "qa")]
    return subprocess.check_output(["/usr/bin/xcrun", "simctl", *route, *args],
                                   text=True, timeout=timeout)


def device_state(device_set, udid):
    devices = json.loads(simctl(device_set, "list", "devices", "-j"))["devices"]
    for rows in devices.values():
        for row in rows:
            if row["udid"] == udid and row["isAvailable"]:
                return row["state"]
    raise ValueError(f"{udid} unavailable in {device_set}")


def boot_load(device_set, udid):
    # CoreSimulator can exit while no client is connected. Check the device
    # on each sample so its disappearance cannot look like an idle Mac.
    reason = load_reason(booted=True)
    state = device_state(device_set, udid)
    if state != "Booted":
        raise RuntimeError(f"{udid} left Booted state during startup ({state})")
    return reason


def check_lease(path):
    if not path.exists():
        return
    data = json.loads(path.read_text())
    if data.get("active") or data.get("state") in ("active", "leased", "acquired"):
        pid = data.get("pid")
        if isinstance(pid, int) and pid > 0:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
        raise Busy(f"{path.stem} reserved")


def save_lease(path, record):
    pending = path.with_suffix(f".{os.getpid()}.tmp")
    pending.write_text(json.dumps(record) + "\n")
    pending.replace(path)


@contextmanager
def simulator(device_set, udid, run):
    # Some callers already hold the build lock and enter this context directly.
    _wait_until_quiet(lambda: start_reason(before_boot=True), phase="preflight")
    subprocess.run([sys.executable, MOUNT], stdout=sys.stderr, timeout=180, check=True)
    lease = POOL / "leases" / (udid + ".json")
    with exclusive(lease.with_suffix(".lock")):
        check_lease(lease)
        if device_state(device_set, udid) != "Shutdown":
            raise Busy(f"{udid} not shut down")
        record = dict(device=udid, deviceSet=device_set, runId=run, pid=os.getpid(),
                      priorState="Shutdown", active=True, at=datetime.now(timezone.utc).isoformat())
        save_lease(lease, record)
        owned = False
        try:
            report("reserved", **record)
            # The local runner hook waits here if a heavy CI suite arrives
            # during startup. Check for one that passed before we took it.
            with exclusive(LOCK.with_name("simulator-start.lock")):
                reason = start_reason(before_boot=True)
                if reason:
                    raise Busy(reason)
                simctl(device_set, "boot", udid)
                owned = True
                simctl(device_set, "bootstatus", udid, timeout=300)
                wait_ready(lambda: boot_load(device_set, udid), after_boot=True)
            yield
            # A shutdown during a burst of simulator activity left several
            # services timing out on SIGTERM. Let normal runs drain first.
            # Cancellation skips this step and cleanup rechecks ownership.
            if json.loads(lease.read_text()) == record:
                try:
                    _wait_until_quiet(lambda: load_reason(booted=True), phase="shutdown")
                except (OSError, ValueError, subprocess.SubprocessError) as error:
                    report("shutdown_load_unavailable", reason=str(error))
        finally:
            # A refused boot or changed lease could mean the device belongs
            # to someone else. Never shut it down in either case.
            if json.loads(lease.read_text()) != record:
                raise RuntimeError(f"lease changed during session for {udid}")
            if owned and device_state(device_set, udid) != "Shutdown":
                simctl(device_set, "shutdown", udid)
            state = device_state(device_set, udid)
            save_lease(lease, dict(record, active=False, finalState=state))
            if state != "Shutdown":
                raise RuntimeError(f"shutdown not verified for {udid}")
            report("restored", device=udid, run=run, state=state)


def execute(command):
    report("starting")
    child = subprocess.Popen(command, start_new_session=True)
    try:
        return child.wait()
    except BaseException:
        # Forward cancellation only to our own foreground task, before teardown.
        if child.poll() is None:
            os.killpg(child.pid, signal.SIGTERM)
            try:
                child.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()
        raise


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", type=lambda s: str(UUID(s)).upper())
    parser.add_argument("--set", choices=("default", "qa"))
    parser.add_argument("--run")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if args.command[:1] != ["--"] or len(args.command) < 2:
        parser.error("supply -- COMMAND [ARGS...]")
    if any((args.device, args.set, args.run)) and not all((args.device, args.set, args.run)):
        parser.error("simulator sessions require --device, --set and --run together")
    if not SSD.is_mount():
        raise RuntimeError("SSD unavailable")
    with exclusive(LOCK):
        if not args.device:
            wait_ready(start_reason)
            return execute(args.command[1:])
        with simulator(args.set, args.device, args.run):
            return execute(args.command[1:])


def cancel(signum, frame):
    raise SystemExit(128 + signum)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, cancel)
    signal.signal(signal.SIGHUP, cancel)
    try:
        sys.exit(main(sys.argv[1:]))
    except Busy as error:
        report("busy", reason=str(error), started=False)
        sys.exit(os.EX_TEMPFAIL)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        report("failed", reason=str(error))
        sys.exit(1)
