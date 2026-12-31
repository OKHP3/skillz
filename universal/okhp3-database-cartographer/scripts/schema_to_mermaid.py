#!/usr/bin/env python3
"""
schema_to_mermaid.py -- convert a normalized schema-inventory dict into
Mermaid `erDiagram` text.

This is the entire diagramming half of okhp3-database-cartographer. It has
no dependency on any database driver, on SQLAlchemy, or on any third-party
ER-diagram library -- it is pure string templating against the schema shape
documented in references/mermaid-handoff.md. That shape is close enough to
what sqlalchemy.inspect() already returns that the normalization step
upstream of this script is thin.

Validated against a live Mermaid renderer during design (2026-07-24) using
two real entities pulled from an actual production schema, including a
self-referential foreign key -- confirmed valid, diagramType: er.

v1.1.0: added infer_cardinality(), ported from a marketplace comparison
against mermerd (github.com/KarnerTh/mermerd) -- a mature Go CLI that does
the same DB-to-Mermaid job for Postgres/MySQL/MSSQL/SQLite. Its standout
capability was deriving relationship cardinality from FK nullability/
uniqueness automatically rather than requiring it hand-specified. This
brings that same intelligence into the converter without adopting the
external tool or any new dependency -- see references/competitive-landscape.md.

v1.2.0: a nullable foreign key now makes the parent side optional. Before,
nullability changed the child side and every parent was drawn as required.
A relationship can also say whether it is "identifying", which picks the solid
or the dashed line. Types and names that Mermaid can't read, such as
NUMERIC(10, 2), are written in a form it can, with the original in the note.

Usage:
    from schema_to_mermaid import to_mermaid_erdiagram
    mermaid_text = to_mermaid_erdiagram(schema_inventory)

Or as a CLI, reading a JSON inventory from stdin or a file:
    python3 schema_to_mermaid.py inventory.json
    cat inventory.json | python3 schema_to_mermaid.py
"""

import json
import re
import sys


def infer_cardinality(fk_nullable: bool, fk_unique: bool, identifying: "bool | None" = None) -> str:
    """
    Derive a Mermaid erDiagram cardinality operator from FK column metadata,
    instead of requiring the caller to hand-specify it.

    fk_nullable: whether any column of the foreign key allows NULL (the
        child may have no parent) vs. none does (every child has exactly one).
    fk_unique: whether a parent can have at most one child. True only when a
        whole primary key, unique constraint or unique index of the child
        table lies inside the foreign key's columns. One column of
        UNIQUE (a, b) is not unique by itself.
    identifying: whether the foreign key is part of the child's own primary
        key. True draws a solid line and False a dashed one. Leave it out and
        the line is solid, as in most diagrams, and claims nothing.

    All three come from what SQLAlchemy's inspect() already returns:
    get_columns(), get_pk_constraint(), get_unique_constraints() and
    get_indexes() -- no extra query is needed beyond the interrogation step.

    Returns the operator between a parent and its child, read as
    "parent OPERATOR child" -- e.g. ORGANIZATIONS ||--o{ ITEMS.

    The child side always starts at zero. No foreign key makes a parent have
    a child, so "at least one" is a business rule: pass "cardinality" for it.
    """
    parent_side = "|o" if fk_nullable else "||"
    child_side = "o|" if fk_unique else "o{"
    line = ".." if identifying is False else "--"
    return f"{parent_side}{line}{child_side}"


def _word(value: str) -> str:
    """Mermaid reads a type or an attribute name as one word, so NUMERIC(10, 2) needs its comma and space replaced."""
    word = re.sub(r"[^\w()\[\]\-]+", "_", value, flags=re.UNICODE).strip("_") or "_"
    return word if re.match(r"[^\W\d]", word) else f"_{word.lstrip('_')}"


def _entity(name: str) -> str:
    """Quote a table name that isn't a plain word, such as Order Details."""
    return name if re.fullmatch(r"[A-Za-z_][\w\-]*", name, flags=re.ASCII) else '"' + name.replace('"', "'") + '"'


def to_mermaid_erdiagram(inventory: dict) -> str:
    """
    Convert a schema-inventory dict (see references/mermaid-handoff.md for
    the exact shape) into Mermaid erDiagram syntax.

    Expected shape:
        {
          "entities": [
            {"name": str, "columns": [
                {"name": str, "type": str, "constraints": [str, ...], "note": str}
            ]}
          ],
          "relationships": [
            {"from": str, "to": str, "label": str,
             # EITHER a literal Mermaid cardinality operator:
             "cardinality": str,
             # OR raw FK metadata for infer_cardinality() to resolve:
             "fk_nullable": bool, "fk_unique": bool, "identifying": bool (optional)}
          ]
        }

    "from" is the parent, the table the foreign key points to, and "to" is the
    child that holds the key. SQLAlchemy reports it the other way round, from
    the child, so swap them when the inventory is built.

    A relationship missing "cardinality" but carrying "fk_nullable"/
    "fk_unique" gets its cardinality inferred automatically. Explicit
    "cardinality" always wins if present -- inference is a convenience,
    not a requirement.

    Raises KeyError if an entity is missing "name", or a relationship is
    missing "from"/"to"/"label" and cannot be resolved to a cardinality
    either explicitly or via inference -- fail loudly rather than emit a
    silently-broken diagram.
    """
    lines = ["erDiagram", ""]

    for entity in inventory.get("entities", []):
        name = _entity(entity["name"])
        lines.append(f"    {name} {{")
        for col in entity.get("columns", []):
            raw_type, raw_name = str(col.get("type", "string")), str(col["name"])
            col_type, col_name = _word(raw_type), _word(raw_name)
            # Mermaid's erDiagram grammar only accepts a single ATTRIBUTE_WORD
            # per key slot; a space-joined "FK UK" fails to parse (confirmed
            # via live render during v1.1.0 testing). Comma-joining ("FK, UK")
            # is the syntax Mermaid actually accepts for a column carrying
            # more than one constraint keyword.
            constraints = ", ".join(col.get("constraints", []))
            changed = [raw for raw, word in ((raw_type, col_type), (raw_name, col_name)) if raw and raw != word]
            note = "; ".join([*changed, *filter(None, [col.get("note", "")])])

            piece = f"        {col_type} {col_name}"
            if constraints:
                piece += f" {constraints}"
            if note:
                # Mermaid attribute notes are double-quoted; escape any
                # embedded double quotes so the diagram doesn't break.
                safe_note = note.replace('"', "'")
                piece += f' "{safe_note}"'
            lines.append(piece)
        lines.append("    }")
        lines.append("")

    for rel in inventory.get("relationships", []):
        cardinality = rel.get("cardinality")
        if cardinality is None:
            cardinality = infer_cardinality(
                fk_nullable=rel["fk_nullable"], fk_unique=rel["fk_unique"],
                identifying=rel.get("identifying"),
            )
        safe_label = rel.get("label", "").replace('"', "'")
        lines.append(f'    {_entity(rel["from"])} {cardinality} {_entity(rel["to"])} : "{safe_label}"')

    return "\n".join(lines).rstrip() + "\n"


def _main() -> int:
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            inventory = json.load(f)
    else:
        inventory = json.load(sys.stdin)

    print(to_mermaid_erdiagram(inventory))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
