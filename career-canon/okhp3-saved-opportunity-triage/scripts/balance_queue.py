"""Check a reconciled queue using opaque keys and standard input only."""

import argparse
import json
import sys


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def key(value):
    return isinstance(value, str) and bool(value.strip()) and value.strip() == value


def unique(pairs):
    result = dict(pairs)
    require(len(pairs) == len(result), "Duplicate JSON property")
    return result


def balance(data):
    require(isinstance(data, dict) and set(data) == {"snapshots", "links", "roles", "actions"},
            "Expected snapshots, links, roles and actions")
    snapshots, links, roles, actions = (data[k] for k in ("snapshots", "links", "roles", "actions"))
    require(isinstance(snapshots, list) and snapshots, "Supply at least one snapshot")
    require(isinstance(links, dict) and isinstance(roles, dict) and isinstance(actions, list),
            "Expected links and roles objects and an actions array")
    seen, linked = set(), set()
    counts, unlinked = [], []
    buckets = {k: [] for k in ("confirmed", "closed_without_submission", "pending", "unresolved")}
    for snapshot in snapshots:
        require(isinstance(snapshot, dict) and set(snapshot) == {"badge", "visible"},
                "Each snapshot needs badge and visible")
        badge, visible = snapshot["badge"], snapshot["visible"]
        require(badge is None or (type(badge) is int and badge >= 0), "Invalid badge")
        require(isinstance(visible, list) and all(map(key, visible)), "Invalid listing keys")
        before = len(linked)
        for listing in visible:
            if listing in seen:
                continue
            seen.add(listing)
            require(listing in links, "Missing listing link, use null for unknown")
            role = links[listing]
            if role is None:
                unlinked.append(listing)
                continue
            require(key(role) and role in roles, "Unrecognized role key")
            if role not in linked:
                state = roles[role]
                require(key(state) and state in buckets, "Unknown role state")
                buckets[state].append(role)
                linked.add(role)
        n = len(set(visible))
        counts.append(dict(visible=n, badge_gap=None if badge is None else badge - n,
                           new_roles=len(linked) - before))
    require(set(links) == seen and set(roles) == linked, "Extraneous listing or role")
    assignments, owners, active = {}, {}, set()
    for action in actions:
        require(isinstance(action, dict) and set(action) == {"role", "owner", "task"}
                and all(map(key, action.values())), "Invalid action")
        role, owner, task = (action[k] for k in ("role", "owner", "task"))
        require(role in roles, "Unlinked action")
        pair = (role, task)
        if pair in assignments:
            require(assignments[pair] == owner, "Conflicting owners for the same task")
            continue
        assignments[pair] = owner
        active.add(role)
        owners[owner] = owners.get(owner, 0) + 1
    require(set(buckets["pending"] + buckets["unresolved"]) <= active,
            "Each pending or unresolved role needs a next action")
    return dict(snapshots=counts, distinct_listings=len(seen), unlinked=unlinked,
                distinct_roles=len(linked), roles=buckets, actions_by_owner=owners,
                distinct_actions=len(assignments), roles_with_actions=len(active))


def main():
    parser = argparse.ArgumentParser(description="Check queue arithmetic from JSON on stdin. "
                                     "See the queue balance reference for the schema.")
    parser.parse_args()
    try:
        result = balance(json.load(sys.stdin, object_pairs_hook=unique))
    except (ValueError, RecursionError):
        parser.error("Invalid queue. Check unique keys, role links, states and action owners.")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
