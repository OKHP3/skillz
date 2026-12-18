"""Replay supplied observations in order. No portal access or submission authority."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Observation:
    scope: str  # employer tenant and candidate account
    draft: str  # requisition, route and attempt
    stage: str  # changed, review or final
    version: str | None = None  # verified version identifier, never a raw label
    contact_matches: bool = False
    history_matches: bool = False
    answers_match: bool = False
    agreement_scope_matches: bool = False


def assess(scope, approved, observations):
    """Assess one account's outstanding drafts from oldest to latest observation."""
    if not _key(scope) or not approved or not all(
        _key(k) and _key(v) for k, v in approved.items()
    ):
        raise ValueError("Supply a scope and one approved version per distinct draft")
    states = dict.fromkeys(approved, "unchecked")
    mismatches = {}
    correlated = False

    def expire_checks():
        # Preserve direct evidence. Previously verified siblings need fresh review.
        for draft, state in states.items():
            if state != "mismatch":
                states[draft] = "recheck"

    previous = None
    for event in observations:
        if event.scope != scope or event.draft not in approved:
            raise ValueError("Keep observations inside the supplied draft inventory")
        if event.stage not in ("changed", "review", "final"):
            raise ValueError("Unknown observation stage")
        key = event.draft
        if correlated and (key != previous or event.stage == "changed"):
            expire_checks()
        previous = key
        if event.stage == "changed":
            states[key] = "recheck"
            continue
        if not _key(event.version):
            states[key] = "ambiguous"
            continue
        if event.version != approved[key]:
            seen = mismatches.setdefault(event.version, set())
            seen.add(key)
            if len(seen) >= 2:
                correlated = True
                expire_checks()
            states[key] = "mismatch"
        elif event.stage != "final":
            states[key] = "recheck"
        elif all(flag is True for flag in (
            event.contact_matches, event.history_matches, event.answers_match,
            event.agreement_scope_matches,
        )):
            states[key] = "verified_selection_and_fields"
        else:
            states[key] = "check_fields"

    return {
        "correlated": correlated,
        "observed_mismatches": sorted(set().union(*mismatches.values())),
        "drafts": states,
    }


def _key(value):
    return isinstance(value, str) and bool(value.strip())
