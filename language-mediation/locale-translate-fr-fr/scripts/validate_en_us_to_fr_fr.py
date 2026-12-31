#!/usr/bin/env python3
"""Validate one en-US to fr-FR text-artifact manifest and optional pair.

This helper is deterministic and dependency-free. It never translates, fetches,
publishes, or edits files. It checks one declared language pair, structure, and
protected tokens; it cannot certify idiomatic French or native review.
"""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


SOURCE_LOCALE = "en-US"
TARGET_LOCALE = "fr-FR"
URL_RE = re.compile(r"https?://[^\s)\]>\"']+", re.IGNORECASE)
URL_TRAILING_PUNCTUATION = ".,;:!?\u2026\u201c\u201d\u2019\u00bb"
LINE_BASED_SUFFIXES = {".json", ".yaml", ".yml"}
PLACEHOLDER_RE = re.compile(
    r"\{\{[^{}]+\}\}|\$\{[^{}]+\}|%\([A-Za-z_][A-Za-z0-9_.-]*\)[a-z]|"
    r"\{[A-Za-z_][A-Za-z0-9_.-]*\}|(?<!\w):[A-Za-z][A-Za-z0-9_-]*"
)
HTML_TAG_RE = re.compile(r"<(/?)([A-Za-z][A-Za-z0-9:-]*)\b[^>]*>")
FENCE_RE = re.compile(r"```[^\n]*\n(.*?)```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+.+$", re.MULTILINE)
TARGET_STATUSES = {"draft", "ready-for-native-review", "approved"}
ENTRY_HANDLING = {"translate", "adapt", "preserve"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def add_error(errors: List[str], message: str) -> None:
    errors.append(message)


def validate_review_record(record: Any, errors: List[str]) -> None:
    if not isinstance(record, dict):
        add_error(errors, "target.review_record is required for approved output")
        return
    if record.get("target_locale") != TARGET_LOCALE:
        add_error(errors, f"target.review_record.target_locale must be {TARGET_LOCALE}")
    if record.get("decision") != "approved":
        add_error(errors, "target.review_record.decision must be approved")
    require_nonempty_string(record.get("reviewer_role"), "target.review_record.reviewer_role", errors)
    require_nonempty_string(record.get("record_ref"), "target.review_record.record_ref", errors)
    if not isinstance(record.get("reviewed_at"), str):
        add_error(errors, "target.review_record.reviewed_at must be an ISO date")
    else:
        try:
            date.fromisoformat(record["reviewed_at"])
        except ValueError:
            add_error(errors, "target.review_record.reviewed_at must be an ISO date")
    for key in ("source_sha256", "target_sha256"):
        if not isinstance(record.get(key), str) or not SHA256_RE.fullmatch(record[key]):
            add_error(errors, f"target.review_record.{key} must be a lowercase SHA-256")
    if not isinstance(record.get("unresolved_terms"), list) or not all(isinstance(item, str) for item in record["unresolved_terms"]):
        add_error(errors, "target.review_record.unresolved_terms must be a list of strings")


def load_json(path: Path, errors: List[str], label: str = "project manifest") -> Any:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            add_error(errors, f"{label} must contain a JSON object: {path}")
            return None
        return value
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        add_error(errors, f"cannot read {label} as UTF-8 JSON: {path}: {exc}")
    return None


def require_nonempty_string(value: Any, label: str, errors: List[str]) -> None:
    if not isinstance(value, str) or not value.strip():
        add_error(errors, f"{label} must be a non-empty string")


def resolve_control_path(base_dir: Path, raw_path: Any, label: str, errors: List[str]) -> Optional[Path]:
    if not isinstance(raw_path, str) or not raw_path.strip():
        add_error(errors, f"{label} must be a non-empty relative path")
        return None
    candidate = Path(raw_path)
    if candidate.is_absolute() or ".." in candidate.parts:
        add_error(errors, f"{label} must be a relative path without '..': {raw_path}")
        return None
    try:
        resolved = (base_dir / candidate).resolve()
        resolved.relative_to(base_dir.resolve())
    except (OSError, RuntimeError, ValueError):
        add_error(errors, f"{label} must resolve within the project directory: {raw_path}")
        return None
    return resolved


def validate_voice_profile(profile: Any) -> List[str]:
    errors: List[str] = []
    if not isinstance(profile, dict):
        return ["source.voice_profile must contain a JSON object"]
    if profile.get("schema_version") != "1.0":
        add_error(errors, "source.voice_profile schema_version must be '1.0'")
    if profile.get("source_locale") != SOURCE_LOCALE:
        add_error(errors, f"source.voice_profile source_locale must be {SOURCE_LOCALE}")
    require_nonempty_string(profile.get("profile_id"), "source.voice_profile profile_id", errors)
    traits = profile.get("traits")
    if not isinstance(traits, dict) or not traits:
        add_error(errors, "source.voice_profile traits must be a non-empty object")
    samples = profile.get("samples")
    if not isinstance(samples, list) or not samples:
        add_error(errors, "source.voice_profile samples must be a non-empty array")
    return errors


def validate_dictionary(dictionary: Any) -> List[str]:
    errors: List[str] = []
    if not isinstance(dictionary, dict):
        return ["target.dictionary must contain a JSON object"]
    if dictionary.get("schema_version") != "1.0":
        add_error(errors, "target.dictionary schema_version must be '1.0'")
    pair = dictionary.get("language_pair")
    if not isinstance(pair, dict) or pair.get("source_locale") != SOURCE_LOCALE or pair.get("target_locale") != TARGET_LOCALE or pair.get("direction") != "one-way":
        add_error(errors, "target.dictionary must declare exactly the en-US to fr-FR one-way pair")
    entries = dictionary.get("entries")
    if not isinstance(entries, list) or not entries:
        add_error(errors, "target.dictionary entries must be a non-empty array")
        return errors
    seen = set()
    for index, entry in enumerate(entries):
        label = f"target.dictionary entries[{index}]"
        if not isinstance(entry, dict):
            add_error(errors, f"{label} must be an object")
            continue
        for field in ("source", "target", "context"):
            require_nonempty_string(entry.get(field), f"{label}.{field}", errors)
        if entry.get("handling") not in ENTRY_HANDLING:
            add_error(errors, f"{label}.handling must be one of {sorted(ENTRY_HANDLING)}")
        key = (entry.get("source"), entry.get("context"))
        if all(isinstance(value, str) and value.strip() for value in key):
            if key in seen:
                add_error(errors, f"duplicate target.dictionary entry for source and context: {key[0]!r}, {key[1]!r}")
            seen.add(key)
    return errors


def load_supporting_controls(project: Dict[str, Any], base_dir: Path) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]], List[str]]:
    errors: List[str] = []
    source = project.get("source") if isinstance(project, dict) else None
    target = project.get("target") if isinstance(project, dict) else None
    voice_path = resolve_control_path(base_dir, source.get("voice_profile") if isinstance(source, dict) else None, "source.voice_profile", errors)
    dictionary_path = resolve_control_path(base_dir, target.get("dictionary") if isinstance(target, dict) else None, "target.dictionary", errors)
    voice_profile = None
    dictionary = None
    if voice_path:
        if not voice_path.is_file():
            add_error(errors, f"missing source.voice_profile: {voice_path}")
        else:
            voice_profile = load_json(voice_path, errors, "source.voice_profile")
    if dictionary_path:
        if not dictionary_path.is_file():
            add_error(errors, f"missing target.dictionary: {dictionary_path}")
        else:
            dictionary = load_json(dictionary_path, errors, "target.dictionary")
    if voice_profile is not None:
        errors.extend(validate_voice_profile(voice_profile))
    if dictionary is not None:
        errors.extend(validate_dictionary(dictionary))
    return voice_profile if isinstance(voice_profile, dict) else None, dictionary if isinstance(dictionary, dict) else None, errors


def validate_manifest(project: Any, path: Path) -> List[str]:
    errors: List[str] = []
    if not isinstance(project, dict):
        return [f"project manifest must be an object: {path}"]
    if project.get("schema_version") != "2.0":
        add_error(errors, "project schema_version must be '2.0'")
    require_nonempty_string(project.get("project_id"), "project_id", errors)
    pair = project.get("language_pair")
    if not isinstance(pair, dict):
        add_error(errors, "language_pair must be an object")
    else:
        if pair.get("source_locale") != SOURCE_LOCALE:
            add_error(errors, f"language_pair.source_locale must be {SOURCE_LOCALE}")
        if pair.get("target_locale") != TARGET_LOCALE:
            add_error(errors, f"language_pair.target_locale must be {TARGET_LOCALE}")
        if pair.get("direction") != "one-way":
            add_error(errors, "language_pair.direction must be 'one-way'")
    source = project.get("source")
    if not isinstance(source, dict):
        add_error(errors, "source must be an object")
    else:
        if source.get("locale") != SOURCE_LOCALE:
            add_error(errors, f"source.locale must be {SOURCE_LOCALE}")
        if source.get("register_state") != "plainspoken":
            add_error(errors, "source.register_state must be 'plainspoken'; specialist sources require a completed register-mediation stage")
        for key in ("root", "voice_profile"):
            require_nonempty_string(source.get(key), f"source.{key}", errors)
        mediation_record = source.get("register_mediation_record")
        if mediation_record is not None:
            if not isinstance(mediation_record, dict):
                add_error(errors, "source.register_mediation_record must be null or an object")
            else:
                if mediation_record.get("output_locale") != SOURCE_LOCALE:
                    add_error(errors, f"source.register_mediation_record.output_locale must be {SOURCE_LOCALE}")
                if mediation_record.get("output_register") != "plainspoken":
                    add_error(errors, "source.register_mediation_record.output_register must be 'plainspoken'")
                if mediation_record.get("status") != "completed":
                    add_error(errors, "source.register_mediation_record.status must be 'completed'")
                require_nonempty_string(mediation_record.get("record"), "source.register_mediation_record.record", errors)
    target = project.get("target")
    if not isinstance(target, dict):
        add_error(errors, "target must be one object for the fr-FR output")
    else:
        if target.get("locale") != TARGET_LOCALE:
            add_error(errors, f"target.locale must be {TARGET_LOCALE}")
        for key in ("root", "dictionary"):
            require_nonempty_string(target.get(key), f"target.{key}", errors)
        if target.get("status") not in TARGET_STATUSES:
            add_error(errors, "target.status must be draft, ready-for-native-review, or approved")
        if not isinstance(target.get("needs_native_review"), bool):
            add_error(errors, "target.needs_native_review must be boolean")
        if target.get("status") == "approved":
            validate_review_record(target.get("review_record"), errors)
    if "targets" in project:
        add_error(errors, "targets is not allowed; this package permits exactly one fr-FR output")
    rules = project.get("rules")
    if not isinstance(rules, dict):
        add_error(errors, "rules must be an object")
    else:
        if rules.get("slug_policy") not in {"stable", "localized", "explicit-mapping"}:
            add_error(errors, "rules.slug_policy must be stable, localized, or explicit-mapping")
        if not isinstance(rules.get("preserve_urls"), bool):
            add_error(errors, "rules.preserve_urls must be boolean")
        if rules.get("default_status") not in {"machine-drafted", "ready-for-native-review"}:
            add_error(errors, "rules.default_status must be machine-drafted or ready-for-native-review")
        extensions = rules.get("allowed_extensions")
        if not isinstance(extensions, list) or not extensions or not all(isinstance(item, str) and item.startswith(".") for item in extensions):
            add_error(errors, "rules.allowed_extensions must be a non-empty array of extensions")
    return errors


def tokens(text: str) -> Dict[str, List[Any]]:
    return {
        "urls": [url.rstrip(URL_TRAILING_PUNCTUATION) for url in URL_RE.findall(text)],
        "placeholders": PLACEHOLDER_RE.findall(text),
        "inline_code": INLINE_CODE_RE.findall(text),
        "fenced_code": FENCE_RE.findall(text),
        "html_structure": [f"{slash}{name.lower()}" for slash, name in HTML_TAG_RE.findall(text)],
        "headings": [match.group(1).count("#") for match in HEADING_RE.finditer(text)],
    }


def reorderable_tokens(path: Path, text: str) -> List[Dict[str, List[str]]]:
    """Collect tokens that a translated sentence may put in another order.

    Order is free inside one paragraph (one line in data files), so a token that
    moves to another unit is still drift.
    """
    units = text.splitlines() if path.suffix.lower() in LINE_BASED_SUFFIXES else re.split(r"\n\s*\n", text.strip())
    return [{key: sorted(tokens(unit)[key]) for key in ("urls", "placeholders", "inline_code")} for unit in units]


def compare_review_hashes(record: Any, source_path: Path, target_path: Path) -> List[str]:
    """An approval covers exact bytes, so both reviewed hashes must match the pair."""
    errors: List[str] = []
    for key, path in (("source_sha256", source_path), ("target_sha256", target_path)):
        if isinstance(record, dict) and path.is_file() and record.get(key) != hashlib.sha256(path.read_bytes()).hexdigest():
            add_error(errors, f"target.review_record.{key} does not match {path}; the approval does not cover this version")
    return errors


def compare_pair(source_path: Path, target_path: Path, preserve_urls: bool) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    if not source_path.is_file():
        add_error(errors, f"missing en-US source file: {source_path}")
        return errors, warnings
    if not target_path.is_file():
        add_error(errors, f"missing fr-FR target file: {target_path}")
        return errors, warnings
    if source_path.resolve() == target_path.resolve():
        add_error(errors, "source and target must be different files")
        return errors, warnings
    try:
        source = source_path.read_text(encoding="utf-8")
        target = target_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        add_error(errors, f"source and target must be UTF-8 text: {exc}")
        return errors, warnings
    source_tokens = tokens(source)
    target_tokens = tokens(target)
    source_units = reorderable_tokens(source_path, source)
    target_units = reorderable_tokens(target_path, target)
    aligned = len(source_units) == len(target_units)
    for key in ("placeholders", "inline_code", "urls"):
        if key == "urls" and not preserve_urls:
            continue
        if aligned:
            drift = any(a[key] != b[key] for a, b in zip(source_units, target_units))
        else:
            drift = sorted(source_tokens[key]) != sorted(target_tokens[key])
        if drift:
            add_error(errors, f"{'URL' if key == 'urls' else key} drift: source={source_tokens[key]!r} target={target_tokens[key]!r}")
    for key in ("fenced_code", "html_structure", "headings"):
        if source_tokens[key] != target_tokens[key]:
            add_error(errors, f"{key} drift: source={source_tokens[key]!r} target={target_tokens[key]!r}")
    if source == target:
        warnings.append("target is byte-identical to source; confirm that France French translation was performed")
    if not target.strip():
        add_error(errors, "fr-FR target file is empty")
    return errors, warnings


def report(errors: List[str], warnings: List[str], output_format: str, project: Path, pair: Optional[Tuple[Path, Path]]) -> int:
    result = {
        "passed": not errors,
        "language_pair": {"source_locale": SOURCE_LOCALE, "target_locale": TARGET_LOCALE, "direction": "one-way"},
        "project": str(project),
        "pair": {"source": str(pair[0]), "target": str(pair[1])} if pair else None,
        "errors": errors,
        "warnings": warnings,
        "scope": "manifest, completed plainspoken-register gate, structure, and protected-token checks only; no French-quality or native-review certification",
    }
    if output_format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("PASS" if result["passed"] else "FAIL")
        print("Language pair: en-US -> fr-FR")
        print(f"Project: {project}")
        if pair:
            print(f"Pair: {pair[0]} -> {pair[1]}")
        for message in errors:
            print(f"ERROR: {message}")
        for message in warnings:
            print(f"WARNING: {message}")
        print(result["scope"])
    return 0 if not errors else 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="single-pair en-US to fr-FR project JSON manifest")
    parser.add_argument("--source-file", type=Path, help="optional en-US source artifact to compare")
    parser.add_argument("--target-file", type=Path, help="optional fr-FR target artifact to compare")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    if bool(args.source_file) != bool(args.target_file):
        parser.error("--source-file and --target-file must be supplied together")
    errors: List[str] = []
    warnings: List[str] = []
    project = load_json(args.project, errors)
    if project is not None:
        errors.extend(validate_manifest(project, args.project))
        if not errors:
            _, _, control_errors = load_supporting_controls(project, args.project.parent.resolve())
            errors.extend(control_errors)
    pair = (args.source_file, args.target_file) if args.source_file and args.target_file else None
    if pair and project is not None:
        rules = project.get("rules", {}) if isinstance(project, dict) else {}
        pair_errors, pair_warnings = compare_pair(pair[0], pair[1], rules.get("preserve_urls") is True)
        errors.extend(pair_errors)
        target_config = project.get("target") if isinstance(project, dict) else None
        if isinstance(target_config, dict) and target_config.get("status") == "approved":
            errors.extend(compare_review_hashes(target_config.get("review_record"), pair[0], pair[1]))
        warnings.extend(pair_warnings)
    return report(errors, warnings, args.format, args.project, pair)


if __name__ == "__main__":
    sys.exit(main())
