#!/usr/bin/env python3
"""The committed Pipsqueak warm-lead profile stays an inactive template (warm-lead-followup references/apps.md).

The repository is public. The live mailbox, team addresses and sending authority live only in the private
deployment ledger, so the profile in Git leaves them unset.
Set WARM_LEAD_PROFILE=<path> to check another copy.
"""
import json
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE = Path(os.environ.get("WARM_LEAD_PROFILE", ROOT / "skills/warm-lead-followup/assets/pipsqueak.json"))


def problems(profile):
    found = []
    if profile.get("active") is not False:
        found.append("active must be false: the committed profile is inactive")
    unset = {
        "mailbox": profile.get("mailbox"),
        "outreach_owner.email": (profile.get("outreach_owner") or {}).get("email"),
        "coordinator.email": (profile.get("coordinator") or {}).get("email"),
        "action_authority.source": (profile.get("action_authority") or {}).get("source"),
    }
    for field, value in unset.items():
        if value is not None:
            found.append(f"{field} must be null in Git; keep the real value in the private deployment ledger")
    authority = profile.get("action_authority") or {}
    for field in ("routine_email", "calendar_invites"):
        if authority.get(field) != "configure_per_deployment":
            found.append(f"action_authority.{field} must stay \"configure_per_deployment\"; sending authority is "
                         "set only in the private deployment")
    return found


class CommittedProfile(unittest.TestCase):
    def test_profile_is_an_inactive_template(self):
        found = problems(json.loads(PROFILE.read_text(encoding="utf-8")))
        self.assertEqual(found, [], f"{PROFILE}:\n" + "\n".join(found))


if __name__ == "__main__":
    unittest.main()
