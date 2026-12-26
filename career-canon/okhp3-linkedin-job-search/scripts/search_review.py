"""Summarize de-identified opening decisions from stdin. No browser or file I/O."""

import json
import math
import re
import sys

DECISIONS = ("recommend", "hold", "bypass", "existing", "repost", "closed")
DEPTHS = ("details", "summary", "skipped", "unavailable")
EFFECTS = ("promote", "downgrade", "unchanged", "unavailable")
FEEDBACK = ("approve", "decline", "pending")
FIELDS = {"key", "sources", "decision", "saved", "depth", "level", "effect", "feedback"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def label(value):
    return isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", value)


def counts(values):
    return dict.fromkeys(values, 0)


def new_stats():
    return {"first_seen": 0, "verified_saves": 0, "decisions": counts(DECISIONS),
            "feedback": counts(FEEDBACK)}


def record(stats, decision, saved, feedback):
    stats["first_seen"] += 1
    stats["decisions"][decision] += 1
    stats["verified_saves"] += int(saved)
    if decision == "recommend":
        stats["feedback"][feedback] += 1


def summarize(data):
    check(isinstance(data, dict) and set(data) == {"passes", "rows"},
          "Expected passes and rows.")
    passes, rows = data["passes"], data["rows"]
    check(isinstance(passes, dict) and passes and isinstance(rows, list),
          "Define at least one pass and a list of rows.")
    overall, routes, levels = new_stats(), {}, {}
    for name, minutes in passes.items():
        check(label(name), "Use a short, neutral pass label.")
        check(minutes is None or (type(minutes) in (int, float)
              and math.isfinite(minutes) and minutes >= 0), "Invalid minutes.")
        routes[name] = {**new_stats(), "minutes": minutes, "also_seen": 0}

    seen, depth_counts, changes = set(), counts(DEPTHS), counts(EFFECTS)
    for i, row in enumerate(rows, 1):
        def require(condition, message):
            check(condition, f"Row {i}. {message}")

        require(isinstance(row, dict) and row.keys() <= FIELDS, "Unexpected fields.")
        key, sources = row.get("key"), row.get("sources")
        require(label(key) and key not in seen, "Use one opaque key per opening.")
        seen.add(key)
        require(isinstance(sources, list) and sources and
                all(label(s) and s in routes for s in sources) and
                len(set(sources)) == len(sources), "Check pass labels and overlap.")
        decision, saved = row.get("decision"), row.get("saved", False)
        feedback = row.get("feedback", "pending")
        depth, effect, level = row.get("depth"), row.get("effect"), row.get("level")
        require(decision in DECISIONS and feedback in FEEDBACK and type(saved) is bool,
                "Check decision, feedback and saved.")
        require(decision == "recommend" or (not saved and feedback == "pending"),
                "Only recommendations can have a verified save or owner decision.")
        require(depth in DEPTHS and effect in EFFECTS, "Check match depth and effect.")
        require((depth in ("skipped", "unavailable")) == (effect == "unavailable"),
                "A match effect requires an observed check.")
        require(decision != "recommend" or depth != "skipped",
                "Check match availability before recommending.")
        require(level is None or (label(level) and level.lower() != "unrated"),
                "Use a neutral match label or omit level.")
        bucket = levels.setdefault(level.lower() if level else "unrated", new_stats())
        for stats in (overall, routes[sources[0]], bucket):
            record(stats, decision, saved, feedback)
        for source in sources[1:]:
            routes[source]["also_seen"] += 1
        depth_counts[depth] += 1
        changes[effect] += 1

    for stats in [overall, *routes.values(), *levels.values()]:
        votes = stats["feedback"]
        decided = votes["approve"] + votes["decline"]
        stats["explicit_decisions"] = decided
        stats["approval_fraction"] = round(votes["approve"] / decided, 4) if decided else None
        if "minutes" in stats:
            minutes = stats["minutes"]
            stats["recommendations_per_hour"] = (
                round(stats["decisions"]["recommend"] * 60 / minutes, 2) if minutes else None)
    return {"overall": overall, "passes": routes, "match_depth": depth_counts,
            "match_effect": changes, "by_level": levels}


def distinct_keys(pairs):
    obj = {}
    for key, value in pairs:
        check(key not in obj, "Duplicate JSON field.")
        obj[key] = value
    return obj


def main():
    try:
        data = json.load(sys.stdin, object_pairs_hook=distinct_keys)
        print(json.dumps(summarize(data), indent=2, allow_nan=False))
    except (ValueError, OverflowError) as exc:
        print(f"Invalid review data. {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
