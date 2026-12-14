"""Plan one handoff from reconciled evidence. No reservation or external I/O."""
import json
import sys


def key(value):
    return isinstance(value, str) and value.strip() == value and bool(value)


def keys(values):
    return (isinstance(values, list) and all(key(x) for x in values)
            and len(set(values)) == len(values))


def decide(record):
    """Do not infer complete coverage, authority or a successful attempt."""
    if not isinstance(record, dict):
        raise ValueError("Expected a checkpoint")
    pool, target, worker, revision = (
        record.get(k) for k in ("pool", "target", "worker", "revision")
    )
    if not all(map(key, (pool, target, worker, revision))):
        raise ValueError("Missing or invalid checkpoint key")

    def plan(decision, reason):
        return {"target": target, "decision": decision, "reason": reason}

    attempt = record.get("attempt")
    if record.get("identity_verified") is not True:
        return plan("hold", "verify_identity")
    if attempt == "confirmed":
        if record.get("reconciled") is True:
            return plan("stop", "already_reconciled")
        return plan("reconcile", "confirmed")
    if attempt != "clear":
        return plan("hold", "verify_attempt")
    snapshot = record.get("capacity")
    same_view = (isinstance(snapshot, dict) and snapshot.get("pool") == pool
                 and snapshot.get("revision") == revision)
    active = snapshot.get("active") if same_view else None
    pending = record.get("pending")
    if any(isinstance(group, list) and target in group for group in (active, pending)):
        return plan("hold", "verify_attempt")
    if record.get("posting") == "closed":
        return plan("stop", "closed")
    queue = record.get("priority")
    if not keys(queue) or not queue or queue[0] != target:
        return plan("hold", "verify_priority")

    if not same_view or snapshot.get("complete") is not True:
        return plan("hold", "refresh_capacity")
    limit, count = snapshot.get("limit"), snapshot.get("count")
    if (type(limit) is not int or limit <= 0 or type(count) is not int
            or not keys(active) or count != len(active) or count > limit):
        return plan("hold", "resolve_count")
    if pending != []:
        return plan("hold", "check_pending")
    if count == limit:
        return plan("wait", "full")
    if record.get("posting") != "open":
        return plan("hold", "verify_posting")
    claim = record.get("claim")
    if (not isinstance(claim, dict) or claim.get("exclusive") is not True
            or any(claim.get(k) != record[k]
                   for k in ("pool", "target", "worker", "revision"))):
        return plan("hold", "verify_owner")

    review = record.get("review")
    if (not isinstance(review, dict) or review.get("revision") != revision
            or review.get("target") != target or review.get("pool") != pool):
        return plan("hold", "refresh_review")
    for gate in ("eligible", "file_verified", "answers_verified", "authorized", "agreements"):
        if review.get(gate) is not True:
            return plan("hold", "check_" + gate)
    return plan("handoff", "recheck_at_action")


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate checkpoint fields")
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(decide(json.load(sys.stdin, object_pairs_hook=unique_fields))))
    except (ValueError, RecursionError):
        sys.exit("Invalid checkpoint. Hold and verify the input.")
