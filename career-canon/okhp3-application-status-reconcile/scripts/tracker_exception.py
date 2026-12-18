"""Plan the end of a display override from verified evidence. No host actions."""

from datetime import date


def _reference(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def _action(row, key, milestone, actor):
    # Only a verified crosswalk can associate a destination with this attempt.
    if row.get("key") != key or row.get("milestone") != milestone:
        return "verify_identity"
    state = row.get("state")
    if state == "uncertain":
        return "check_readback"
    if row.get("kind") == "tracker" and state in ("pending", "verified"):
        if not _reference(row.get("expected_stage")) or row.get("stage") != row["expected_stage"]:
            return "reconcile_newer_stage"
    if state == "verified":
        return "unchanged"
    if state != "pending":
        return "inspect_destination"
    if row.get("owner") != actor:
        return "handoff"
    if row.get("authorized") is not True or row.get("guarded") is not True:
        return "stage_only"
    if row.get("kind") == "record":
        return "plan_record_delta"
    if row.get("kind") != "tracker":
        return "inspect_destination"
    # The tracker already displays the approved target stage.
    return "plan_note_only"


def plan(*, key, actor, override_authorized, evidence, destinations):
    """Return per-row next steps for one pending override. Never submit or write."""
    if not (isinstance(key, list) and len(key) == 6 and all(map(_reference, key))
            and _reference(actor) and isinstance(evidence, dict)
            and isinstance(destinations, dict) and destinations
            and all(_reference(k) and isinstance(v, dict) for k, v in destinations.items())):
        raise ValueError("Expected an exact attempt, actor, evidence and named destinations")
    if override_authorized is not True:
        return {"state": "verify_override"}
    if evidence.get("key") != key:
        return {"state": "verify_identity"}
    kind = evidence.get("kind")
    if kind == "draft":
        return {"state": "waiting"}
    if kind == "closed_unsubmitted":
        return {"state": "review_closure"}
    milestone = evidence.get("milestone")
    if kind not in ("exact_receipt", "portal_submitted") or not _reference(milestone):
        return {"state": "verify_attempt"}
    submitted = evidence.get("submitted_on")
    if submitted is not None and (not isinstance(submitted, str)
                                  or date.fromisoformat(submitted).isoformat() != submitted):
        raise ValueError("Invalid submission date")
    actions = {name: _action(row, key, milestone, actor)
               for name, row in destinations.items()}
    complete = all(value == "unchanged" for value in actions.values())
    return {"state": "resolved" if complete else "reconciling",
            "milestone": milestone, "submitted_on": submitted, "actions": actions}
