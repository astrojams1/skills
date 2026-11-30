#!/usr/bin/env python3
"""Share a marketing work queue through a private Git state branch in an attached repository."""
import argparse
import copy
import datetime as dt
import hashlib
import json
import os
import random
import re
import secrets
import subprocess
import sys
import tempfile
import time
from zoneinfo import ZoneInfo

UTC = dt.timezone.utc
LEASE = dt.timedelta(minutes=90)
TURN_WINDOW = dt.timedelta(minutes=15)
NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,170}\Z")


def utcnow():
    return dt.datetime.now(UTC)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def empty():
    return {"version": 1, "active": None, "finished": {}, "receipts": {}}


def public(active):
    if active is None:
        return None
    return {k: v for k, v in active.items() if k != "owner"}


def lease_expiry(active, now):
    expiry = now + LEASE
    for key in ("lease_until", "handoff_by"):
        if active.get(key):
            expiry = min(expiry, dt.datetime.fromisoformat(active[key]))
    return expiry.isoformat()


def request_turn(state, job, slot, now):
    """Remember one outstanding turn per job. An absent worker gets a finite first chance."""
    waiting = state.setdefault("waiting", [])
    if not any(key.partition("/")[0] == job for key in waiting):
        waiting.append(job + "/" + slot)
    active = state["active"]
    if active and active["expires"]:
        active["handoff_by"] = active["expires"]
        until = dt.datetime.fromisoformat(active["handoff_by"]) + TURN_WINDOW
    else:
        until = now + TURN_WINDOW
    state.setdefault("turn_until", until.isoformat())
    return {"status": "waiting", "next": waiting[0], "turn_until": state["turn_until"]}


def release_turn(state, now):
    if state.get("waiting"):
        state["turn_until"] = (now + TURN_WINDOW).isoformat()


def scoped_pending(record):
    return bool(record.get("pending")) and record["pending"].keys() == record.get("pending_scopes", {}).keys()


def held_effects(state):
    held = {}
    records = dict(state.get("deferred", {}))
    active = state["active"]
    if active:
        records[active["job"] + "/" + active["slot"]] = active
    for key, record in records.items():
        job, slot = key.split("/", 1)
        for effect, details in record.get("pending_scopes", {}).items():
            held[effect] = dict(details, job=job, slot=slot)
    return held


def at_local(day, clock, zone):
    # A repeated minute counts once (the earlier occurrence). A skipped minute
    # has no occurrence, like a wall-clock scheduler that never sees that time.
    local = dt.datetime.combine(day, dt.time.fromisoformat(clock), zone)
    utc = local.astimezone(UTC)
    if utc.astimezone(zone).replace(tzinfo=None) != local.replace(tzinfo=None):
        return None
    return utc


def applies(rule, day):
    if "monthdays" in rule:
        return day.day in rule["monthdays"]
    return day.weekday() in rule["days"]


def calendar_occurrence(policy, now, future):
    """Find the adjacent actual wall-clock occurrence, skipping nonexistent DST minutes."""
    zone = ZoneInfo(policy["timezone"])
    activation = dt.datetime.fromisoformat(policy["from"].replace("Z", "+00:00"))
    start = max(now, activation) if future else now
    day = start.astimezone(zone).date()
    first = activation.astimezone(zone).date()
    step = dt.timedelta(days=1 if future else -1)
    while day >= first:
        matches = []
        for rule in policy["schedule"]:
            if applies(rule, day):
                when = at_local(day, rule["at"], zone)
                if when is not None and when >= activation and (when > now) == future:
                    name = policy.get("job") or policy["id"]
                    slot = day.isoformat() + "." + rule["at"].replace(":", "")
                    matches.append((when, name + "/" + slot))
        if matches:
            return min(matches) if future else max(matches)
        day += step
    return None


def assigned_elsewhere(state, key, engine):
    """An occurrence the owner gave to one engine is never fallback or backlog for the other."""
    owner = state.get("assigned", {}).get(key)
    if owner and owner["engine"] != engine:
        return {"status": "assigned", "engine": owner["engine"], "key": key}
    return None


def calendar_turn(state, now):
    policy = state.get("protected_calendar")
    if not policy:
        return None
    previous = calendar_occurrence(policy, now, False)
    if not previous:
        return None
    at, key = previous
    retry = state.get("deferred", {}).get(key)
    served = state.get("protected_attempts", {}).get(key, [])
    engines = [engine for engine in ("claude", "codex") if engine not in served]
    assigned = state.get("assigned", {}).get(key)
    if assigned:
        engines = [engine for engine in engines if engine == assigned["engine"]]
    if (not engines or key in state["finished"] or
            retry and dt.datetime.fromisoformat(retry["retry_at"]) > now):
        return None
    return {"key": key, "at": at.isoformat(), "native_until": (at + TURN_WINDOW).isoformat(),
            "until": (at + 2 * TURN_WINDOW).isoformat(), "engines": engines}


def load_calendar(args):
    # Only the operator enrollment command needs the local private catalog.
    # The two pinned files used by hosted workers evaluate the saved policy directly.
    import marketing_due as due
    from pathlib import Path
    jobs = due.validate(json.loads(Path(args.catalog).read_text()))
    matches = [j for j in jobs if (j["id"], j["group"]) == (args.job, args.group)
               and Path(j["repo"]).resolve() == Path(args.repo).resolve()]
    if len(matches) != 1:
        raise ValueError("Protected job must be enrolled in this repository and group")
    job = matches[0]
    rules = []
    for rule in job["schedule"]:
        kind = "monthdays" if "monthdays" in rule else "days"
        rules.append({"at": rule["at"], kind: sorted(set(rule[kind]))})
    return {"job": job["id"], "timezone": job["timezone"], "from": due.instant(job["from"]).isoformat(),
            "schedule": sorted(rules, key=lambda row: json.dumps(row, sort_keys=True))}


def release_inactive(state, now):
    active = state["active"]
    if active["expires"] and dt.datetime.fromisoformat(active["expires"]) > now:
        return "busy"
    if active["pending"] and not scoped_pending(active):
        return "reconcile"
    key = active["job"] + "/" + active["slot"]
    if active["job"].startswith("supplement.") and not active["pending"]:
        state["finished"][key] = "surplus-deferred " + active["checkpoint"]
        result = "parked"
    else:
        record = {
            "checkpoint": active["checkpoint"], "attempt": active["attempt"],
            "retry_at": (now + dt.timedelta(minutes=active.get("retry_minutes", 60))).isoformat(),
        }
        if active["pending"]:
            for field in ("pending", "pending_scopes", "retry_minutes"):
                record[field] = active[field]
            if "begin_scopes" in active:
                record["begin_scopes"] = active["begin_scopes"]
        state.setdefault("deferred", {})[key] = record
        result = "deferred"
    state["active"] = None
    return result


def transition(state, args, now, new_token):
    if state["version"] >= 5:
        return transition_v5(state, args, now, new_token)
    op = args.operation
    if op == "upgrade" and args.to >= 5:
        return upgrade_v5(state, args, now)
    if op == "configure":
        return {"status": "upgrade-required", "version": state["version"]}
    return transition_legacy(state, args, now, new_token)


def transition_legacy(state, args, now, new_token):
    """Versions 1-4: one owner per group. Kept unchanged until every group runs version 5."""
    active = state["active"]
    op = args.operation
    if op == "protect-calendar":
        if state["version"] < 3:
            return {"status": "upgrade-required", "version": state["version"]}
        if state.get("protected_calendar") == args.policy:
            return {"status": "ready", "version": state["version"], "protected_calendar": args.policy}
        if active and active["expires"] and dt.datetime.fromisoformat(active["expires"]) > now:
            return {"status": "busy", "expires": active["expires"]}
        state.update(version=4, protected_calendar=args.policy)
        return {"status": "ready", "version": 4, "protected_calendar": args.policy}
    if op == "reserve":
        at = dt.datetime.fromisoformat(args.at)
        if state["version"] < 3:
            return {"status": "upgrade-required", "version": state["version"]}
        if at <= now:
            return {"status": "deadline-passed"}
        key = args.job + "/" + args.slot
        if key in state["finished"]:
            return {"status": "done"}
        old = state.get("reservation")
        if old and now < dt.datetime.fromisoformat(old["at"]) + TURN_WINDOW and dt.datetime.fromisoformat(old["at"]) < at:
            return {"status": "earlier-reservation", "reservation": old}
        slots = old["slots"] if old and dt.datetime.fromisoformat(old["at"]) == at else []
        state["reservation"] = {"at": at.isoformat(), "slots": sorted(set(slots) | {key})}
        if active and active["expires"] and dt.datetime.fromisoformat(active["expires"]) > now:
            # Existing authority lasts through the expiry already granted. Limit
            # future renewals without interrupting that worker or its effects.
            cap = max(at, dt.datetime.fromisoformat(active["expires"]))
            if not active.get("handoff_by") or dt.datetime.fromisoformat(active["handoff_by"]) > cap:
                active["handoff_by"] = cap.isoformat()
        return {"status": "reserved", "reservation": state["reservation"]}
    if op in ("assign", "unassign"):
        if state["version"] < 3:
            return {"status": "upgrade-required", "version": state["version"]}
        key = args.job + "/" + args.slot
        if key in state["finished"]:
            return {"status": "done"}
        assigned = state.setdefault("assigned", {})
        if op == "unassign":
            assigned.pop(key, None)
            if not assigned:
                state.pop("assigned")
            return {"status": "unassigned", "key": key}
        # Recording an assignment never interrupts a lease already granted.
        assigned[key] = {"engine": args.engine, "note": args.note}
        return {"status": "assigned", "key": key, **assigned[key],
                "active": public(active)}
    if op == "status":
        next_slot = None
        if state.get("protected_calendar"):
            when, key = calendar_occurrence(state["protected_calendar"], now, True)
            next_slot = {"at": when.isoformat(), "key": key}
        return {"status": "ok", "active": public(active), "finished": state["finished"],
                "deferred": state.get("deferred", {}), "held": held_effects(state), "version": state["version"],
                "waiting": state.get("waiting", []), "turn_until": state.get("turn_until"), "last_job": state.get("last_job"),
                "reservation": state.get("reservation"), "protected_calendar": state.get("protected_calendar"),
                "assigned": state.get("assigned", {}),
                "protected_window": calendar_turn(state, now), "next_protected": next_slot}
    if op == "upgrade":
        target = args.to
        if state["version"] >= target:
            return {"status": "ready", "version": state["version"]}
        if active and active["expires"] and dt.datetime.fromisoformat(active["expires"]) > now:
            return {"status": "busy", "expires": active["expires"]}
        state["version"] = target
        return {"status": "ready", "version": target}
    if op == "isolate":
        if state["version"] < 2:
            return {"status": "upgrade-required", "version": state["version"]}
        key = args.job + "/" + args.slot
        held = held_effects(state)
        details = {"scope": args.scope, "evidence": args.note}
        if args.effect in held:
            expected = dict(details, job=args.job, slot=args.slot)
            if held[args.effect] != expected:
                return {"status": "effect-held", "held": held}
            if active and (args.job, args.slot) == (active["job"], active["slot"]):
                if release_inactive(state, now) != "deferred":
                    return {"status": "busy"}
            return {"status": "isolated", "held": held}
        if not active or key != active["job"] + "/" + active["slot"] or set(active["pending"]) != {args.effect}:
            return {"status": "not-isolatable"}
        declared = active.get("begin_scopes", {}).get(args.effect)
        if declared and declared != [args.scope]:
            return {"status": "not-isolatable"}
        if active["expires"] and dt.datetime.fromisoformat(active["expires"]) > now:
            return {"status": "busy"}
        if any(item["scope"] == args.scope for item in held.values()):
            return {"status": "effect-held", "held": held}
        active.update(pending_scopes={args.effect: details}, retry_minutes=args.retry_minutes)
        release_inactive(state, now)
        return {"status": "isolated", "held": held_effects(state)}
    if op in ("park", "defer"):
        surplus = args.job.startswith("supplement.") and re.fullmatch(r"surplus\.\d+", args.slot)
        if (not active or (active["job"], active["slot"]) != (args.job, args.slot)
                or (op == "park") != bool(surplus) and not (op == "defer" and scoped_pending(active))):
            return {"status": "not-parkable" if op == "park" else "not-deferrable"}
        return {"status": release_inactive(state, now)}
    if op in ("claim", "wait"):
        key = args.job + "/" + args.slot
        if key in state["finished"]:
            return {"status": "done", "checkpoint": state["finished"][key]}
        elsewhere = assigned_elsewhere(state, key, args.engine)
        if elsewhere:
            return elsewhere
        deadline = getattr(args, "lease_until", None)
        if deadline and not args.job.startswith("supplement.") and state["version"] < 3:
            return {"status": "upgrade-required", "version": state["version"]}
        if (active and args.job.startswith("supplement.") and
                (active["job"], active["slot"]) == (args.job, args.slot) and not deadline):
            deadline = active.get("lease_until")
        if deadline and dt.datetime.fromisoformat(deadline) <= now:
            return {"status": "deadline-passed"}
        saved = state.get("deferred", {}).get(key)
        if saved and dt.datetime.fromisoformat(saved["retry_at"]) > now:
            return {"status": "deferred", "retry_at": saved["retry_at"]}
        owns_slot = bool(active and (args.job, args.slot) == (active["job"], active["slot"]))
        live = bool(active and active["expires"] and dt.datetime.fromisoformat(active["expires"]) > now)
        regular = not args.job.startswith("supplement.")
        if op == "wait":
            if state["version"] < 3 or not regular or not live or owns_slot:
                return {"status": "idle"}
            return request_turn(state, args.job, args.slot, now)
        if state["version"] >= 3:
            if live and not owns_slot and regular:
                return request_turn(state, args.job, args.slot, now)
            # A pending request may still be in flight at the provider. Only its
            # original slot can reconcile it, even during another job's turn.
            must_reconcile = owns_slot and active["pending"] and not scoped_pending(active)
            waiting = state.get("waiting", [])
            reservation = state.get("reservation")
            reserved_now = False
            turn = calendar_turn(state, now)
            preferred = bool(turn and turn["key"] == key and args.engine in turn["engines"])
            window = bool(turn and now < dt.datetime.fromisoformat(turn["until"]))
            if window and not must_reconcile:
                native = now < dt.datetime.fromisoformat(turn["native_until"])
                if not preferred or native and args.engine != "claude":
                    return {"status": "waiting", "next": turn["key"],
                            "turn_until": turn["native_until"] if native else turn["until"]}
            if reservation:
                clock = dt.datetime.fromisoformat(reservation["at"])
                reserved_now = clock <= now < clock + TURN_WINDOW
                if reserved_now and not must_reconcile and not window and (key not in reservation["slots"] or args.engine != "claude"):
                    return {"status": "waiting", "next": reservation["slots"][0],
                            "turn_until": (clock + TURN_WINDOW).isoformat()}
            if (not live and not reserved_now and not must_reconcile and not preferred and waiting and key != waiting[0]
                    and dt.datetime.fromisoformat(state["turn_until"]) > now):
                if regular:
                    return request_turn(state, args.job, args.slot, now)
                return {"status": "waiting", "next": waiting[0], "turn_until": state["turn_until"]}
        if active and (active["job"], active["slot"]) != (args.job, args.slot):
            # Only scheduled work can displace another slot. The same atomic
            # commit fences the old capability and retains its recovery record.
            if (args.job.startswith("supplement.")
                    or release_inactive(state, now) in ("busy", "reconcile")):
                return {"status": "resume-first", "job": active["job"], "slot": active["slot"]}
            active = None
        if active:
            if active["expires"] and dt.datetime.fromisoformat(active["expires"]) > now:
                return {"status": "busy", "expires": active["expires"]}
        else:
            active = {"job": args.job, "slot": args.slot, "pending": {}, "checkpoint": "", "attempt": 0}
            if saved:
                active.update({field: saved[field] for field in
                               ("checkpoint", "attempt", "pending", "pending_scopes", "begin_scopes", "retry_minutes")
                               if field in saved})
                del state["deferred"][key]
            state["active"] = active
        if deadline:
            active["lease_until"] = deadline
        elif regular:
            active.pop("lease_until", None)
        if state["version"] >= 3:
            active.pop("handoff_by", None)
            if reservation and (now >= clock + TURN_WINDOW or key in reservation["slots"]):
                state.pop("reservation")
            if args.next_slot and (not state.get("reservation") or dt.datetime.fromisoformat(deadline) <= clock):
                state["reservation"] = {"at": deadline, "slots": sorted(set(args.next_slot))}
            if regular:
                state["last_job"] = args.job
            waiting = state.get("waiting", [])
            if key in waiting:
                waiting.remove(key)
            if waiting:
                active["handoff_by"] = (now + LEASE).isoformat()
            else:
                state.pop("turn_until", None)
            if state.get("reservation"):
                boundary = dt.datetime.fromisoformat(state["reservation"]["at"])
                if boundary > now:
                    if not active.get("handoff_by") or dt.datetime.fromisoformat(active["handoff_by"]) > boundary:
                        active["handoff_by"] = boundary.isoformat()
            if state.get("protected_calendar"):
                if preferred:
                    attempts = state.get("protected_attempts", {}).get(key, [])
                    state["protected_attempts"] = {key: attempts + [args.engine]}
                boundary, _ = calendar_occurrence(state["protected_calendar"], now, True)
                if not active.get("handoff_by") or dt.datetime.fromisoformat(active["handoff_by"]) > boundary:
                    active["handoff_by"] = boundary.isoformat()
            if waiting:
                state["turn_until"] = (dt.datetime.fromisoformat(lease_expiry(active, now)) + TURN_WINDOW).isoformat()
        active.update(engine=args.engine, owner=digest(new_token), expires=lease_expiry(active, now),
                      attempt=active["attempt"] + 1)
        return {"status": "acquired", **public(active), "token": new_token, "held": held_effects(state)}
    if (not active or not secrets.compare_digest(active.get("owner", ""), digest(args.token))
            or not active["expires"] or dt.datetime.fromisoformat(active["expires"]) <= now):
        return {"status": "lost"}
    if op in ("begin", "resolve", "retry"):
        effect = args.effect
        if effect in state["receipts"]:
            return {"status": "already-resolved", "receipt": state["receipts"][effect]}
        if op == "begin":
            if active["pending"]:
                return {"status": "reconcile", "pending": active["pending"]}
            held = held_effects(state)
            if effect in held or any(details["scope"] in args.scope for details in held.values()):
                return {"status": "effect-held", "held": held}
            if held and not args.scope:
                return {"status": "scope-required", "held": held}
            active["pending"][effect] = args.note
            if args.scope:
                active["begin_scopes"] = {effect: sorted(set(args.scope))}
            result = "started"
        elif effect not in active["pending"]:
            return {"status": "unknown-effect"}
        else:
            if op == "resolve":
                state["receipts"][effect] = args.note
            del active["pending"][effect]
            active.pop("begin_scopes", None)
            active.pop("pending_scopes", None)
            active.pop("retry_minutes", None)
            result = "resolved" if op == "resolve" else "cleared-for-retry"
    elif op == "done":
        if active["pending"]:
            return {"status": "reconcile", "pending": active["pending"]}
        key = active["job"] + "/" + active["slot"]
        state["finished"][key] = args.note
        if key in state.get("assigned", {}):
            del state["assigned"][key]
            if not state["assigned"]:
                state.pop("assigned")
        state["active"] = None
        release_turn(state, now)
        return {"status": "done"}
    elif op == "yield":
        active.update(checkpoint=args.note, expires=None, owner="")
        release_turn(state, now)
        if scoped_pending(active):
            release_inactive(state, now)
            return {"status": "yielded", "deferred": True}
        return {"status": "yielded"}
    else:
        if state["version"] >= 3 and active["checkpoint"] == args.note:
            return {"status": "ok", "expires": active["expires"], "handoff_by": active.get("handoff_by")}
        active["checkpoint"] = args.note
        result = "ok"
    active["expires"] = lease_expiry(active, now)
    return {"status": result, "expires": active["expires"], "handoff_by": active.get("handoff_by")}


# ---------------------------------------------------------------------------
# Version 5: one lease per job, any number of engines.
#
# Every job in a group has its own lane. Independent jobs never wait for each
# other; two workers can never hold the same job at once. Within a lane the
# newest scheduled occurrence replaces an older idle one and inherits its
# checkpoint, so missed runs never pile up as backlog. Outward actions are
# fenced per business object across jobs, slots and engines. A job may name a
# primary engine that gets a short first-access window for each occurrence;
# after it any registered engine can take the work. Engines are plain names.
# ---------------------------------------------------------------------------
V5_LEASE = dt.timedelta(minutes=45)
HANDOFF = dt.timedelta(minutes=15)
CARRY = 3
CLOCK_SLOT = re.compile(r"\d{4}-\d{2}-\d{2}\.\d{4}\Z")
SURPLUS_SLOT = re.compile(r"surplus\.(\d{1,11})\Z")
ISSUE_SLOT = re.compile(r"issue\.\d+\.(\d+)\Z")
ENGINE = re.compile(r"[a-z][a-z0-9-]{0,31}\Z")
LEGACY_KEYS = ("active", "deferred", "waiting", "turn_until", "last_job", "reservation",
               "protected_calendar", "protected_attempts")


def iso(value):
    return dt.datetime.fromisoformat(value)


def lane_of(job, slot):
    """Each event is its own lane; each clock or surplus job is one lane."""
    return job + "/" + slot if slot.startswith("issue.") else job


def slot_order(slot):
    match = SURPLUS_SLOT.fullmatch(slot)
    if match:
        return (1, int(match[1]), "")
    return (0 if CLOCK_SLOT.fullmatch(slot) else 2, 0, slot)


def newer(slot, than):
    """Only clock and surplus occurrences of one job replace each other."""
    a, b = slot_order(slot), slot_order(than)
    return a[0] == b[0] and a[0] < 2 and a > b


def slot_instant(slot, timezone):
    if CLOCK_SLOT.fullmatch(slot):
        local = dt.datetime.strptime(slot, "%Y-%m-%d.%H%M").replace(tzinfo=ZoneInfo(timezone))
        return local.astimezone(UTC)
    match = SURPLUS_SLOT.fullmatch(slot) or ISSUE_SLOT.fullmatch(slot)
    return dt.datetime.fromtimestamp(int(match[1]), UTC) if match else None


def live(lease, now):
    return bool(lease and lease.get("expires") and iso(lease["expires"]) > now)


def live_owners(state, now):
    return {lease["owner"] for lease in state["leases"].values() if live(lease, now)}


def v5_expiry(lease, now):
    expiry = now + V5_LEASE
    for key in ("lease_until", "handoff_by"):
        if lease.get(key):
            expiry = min(expiry, iso(lease[key]))
    return expiry.isoformat()


def v5_public(lease):
    return {k: v for k, v in lease.items() if k != "owner"}


def v5_held(state, now):
    owners = live_owners(state, now)
    return {effect: {"job": rec["job"], "slot": rec["slot"], "scopes": rec["scopes"], "note": rec["note"],
                     "in_progress": bool(rec.get("owner")) and rec["owner"] in owners}
            for effect, rec in state["effects"].items()}


def job_reconcile(state, job, now):
    """A job's own unresolved actions that its next owner must settle before acting again:
    every action without a named object, and any action left by an earlier owner."""
    owners = live_owners(state, now)
    return sorted(effect for effect, rec in state["effects"].items()
                  if rec["job"] == job.removeprefix("supplement.")
                  and (not rec["scopes"] or rec.get("owner") not in owners))


def bounded(text):
    return text if len(text) <= 2048 else text[:2045] + "..."


def supersede(state, lease, by_slot):
    """Close an idle older occurrence and hand its notes to the newer one."""
    key = lease["job"] + "/" + lease["slot"]
    note = "superseded by " + by_slot + (": " + lease["checkpoint"] if lease.get("checkpoint") else "")
    state["finished"][key] = bounded(note)
    carry = list(lease.get("carryover", []))
    if lease.get("checkpoint"):
        carry.append({"slot": lease["slot"], "checkpoint": lease["checkpoint"]})
    state.get("assigned", {}).pop(key, None)
    return carry[-CARRY:]


def tidy_assigned(state):
    if "assigned" in state and not state["assigned"]:
        del state["assigned"]


def upgrade_v5(state, args, now):
    active = state.get("active")
    if active and active["expires"] and iso(active["expires"]) > now:
        return {"status": "busy", "expires": active["expires"]}
    leases, effects = {}, {}
    records = [tuple(key.split("/", 1)) + (record,) for key, record in state.get("deferred", {}).items()]
    if active:
        records.append((active["job"], active["slot"], active))
    for job, slot, record in records:
        scoped = record.get("pending_scopes", {})
        declared = record.get("begin_scopes", {})
        for effect, note in record.get("pending", {}).items():
            if effect in scoped:
                scopes, note = [scoped[effect]["scope"]], scoped[effect].get("evidence", note)
            else:
                scopes = declared.get(effect, [])
            effects[effect] = {"job": job.removeprefix("supplement."), "slot": slot,
                               "scopes": sorted(set(scopes)), "note": note, "owner": ""}
    for job, slot, record in sorted(records, key=lambda row: (lane_of(row[0], row[1]), slot_order(row[1]))):
        lane = lane_of(job, slot)
        carry = supersede(state, leases[lane], slot) if lane in leases else []
        lease = {"job": job, "slot": slot, "engine": record.get("engine", ""), "owner": "", "expires": None,
                 "checkpoint": record.get("checkpoint", ""), "attempt": record.get("attempt", 0)}
        if carry:
            lease["carryover"] = carry
        if record.get("retry_at") and iso(record["retry_at"]) > now:
            lease["retry_at"] = record["retry_at"]
        leases[lane] = lease
    for key in LEGACY_KEYS:
        state.pop(key, None)
    state.update(version=5, leases=leases, effects=effects)
    policy = state.setdefault("policy", {})
    for job in args.job:
        policy[job] = {"primary": args.primary, "grace_minutes": args.grace_minutes, "timezone": args.timezone}
    if not policy:
        del state["policy"]
    tidy_assigned(state)
    return {"status": "ready", "version": 5, "leases": {k: v5_public(v) for k, v in leases.items()},
            "held": v5_held(state, now), "policy": state.get("policy", {})}


def transition_v5(state, args, now, new_token):
    op = args.operation
    state.setdefault("leases", {})
    state.setdefault("effects", {})
    if op == "status":
        return {"status": "ok", "version": 5, "leases": {k: v5_public(v) for k, v in state["leases"].items()},
                "held": v5_held(state, now), "finished": state["finished"],
                "policy": state.get("policy", {}), "assigned": state.get("assigned", {})}
    if op == "upgrade":
        return {"status": "ready", "version": state["version"]}
    if op in ("protect-calendar", "reserve", "isolate", "park", "defer"):
        # Separate lanes and automatic object holds replace these version 3-4 tools.
        return {"status": "not-needed", "version": 5}
    if op == "wait":
        return {"status": "idle"}
    if op == "configure":
        policy = state.setdefault("policy", {})
        if args.primary == "none":
            policy.pop(args.job, None)
        else:
            policy[args.job] = {"primary": args.primary, "grace_minutes": args.grace_minutes,
                                "timezone": args.timezone}
        if not policy:
            del state["policy"]
        return {"status": "configured", "job": args.job, "policy": state.get("policy", {}).get(args.job)}
    if op in ("assign", "unassign"):
        key = args.job + "/" + args.slot
        if key in state["finished"]:
            return {"status": "done"}
        assigned = state.setdefault("assigned", {})
        if op == "unassign":
            assigned.pop(key, None)
            tidy_assigned(state)
            return {"status": "unassigned", "key": key}
        # Recording an assignment never interrupts a lease already granted.
        assigned[key] = {"engine": args.engine, "note": args.note}
        return {"status": "assigned", "key": key, **assigned[key]}
    if op == "claim":
        return claim_v5(state, args, now, new_token)
    lease = next((item for item in state["leases"].values()
                  if item["owner"] and secrets.compare_digest(item["owner"], digest(args.token))), None)
    if not live(lease, now):
        return {"status": "lost"}
    effects, owner = state["effects"], lease["owner"]
    job = lease["job"].removeprefix("supplement.")
    if op == "begin":
        effect = args.effect
        if effect in state["receipts"]:
            return {"status": "already-resolved", "receipt": state["receipts"][effect]}
        held = v5_held(state, now)
        if effect in effects:
            if effects[effect]["job"] == job:
                return {"status": "reconcile", "pending": {effect: held[effect]}}
            return {"status": "effect-held", "held": held}
        # One open action per owner at a time, and a batch with unknown targets blocks its own job.
        # An earlier owner's action on named objects only holds those objects.
        unsettled = [e for e, rec in effects.items()
                     if rec.get("owner") == owner or rec["job"] == job and not rec["scopes"]]
        if unsettled:
            return {"status": "reconcile", "pending": {e: held[e] for e in sorted(set(unsettled))}}
        scopes = sorted(set(args.scope))
        owners = live_owners(state, now)
        if scopes:
            if any(set(rec["scopes"]) & set(scopes) or not rec["scopes"] and rec.get("owner") in owners
                   for rec in effects.values()):
                return {"status": "effect-held", "held": held}
        elif effects:
            return {"status": "scope-required", "held": held}
        effects[effect] = {"job": job, "slot": lease["slot"], "scopes": scopes, "note": args.note, "owner": owner}
        result = "started"
    elif op in ("resolve", "retry"):
        effect = args.effect
        if effect in state["receipts"]:
            return {"status": "already-resolved", "receipt": state["receipts"][effect]}
        rec = effects.get(effect)
        if not rec or rec["job"] != job:
            return {"status": "unknown-effect"}
        if rec.get("owner") and rec["owner"] != owner and rec["owner"] in live_owners(state, now):
            return {"status": "effect-held", "held": v5_held(state, now)}
        if op == "resolve":
            state["receipts"][effect] = args.note
        del effects[effect]
        result = "resolved" if op == "resolve" else "cleared-for-retry"
    elif op == "done":
        unsettled = sorted(set([e for e, rec in effects.items() if rec.get("owner") == owner]
                               + [e for e, rec in effects.items() if rec["job"] == job and not rec["scopes"]]))
        if unsettled:
            held = v5_held(state, now)
            return {"status": "reconcile", "pending": {e: held[e] for e in unsettled}}
        key = lease["job"] + "/" + lease["slot"]
        state["finished"][key] = args.note
        del state["leases"][lane_of(lease["job"], lease["slot"])]
        state.get("assigned", {}).pop(key, None)
        tidy_assigned(state)
        return {"status": "done", "held": v5_held(state, now)}
    elif op == "yield":
        for rec in effects.values():
            if rec.get("owner") == owner:
                rec["owner"] = ""
        lease.update(checkpoint=args.note, expires=None, owner="")
        lease.pop("handoff_by", None)
        if args.retry_minutes:
            lease["retry_at"] = (now + dt.timedelta(minutes=args.retry_minutes)).isoformat()
        return {"status": "yielded", "retry_at": lease.get("retry_at")}
    else:
        if lease["checkpoint"] == args.note:
            # Repeating a checkpoint is not progress and never extends the lease.
            return {"status": "ok", "expires": lease["expires"], "handoff_by": lease.get("handoff_by")}
        lease["checkpoint"] = args.note
        result = "ok"
    lease["expires"] = v5_expiry(lease, now)
    return {"status": result, "expires": lease["expires"], "handoff_by": lease.get("handoff_by")}


def claim_v5(state, args, now, new_token):
    job, slot, engine = args.job, args.slot, args.engine
    key, lane = job + "/" + slot, lane_of(job, slot)
    if key in state["finished"]:
        return {"status": "done", "checkpoint": state["finished"][key]}
    owner = state.get("assigned", {}).get(key)
    if owner and owner["engine"] != engine:
        return {"status": "assigned", "engine": owner["engine"], "key": key}
    deadline = getattr(args, "lease_until", None)
    if deadline and iso(deadline) <= now:
        return {"status": "deadline-passed"}
    prefix = job + "/"
    later = [k[len(prefix):] for k in state["finished"] if k.startswith(prefix) and newer(k[len(prefix):], slot)]
    current = state["leases"].get(lane)
    if current and newer(current["slot"], slot):
        later.append(current["slot"])
    if later:
        return {"status": "superseded", "by": max(later, key=slot_order)}
    resuming = bool(current and current["slot"] == slot)
    if resuming and live(current, now) and secrets.compare_digest(current["owner"], digest(new_token)):
        # Repeating a claim with the saved token file returns the lease it already holds.
        return {"status": "acquired", **v5_public(current), "token": new_token, "held": v5_held(state, now),
                "reconcile": job_reconcile(state, job, now)}
    policy = state.get("policy", {}).get(job)
    if policy and engine != policy["primary"] and not (resuming and current.get("attempt")):
        start = slot_instant(slot, policy["timezone"])
        until = start + dt.timedelta(minutes=policy["grace_minutes"]) if start else None
        if until and now < until:
            return {"status": "not-yet", "primary": policy["primary"], "until": until.isoformat()}
    if live(current, now):
        if not resuming and not current.get("handoff_by"):
            # A newer occurrence asks an older live run of the same job to hand
            # over soon. The old owner keeps at most 15 more minutes.
            current["handoff_by"] = min(iso(current["expires"]), now + HANDOFF).isoformat()
            current["expires"] = current["handoff_by"]
        return {"status": "busy", "engine": current["engine"], "slot": current["slot"],
                "expires": current["expires"], "retry_at": current.get("handoff_by") or current["expires"]}
    if resuming and current.get("retry_at") and iso(current["retry_at"]) > now:
        return {"status": "deferred", "retry_at": current["retry_at"]}
    if resuming:
        lease = current
        lease.pop("retry_at", None)
        lease.pop("handoff_by", None)
    else:
        carry = supersede(state, current, slot) if current else []
        lease = {"job": job, "slot": slot, "checkpoint": "", "attempt": 0}
        if carry:
            lease["carryover"] = carry
        state["leases"][lane] = lease
    if deadline:
        lease["lease_until"] = deadline
    else:
        lease.pop("lease_until", None)
    lease.update(engine=engine, owner=digest(new_token), attempt=lease["attempt"] + 1)
    lease["expires"] = v5_expiry(lease, now)
    return {"status": "acquired", **v5_public(lease), "token": new_token, "held": v5_held(state, now),
            "reconcile": job_reconcile(state, job, now)}


class GitState:
    def __init__(self, repo, group):
        self.repo = repo
        self.ref = "refs/heads/marketing-coordination-v1-" + group

    def git(self, *args, data=None, check=True):
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
        p = subprocess.run(["git", "-C", self.repo, *args], input=data, text=True,
                           capture_output=True, env=env, timeout=60)
        if check and p.returncode:
            raise RuntimeError("Git failed during " + args[0] + "; check the repository and origin access")
        return p

    def head(self):
        out = self.git("ls-remote", "--refs", "origin", self.ref).stdout.split()
        return out[0] if out else ""

    def snapshot(self, head):
        if not head:
            return empty()
        if self.git("cat-file", "-e", head, check=False).returncode:
            self.git("fetch", "--no-write-fetch-head", "--no-tags", "origin", self.ref)
        state = json.loads(self.git("show", head + ":state.json").stdout)
        if state["version"] not in (1, 2, 3, 4, 5):
            raise RuntimeError("Unsupported coordinator state")
        return state

    def read(self, head):
        state = self.snapshot(head)
        parent = state.pop("archive", "")
        while parent:
            archive = self.snapshot(parent)
            for key in ("finished", "receipts"):
                state[key].update(archive[key])
            parent = archive.get("archive", "")
        return state

    def encode(self, head, state):
        # Cloud connectors submit one file with a blob-SHA precondition. Keep
        # that file small while preserving every receipt in reachable commits.
        previous = self.snapshot(head)
        payload = state.copy()
        if previous.get("archive"):
            payload["archive"] = previous["archive"]
            old = self.read(previous["archive"])
            for key in ("finished", "receipts"):
                payload[key] = {k: v for k, v in state[key].items() if k not in old[key]}
        encode = lambda data: json.dumps(data, separators=(",", ":"), sort_keys=True)
        if head and len(encode(payload)) > 4096 and (previous["receipts"] or previous["finished"]):
            payload["archive"] = head
            for key in ("finished", "receipts"):
                prior = self.read(head)[key]
                payload[key] = {k: v for k, v in state[key].items() if k not in prior}
        return encode(payload)

    def publish(self, head, state):
        blob = self.git("hash-object", "-w", "--stdin", data=self.encode(head, state)).stdout.strip()
        config = self.git("hash-object", "-w", "--stdin", data='{"git":{"deploymentEnabled":false}}\n').stdout.strip()
        entries = f"100644 blob {blob}\tstate.json\n100644 blob {config}\tvercel.json\n"
        tree = self.git("mktree", data=entries).stdout.strip()
        parent = ["-p", head] if head else []
        commit = self.git("-c", "user.name=Marketing scheduler", "-c", "user.email=scheduler@localhost",
                          "commit-tree", tree, *parent, "-m", "[skip ci] Advance marketing run state").stdout.strip()
        try:
            result = self.git("push", "--porcelain",
                              "--force-with-lease=" + self.ref + ":" + head, "origin",
                              commit + ":" + self.ref, check=False)
            if not result.returncode:
                return True
        except subprocess.TimeoutExpired:
            pass
        current = self.head()
        if current == commit:
            return True
        if current and current != head:
            # An acknowledgement can be lost even when a later writer already advanced the ref.
            self.read(current)
            if self.git("merge-base", "--is-ancestor", commit, current, check=False).returncode == 0:
                return True
            return False
        raise RuntimeError("Git did not confirm the update; check write access to the coordination ref")


def claim_token(args):
    """A claim reuses its token file when one exists, so repeating the claim is safe."""
    path = getattr(args, "token_file", None)
    if args.operation == "claim" and path and os.path.exists(path):
        saved = open(path).read().strip()
        if re.fullmatch(r"[0-9a-f]{48}", saved):
            return saved
    return secrets.token_hex(24)


def seal(args, reply):
    """Write an acquired token to its private file and keep it out of the printed reply."""
    path = getattr(args, "token_file", None)
    if args.operation != "claim" or not path or reply.get("status") != "acquired":
        return reply
    folder = os.path.dirname(os.path.abspath(path))
    fd, temp = tempfile.mkstemp(dir=folder, prefix=".token-")
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(reply["token"] + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp, 0o600)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
    reply = dict(reply)
    reply.pop("token")
    reply["token_file"] = os.path.abspath(path)
    return reply


def run(args):
    store = GitState(args.repo, args.group)
    token = claim_token(args)
    for attempt in range(10):
        head = store.head()
        if args.operation == "init":
            if head:
                store.read(head)
                return {"status": "ready"}
            if store.publish("", empty()):
                return {"status": "ready"}
            continue
        if not head:
            raise RuntimeError("Group has not been initialized. Check its private origin and enrollment.")
        original = store.read(head)
        state = copy.deepcopy(original)
        reply = transition(state, args, utcnow(), token)
        if state == original or store.publish(head, state):
            return seal(args, reply)
        time.sleep(random.uniform(0.05, 0.35) * (attempt + 1))
    raise RuntimeError("Concurrent updates did not settle; retry later")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, help="Checkout with an authorized private origin")
    parser.add_argument("--group", required=True)
    ops = parser.add_subparsers(dest="operation", required=True)
    ops.add_parser("status")
    protect = ops.add_parser("protect-calendar", help="Enroll one existing schedule for timely native and fallback starts")
    protect.add_argument("--catalog", required=True)
    protect.add_argument("--job", required=True)
    upgrade = ops.add_parser("upgrade", help="Advance the schema after verifying compatible helpers on both engines")
    upgrade.add_argument("--to", type=int, choices=(2, 3, 5), default=2)
    for cmd in (upgrade,):
        cmd.add_argument("--job", action="append", default=[], help="Version 5: give this job a primary engine")
    configure = ops.add_parser("configure", help="Version 5: set or clear a job's primary engine and its head start")
    configure.add_argument("--job", required=True)
    for cmd in (upgrade, configure):
        cmd.add_argument("--primary", default="claude", help="Engine with first access to each occurrence, or none")
        cmd.add_argument("--grace-minutes", type=int, default=15)
        cmd.add_argument("--timezone", default="America/Los_Angeles", help="Zone of the job's YYYY-MM-DD.HHMM slots")
    waiter = ops.add_parser("wait", help="Request a scheduled turn without acquiring a lease")
    waiter.add_argument("--job", required=True)
    waiter.add_argument("--slot", required=True)
    waiter.add_argument("--engine", help="Caller; refuses an occurrence assigned to another engine")
    assign = ops.add_parser("assign", help="Give one exact occurrence to one engine at the owner's word")
    unassign = ops.add_parser("unassign", help="Return an assigned occurrence to ordinary shared coverage")
    for cmd in (assign, unassign):
        cmd.add_argument("--job", required=True)
        cmd.add_argument("--slot", required=True)
    assign.add_argument("--engine", required=True)
    assign.add_argument("--note", required=True, help="Whose decision and when, e.g. owner words and date")
    reserve = ops.add_parser("reserve", help="Install one upcoming native occurrence without claiming work")
    reserve.add_argument("--at", required=True)
    reserve.add_argument("--job", required=True)
    reserve.add_argument("--slot", required=True)
    ops.add_parser("init", help="Create the group state branch before enrolling workers")
    parked = ops.add_parser("park", help="Preserve an idle supplemental checkpoint and release its group")
    parked.add_argument("--job", required=True)
    parked.add_argument("--slot", required=True)
    deferred = ops.add_parser("defer", help="Queue a pending-free inactive regular slot for retry")
    deferred.add_argument("--job", required=True)
    deferred.add_argument("--slot", required=True)
    isolate = ops.add_parser("isolate", help="Hold one verified business object while its inactive slot awaits evidence")
    for field in ("job", "slot", "effect", "scope", "note"):
        isolate.add_argument("--" + field, required=True)
    isolate.add_argument("--retry-minutes", default=60, type=int)
    claim = ops.add_parser("claim")
    claim.add_argument("--job", required=True)
    claim.add_argument("--slot", required=True, help="Nominal YYYY-MM-DD.HHMM or stable event identifier")
    claim.add_argument("--engine", required=True, help="Caller name, e.g. claude, codex or gemini")
    claim.add_argument("--lease-until", help="Hard UTC-offset deadline for this ownership attempt")
    claim.add_argument("--next-slot", action="append", default=[], help="Reserve the next sibling's exact JOB/SLOT")
    claim.add_argument("--token-file", help="Private file that receives the token; repeating the claim with it is safe")
    for name in ("checkpoint", "yield", "done", "begin", "resolve", "retry"):
        cmd = ops.add_parser(name)
        source = cmd.add_mutually_exclusive_group(required=True)
        source.add_argument("--token")
        source.add_argument("--token-file", help="File written by claim --token-file")
        cmd.add_argument("--note", required=True, help="Bounded checkpoint or receipt; opaque references only")
        if name in ("begin", "resolve", "retry"):
            cmd.add_argument("--effect", required=True, help="Stable effect ID across engines, slots and retries")
        if name == "yield":
            cmd.add_argument("--retry-minutes", type=int, default=0,
                             help="Version 5: keep this occurrence for its next engine until then")
        if name == "begin":
            cmd.add_argument("--scope", action="append", default=[], help="Stable business object; repeat for each affected object")
    args = parser.parse_args(argv)
    if getattr(args, "token_file", None) and args.operation != "claim":
        try:
            args.token = open(args.token_file).read().strip()
        except OSError:
            parser.error("cannot read --token-file")
    if args.operation == "protect-calendar":
        try:
            args.policy = load_calendar(args)
        except (KeyError, ValueError, TypeError, OSError) as exc:
            parser.error("could not load the enrolled schedule: " + type(exc).__name__)
    if args.operation == "reserve":
        try:
            when = dt.datetime.fromisoformat(args.at.replace("Z", "+00:00"))
            if when.tzinfo is None or not re.fullmatch(r"\d{4}-\d{2}-\d{2}\.\d{4}", args.slot):
                raise ValueError
            args.at = when.astimezone(UTC).isoformat()
        except ValueError:
            parser.error("reserve needs an offset timestamp and an exact scheduled slot")
    if args.operation == "claim" and args.next_slot:
        if (not args.lease_until or args.job.startswith("supplement.")
                or any(not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,170}/\d{4}-\d{2}-\d{2}\.\d{4}", slot)
                       or slot.partition("/")[0] == args.job for slot in args.next_slot)):
            parser.error("--next-slot needs a sibling clock slot and a regular claim with --lease-until")
    if args.operation == "claim" and args.lease_until:
        try:
            deadline = dt.datetime.fromisoformat(args.lease_until.replace("Z", "+00:00"))
            if deadline.tzinfo is None:
                raise ValueError
        except ValueError:
            parser.error("--lease-until requires an ISO-8601 timestamp with UTC offset")
        args.lease_until = deadline.astimezone(UTC).isoformat()
    if args.operation == "claim" and re.fullmatch(r"today\.\d{4}", args.slot):
        args.slot = utcnow().astimezone(ZoneInfo("America/Los_Angeles")).date().isoformat() + args.slot[5:]
    engine = getattr(args, "engine", None)
    if engine is not None and not ENGINE.fullmatch(engine):
        parser.error("invalid engine name")
    if args.operation in ("upgrade", "configure"):
        if args.primary != "none" and not ENGINE.fullmatch(args.primary):
            parser.error("invalid primary engine")
        if not 0 <= args.grace_minutes <= 240:
            parser.error("--grace-minutes must be between 0 and 240")
        try:
            ZoneInfo(args.timezone)
        except (KeyError, ValueError):
            parser.error("unknown --timezone")
        if args.operation == "upgrade" and args.job and args.primary == "none":
            parser.error("upgrade --job needs a primary engine")
    if getattr(args, "retry_minutes", 0) and not 0 < args.retry_minutes <= 7 * 24 * 60:
        parser.error("--retry-minutes must be between 1 and 10080")
    for field in ("group", "job", "slot", "effect"):
        value = getattr(args, field, None)
        if any(not NAME.fullmatch(item) for item in (value if isinstance(value, list) else [value] if value else [])):
            parser.error("invalid " + field)
    scopes = [args.scope] if args.operation == "isolate" else getattr(args, "scope", [])
    if any(not NAME.fullmatch(scope) for scope in scopes):
        parser.error("invalid scope")
    if args.operation == "isolate":
        try:
            if args.retry_minutes < 1:
                raise ValueError
            utcnow() + dt.timedelta(minutes=args.retry_minutes)
        except (ValueError, OverflowError):
            parser.error("--retry-minutes must give a valid future retry time")
    if hasattr(args, "note") and not 0 < len(args.note.strip()) <= 2048:
        parser.error("notes must contain 1 to 2048 characters")
    return args


def main():
    args = parse_args()
    try:
        print(json.dumps(run(args)))
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError, KeyError) as exc:
        print(json.dumps({"status": "unavailable", "error": str(exc) if isinstance(exc, RuntimeError)
                          else type(exc).__name__}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
