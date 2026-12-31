import hashlib
import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


PACKAGE = Path(__file__).parents[1]
VALIDATOR = PACKAGE / "scripts" / "validate_en_us_to_fr_fr.py"
PLANNER = PACKAGE / "scripts" / "plan_en_us_to_fr_fr.py"


PROJECT = {
    "schema_version": "2.0",
    "project_id": "fixture-en-us-fr-fr",
    "language_pair": {"source_locale": "en-US", "target_locale": "fr-FR", "direction": "one-way"},
    "source": {"locale": "en-US", "register_state": "plainspoken", "root": "content/en", "voice_profile": "config/voice.en-us.json", "register_mediation_record": None},
    "target": {"locale": "fr-FR", "root": "content/fr", "dictionary": "config/dictionary.en-us-fr-fr.json", "status": "draft", "needs_native_review": True},
    "rules": {"slug_policy": "stable", "preserve_urls": True, "default_status": "machine-drafted", "allowed_extensions": [".md"]},
}

VOICE_PROFILE = {
    "schema_version": "1.0",
    "profile_id": "fixture-en-us-voice",
    "source_locale": "en-US",
    "traits": {"register": "direct"},
    "samples": [{"path": "content/en/about.md"}],
}

DICTIONARY = {
    "schema_version": "1.0",
    "language_pair": {"source_locale": "en-US", "target_locale": "fr-FR", "direction": "one-way"},
    "entries": [{"source": "Home", "target": "Accueil", "handling": "translate", "context": "navigation"}],
}


class EnUsToFrFrValidatorTests(unittest.TestCase):
    def write_project(self, directory: Path, value=PROJECT) -> Path:
        path = directory / "project.json"
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def run_validator(self, project: Path, source: Path = None, target: Path = None):
        command = [sys.executable, "-B", str(VALIDATOR), "--project", str(project), "--format", "json"]
        if source and target:
            command.extend(["--source-file", str(source), "--target-file", str(target)])
        return subprocess.run(command, shell=False, timeout=10, capture_output=True, text=True, check=False)

    def run_planner(self, project: Path, directory: Path):
        return subprocess.run(
            [sys.executable, "-B", str(PLANNER), "--project", str(project), "--base-dir", str(directory), "--format", "json"],
            shell=False, timeout=10, capture_output=True, text=True, check=False,
        )

    def write_controls(self, directory: Path, dictionary=DICTIONARY, voice_profile=VOICE_PROFILE) -> None:
        config_root = directory / "config"
        config_root.mkdir()
        (config_root / "voice.en-us.json").write_text(json.dumps(voice_profile), encoding="utf-8")
        (config_root / "dictionary.en-us-fr-fr.json").write_text(json.dumps(dictionary), encoding="utf-8")

    def test_valid_pair_and_protected_tokens_pass(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            project = self.write_project(directory)
            self.write_controls(directory)
            source = directory / "source.md"
            target = directory / "target.md"
            source.write_text("# Hello\n\nUse `npm run check` at https://example.test/a.\n\n```js\nconst x = '{name}'\n```\n", encoding="utf-8")
            target.write_text("# Bonjour\n\nUtilisez `npm run check` à https://example.test/a.\n\n```js\nconst x = '{name}'\n```\n", encoding="utf-8")
            result = self.run_validator(project, source, target)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            self.assertTrue(payload["passed"])
            self.assertEqual(payload["language_pair"]["target_locale"], "fr-FR")

    def test_rejects_any_other_language_pair_or_many_targets(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            invalid = json.loads(json.dumps(PROJECT))
            invalid["language_pair"]["target_locale"] = "fr-CA"
            invalid["target"]["locale"] = "fr-CA"
            invalid["targets"] = [{"locale": "es-ES"}]
            project = self.write_project(directory, invalid)
            result = self.run_validator(project)
            self.assertEqual(result.returncode, 1)
            errors = json.loads(result.stdout)["errors"]
            self.assertTrue(any("fr-FR" in item for item in errors))
            self.assertTrue(any("targets is not allowed" in item for item in errors))

    def test_rejects_specialist_register_without_completed_plainspoken_stage(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            invalid = json.loads(json.dumps(PROJECT))
            invalid["source"]["register_state"] = "engineering"
            invalid["source"]["register_mediation_record"] = {
                "output_locale": "en-US",
                "output_register": "plainspoken",
                "status": "pending",
                "record": "records/engineering-to-plain.json",
            }
            project = self.write_project(directory, invalid)
            result = self.run_validator(project)
            self.assertEqual(result.returncode, 1)
            errors = json.loads(result.stdout)["errors"]
            self.assertTrue(any("register_state" in item for item in errors))
            self.assertTrue(any("status must be 'completed'" in item for item in errors))

    def test_protected_token_drift_fails(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            project = self.write_project(directory)
            self.write_controls(directory)
            source = directory / "source.md"
            target = directory / "target.md"
            source.write_text("[Read](https://example.test/a) `{name}`", encoding="utf-8")
            target.write_text("[Lire](https://example.test/b) `{nom}`", encoding="utf-8")
            result = self.run_validator(project, source, target)
            self.assertEqual(result.returncode, 1)
            errors = json.loads(result.stdout)["errors"]
            self.assertTrue(any("URL drift" in item for item in errors))
            self.assertTrue(any("placeholders" in item for item in errors))

    def test_planner_reports_only_fr_fr_targets_without_writing(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            project = self.write_project(directory)
            self.write_controls(directory)
            source_root = directory / "content" / "en"
            source_root.mkdir(parents=True)
            (source_root / "about.md").write_text("# About\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", str(PLANNER), "--project", str(project), "--base-dir", str(directory), "--format", "json"],
                shell=False,
                timeout=10,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["plan"]["language_pair"]["target_locale"], "fr-FR")
            self.assertEqual(payload["plan"]["artifacts"][0]["state"], "missing")
            self.assertFalse(payload["plan"]["writes_performed"])
            self.assertFalse(payload["plan"]["translation_performed"])

    def test_planner_blocks_missing_voice_profile_or_dictionary(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            project = self.write_project(directory)
            source_root = directory / "content" / "en"
            source_root.mkdir(parents=True)
            (source_root / "about.md").write_text("# About\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", str(PLANNER), "--project", str(project), "--base-dir", str(directory), "--format", "json"],
                shell=False,
                timeout=10,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 1)
            errors = json.loads(result.stdout)["errors"]
            self.assertTrue(any("source.voice_profile" in item for item in errors))

    def test_validator_rejects_empty_or_wrong_pair_dictionary(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            project = self.write_project(directory)
            invalid_dictionary = json.loads(json.dumps(DICTIONARY))
            invalid_dictionary["language_pair"]["target_locale"] = "fr-CA"
            invalid_dictionary["entries"] = []
            self.write_controls(directory, invalid_dictionary)
            result = self.run_validator(project)
            self.assertEqual(result.returncode, 1)
            errors = json.loads(result.stdout)["errors"]
            self.assertTrue(any("en-US to fr-FR" in item for item in errors))
            self.assertTrue(any("entries must be a non-empty array" in item for item in errors))

    def test_validator_rejects_incomplete_voice_profile(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            project = self.write_project(directory)
            incomplete_profile = {"schema_version": "1.0", "source_locale": "en-US", "traits": {}, "samples": []}
            self.write_controls(directory, voice_profile=incomplete_profile)
            result = self.run_validator(project)
            self.assertEqual(result.returncode, 1)
            errors = json.loads(result.stdout)["errors"]
            self.assertTrue(any("profile_id" in item for item in errors))
            self.assertTrue(any("traits must be a non-empty object" in item for item in errors))
            self.assertTrue(any("samples must be a non-empty array" in item for item in errors))

    def compare_payload(self, source_text, target_text, suffix=".md", target_config=None, rules=None):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            value = json.loads(json.dumps(PROJECT))
            value["target"].update(target_config or {})
            value["rules"].update(rules or {})
            self.write_controls(directory)
            source = directory / f"source{suffix}"
            target = directory / f"target{suffix}"
            source.write_bytes(source_text.encode("utf-8"))
            target.write_bytes(target_text.encode("utf-8"))
            result = self.run_validator(self.write_project(directory, value), source, target)
            return json.loads(result.stdout)

    def compare_texts(self, *args, **kwargs):
        return self.compare_payload(*args, **kwargs)["errors"]

    def test_tokens_may_change_order_within_a_paragraph(self):
        self.assertEqual(self.compare_texts(
            "Moved {count} files to {folder}. Run `a` before `b`. See https://example.test/a or https://example.test/b.",
            "{folder}: {count}. `b`, `a`. https://example.test/b, https://example.test/a (x)",
        ), [])
        self.assertEqual(self.compare_texts('{"moved": "{count} to {folder}"}', '{"moved": "{folder}: {count}"}', ".json"), [])

    def test_tokens_that_move_repeat_or_vanish_are_still_drift(self):
        for source, target, suffix in (
            ("Hi {name}.\n\nYou have {count}.", "Hi {count}.\n\nYou have {name}.", ".md"),
            ('{\n"a": "{name}",\n"b": "{count}"\n}', '{\n"a": "{count}",\n"b": "{name}"\n}', ".json"),
            ("{a} {b}", "{a} {a}", ".md"),
            ("{a} {b}", "{b}\n\nextra", ".md"),
        ):
            with self.subTest(source=source, target=target):
                self.assertTrue(any("placeholders drift" in item for item in self.compare_texts(source, target, suffix)))
        self.assertTrue(any("URL drift" in item for item in self.compare_texts("https://example.test/a.", "https://example.test/b.")))

    def test_tokens_that_leave_their_block_are_drift(self):
        for source, target, suffix, kind in (
            ("- Delete {name}\n- Keep {count}", "- Delete {count}\n- Keep {name}", ".md", "placeholders"),
            ("1. Delete {name}\n2. Keep {count}", "1. Delete {count}\n2. Keep {name}", ".md", "placeholders"),
            ("> - Delete {name}\n> - Keep {count}", "> - Delete {count}\n> - Keep {name}", ".md", "placeholders"),
            ("| x | y |\n|---|---|\n| Old | {a} |\n| New | {b} |", "| x | y |\n|---|---|\n| Old | {b} |\n| New | {a} |", ".md", "placeholders"),
            ("| x | y |\n|---|---|\n| {a} | {b} |", "| x | y |\n|---|---|\n| {b} | {a} |", ".md", "placeholders"),
            ("x | y\n--- | ---\n`a` | `b`", "x | y\n--- | ---\n`b` | `a`", ".md", "inline_code"),
            ("# Hi {a}\nYou have {b}", "# Hi {b}\nYou have {a}", ".md", "placeholders"),
            ("Hi {a}\n===\nYou have {b}", "Hi {b}\n===\nYou have {a}", ".md", "placeholders"),
            ("---\ntitle: {a}\nsummary: {b}\n---\nText", "---\ntitle: {b}\nsummary: {a}\n---\nText", ".md", "placeholders"),
            ("[a]: https://example.test/a\n[b]: https://example.test/b", "[a]: https://example.test/b\n[b]: https://example.test/a", ".md", "URL"),
            ("<p>{a}</p>\n<p>{b}</p>", "<p>{b}</p>\n<p>{a}</p>", ".html", "placeholders"),
            ("<p>{a}</p><p>{b}</p>", "<p>{b}</p><p>{a}</p>", ".md", "placeholders"),
            ("<tr><td>{a}</td><td>{b}</td></tr>", "<tr><td>{b}</td><td>{a}</td></tr>", ".html", "placeholders"),
            ('{"a": "{name}", "b": "{count}"}', '{"a": "{count}", "b": "{name}"}', ".json", "placeholders"),
            ('{"a": ["{name}", {"b": "{count}"}]}', '{"a": ["{count}", {"b": "{name}"}]}', ".json", "placeholders"),
        ):
            with self.subTest(source=source, target=target):
                self.assertTrue(any(f"{kind} drift" in item for item in self.compare_texts(source, target, suffix)))

    def test_tokens_that_move_past_an_extra_paragraph_are_drift(self):
        errors = self.compare_texts("Hi {a}.\n\nYou have {b}.", "Hi {b}.\n\nYou have {a}.\n\nMore.")
        self.assertTrue(any("placeholders drift" in item for item in errors))
        payload = self.compare_payload("Hi {a}.\n\nYou have {b}.", "Hi {a}.\n\nYou have {b}.\n\nMore.")
        self.assertEqual(payload["errors"], [])
        self.assertTrue(any("text blocks" in item for item in payload["warnings"]))

    def test_a_split_paragraph_with_new_order_warns(self):
        payload = self.compare_payload("Copy {a} to {b}.", "To {b}.\n\nCopy {a}.")
        self.assertEqual(payload["errors"], [])
        self.assertTrue(any("placeholders may have moved" in item for item in payload["warnings"]))

    def test_natural_order_and_wrapping_pass_without_warnings(self):
        for source, target, suffix in (
            ("Moved {a} files\nto {b} now.", "{b}: {a}\nfiles moved\nnow.", ".md"),
            ("- Move {a}\n  to {b}\n- Keep {c}", "- {b}: move\n  the {a}\n  file\n- Keep {c}", ".md"),
            ("- Move {a}\nto {b}\n- Keep {c}", "- {b}: {a}\n- Keep {c}", ".md"),
            ("Shipped {a} in\n2024. Then {b}.", "{b} then, in 2024.\nShipped {a}.", ".md"),
            ("- Shipped {a} in\n  2024. Then {b}.", "- {b} then, in 2024.\n  Shipped {a}.", ".md"),
            ("Put `<p>` around {a}\nor `# x`.", "{a}: `# x`,\n`<p>`.", ".md"),
            ("Use `a|b` and {{ x | upper }}.", "{{ x | upper }}, `a|b`.", ".md"),
            ("> Move {a}\n> to {b}", "> {b}: {a}", ".md"),
            ("| Move {a} to {b} | {c} |\n|---|---|", "| {b}: {a} | {c} |\n| --- | --- |", ".md"),
            ("<p>Move {a}\n to <b>{b}</b></p>", "<p><b>{b}</b>: {a}</p>", ".html"),
            ('{"a": "{x}", "b": "{y} {z}"}', '{\n  "b": "{z} {y}",\n  "a": "{x}"\n}', ".json"),
        ):
            with self.subTest(source=source, target=target):
                payload = self.compare_payload(source, target, suffix)
                self.assertEqual((payload["errors"], payload["warnings"]), ([], []))

    def test_reordered_link_targets_warn(self):
        for source, target, suffix in (
            ("[Install](https://example.test/i) or [Remove](https://example.test/r)", "[Install](https://example.test/r) or [Remove](https://example.test/i)", ".md"),
            ("[Install](/i) or [Remove](/r)", "[Install](/r) or [Remove](/i)", ".md"),
            ('<p><a href="/i">Install</a> <a href="/r">Remove</a></p>', '<p><a href="/r">Install</a> <a href="/i">Remove</a></p>', ".html"),
            ('{"a": "[Install](/i)", "b": "[Remove](/r)"}', '{"a": "[Install](/r)", "b": "[Remove](/i)"}', ".json"),
        ):
            with self.subTest(source=source):
                payload = self.compare_payload(source, target, suffix)
                self.assertEqual(payload["errors"], [])
                self.assertTrue(any("link targets changed order" in item for item in payload["warnings"]))

    def test_json_key_changes_and_invalid_json_are_reported(self):
        payload = self.compare_payload('{"a": "one"}', '{"a": "two", "b": "three"}', ".json")
        self.assertEqual(payload["errors"], [])
        self.assertTrue(any("JSON keys differ" in item for item in payload["warnings"]))
        self.assertTrue(any("target is not valid JSON" in item for item in self.compare_texts('{"a": "one"}', '{"a": "two"', ".json")))

    def assert_clean(self, source, target, suffix=".md"):
        with self.subTest(source=source, target=target):
            payload = self.compare_payload(source, target, suffix)
            self.assertEqual((payload["errors"], payload["warnings"]), ([], []))

    def assert_reported(self, source, target, message, suffix=".md", level="errors"):
        with self.subTest(source=source, target=target):
            self.assertTrue(any(message in item for item in self.compare_payload(source, target, suffix)[level]))

    def test_wrapped_inline_code_is_one_token(self):
        for source, target in (
            ("Run `npm run\ncheck` before `git push` now.", "First `npm run check`,\nthen `git\npush`."),
            ("- Run `npm run\n  check` and `a`.", "- `a`, `npm run check`!"),
            ("> Run `npm run\n> check` now.", "> Now `npm run check`."),
            ("Use ``a ` b`` or\n`c`.", "`c`, ``a `\nb``!"),
            ("- Run\n  `a`\n- Run `b`", "-\n  `a`!\n-\n  `b`!"),
            ("Wrap in `<div\nid=x>` or `y`.", "`y` or `<div id=x>`!"),
        ):
            self.assert_clean(source, target)
        self.assert_reported("Run `npm run\ncheck` now.", "Run `npm run\ntest` now!", "inline_code drift")
        self.assert_reported('Run `printf "a  b"` now.', 'Now run `printf "a b"`!', "inline_code drift")
        self.assert_reported("- A stray ` here\n- Use `x`", "- One stray ` here\n- Use `y`", "inline_code drift")

    def test_inline_html_may_change_order_but_block_html_may_not(self):
        self.assert_clean("Press <kbd>Esc</kbd> to leave the <em>editor</em>.", "To leave the <em>editor</em>, press <kbd>Esc</kbd>.")
        self.assert_clean("Replace <name> with <id>.", "Put <id> for <name>.")
        self.assert_clean("Press <kbd>Esc</kbd> <em>now</em>.", "<em>Now</em> <kbd>Esc</kbd>!", ".html")
        self.assert_clean("See <Link href=\"/a\">a</Link> and {b}.", "{b}, <Link href=\"/a\">a</Link>.", ".mdx")
        self.assert_reported("Press <kbd>Esc</kbd>.", "Press Esc!", "inline_html drift")
        self.assert_reported("- <b>One</b>\n- <i>Two</i>", "- <i>One</i>\n- <b>Two</b>", "inline_html drift")
        self.assert_reported("<h2>a</h2><p>b</p>", "<p>b</p><h2>a</h2>", "html_structure drift")

    def test_icu_messages_protect_syntax_and_free_the_branch_text(self):
        def message(value):
            return json.dumps({"m": value})

        plural = "{count, plural, one {item} other {items}}"
        for source, target in (
            ("{gender, select, male {He} female {She} other {They}}", "{gender, select, female {A} male {B} other {C}}"),
            (plural, "{count, plural, one {thing} other {things}}"),
            ("{count, plural, =0 {None} one {One item} other {# items in {place}}}", "{count, plural,\n  =0 {No}\n  one {# thing}\n  other {In {place}: {count}}}"),
            ("{n, plural, one {<b>#</b> day} other {<b>#</b> days}} for {name}", "{name}: {n, plural, one {<b>#</b> d} other {<b>#</b> ds}}"),
            ("{n, plural, other {{g, select, a {# x} other {# y}}}}", "{n, plural, other {{g, select, a {# v} other {# w}}}}"),
            ("{when, date, short} {price, number, percent}", "{price, number, percent} {when, date, short}"),
            ("{when, date, MM/dd/yyyy}", "{when, date, dd.MM.yyyy}"),
            ("{n, plural, one {# file of {name}} other {# files of {name}}}", "{n, plural, one {# d''{name}} other {# x d''{name}}}"),
            ("{n, plural, other {a '{literal}' b}}", "{n, plural, other {c '{literal}' d}}"),
        ):
            self.assert_clean(message(source), message(target), ".json")
        self.assert_clean("m: >\n  {n, plural,\n  one {item}\n  other {items}}\n", "m: >\n  {n, plural,\n  one {thing}\n  other {things}}\n", ".yaml")
        for target in (
            "{anzahl, plural, ein {item} other {items}}",
            "{count, plural, ein {item} other {items}}",
            "{count, select, one {item} other {items}}",
            "{count, plural, other {items}}",
            "{count, plural, one {item} zero {none} other {items}}",
            "items",
            "{count, plural, one {item} other {items}",
        ):
            self.assert_reported(message(plural), message(target), "placeholders drift", ".json")
        self.assert_reported(message("{n, plural, one {day} other {# days}}"), message("{n, plural, one {x} other {days!}}"), "placeholders drift", ".json")
        self.assert_reported(message("{n, plural, =2 {{n} items} other {# items}}"), message("{n, plural, =2 {both} other {# x}}"), "placeholders drift", ".json")
        self.assert_clean(message("{n, plural, =0 {# items} =1 {# item} other {# items}}"), message("{n, plural, =0 {none} =1 {single} other {# x}}"), ".json")
        self.assert_reported(message("{g, select, a {Hi {name}} other {Hi}}"), message("{g, select, a {Hi} other {Hi {name}}}"), "placeholders drift", ".json")
        self.assert_reported(message("{g, select, a {A} other {B}}"), message("{g, select, x {A} other {B}}"), "placeholders drift", ".json")
        self.assert_reported(message("{p, number, percent}"), message("{p, number}!"), "placeholders drift", ".json")

    def test_links_inside_icu_messages_follow_the_url_rule(self):
        source, target = (json.dumps({"m": "{n, plural, one {# at https://example.test/%s/} other {# at https://example.test/%s/}}" % (path, path)}) for path in ("a", "b"))
        self.assertEqual(self.compare_texts(source, target, ".json", rules={"preserve_urls": False}), [])
        self.assertTrue(self.compare_texts(source, target, ".json"))

    def test_plural_categories_follow_the_target_locale(self):
        def errors(source, target):
            return self.compare_texts(json.dumps({"m": source}), json.dumps({"m": target}), ".json")

        plural = "{n, plural, one {# <b>day</b>} other {# <b>days</b>}}"
        many = "{n, plural, one {# <b>x</b>} many {# <b>y</b>} other {# <b>z</b>}}"
        self.assertEqual(not errors(plural, many), True)
        self.assertTrue(errors(plural, many.replace("many {# ", "many {")))
        ordinal = "{n, selectordinal, one {#st} two {#nd} few {#rd} other {#th}}"
        self.assertEqual(errors(ordinal, "{n, selectordinal, one {#er} other {#e}}"), [])
        self.assertTrue(errors(ordinal, "{n, selectordinal, one {#st} two {#nd} few {#rd}}"))

    def test_numbered_and_printf_placeholders_are_protected(self):
        for source, target in (
            ("Hi {0}, {1}.", "Hi {0}."), ("Found {} files.", "Found files!"), ("Costs {0:.2f}.", "Costs {0:.1f}."),
            ("Hi %s.", "Hi!"), ("%d files", "files"), ("Took %ds.", "Took s."), ("%1$s of %2$s", "%1$s of %1$s"),
            ("%@ sent %.2f", "%@ sent %.1f"), ("%s has %d files", "%d files: %s"),
        ):
            self.assert_reported(source, target, "placeholders drift")
        for source, target in (
            ("{0} of {1}", "{1}: {0}"), ("%s has %d files", "%2$d files: %1$s"), ("Took %ds.", "%d s!"),
            ("I am 100 % sure.", "I am certain, 100 %."), ("I am 100% sure.", "100 % certain."), ("50%discount", "50 % off"),
            ("On %m/%d/%Y.", "Am %d.%m.%Y."), ("See [x](/a%2Fb) 100%.", "[x](/a%2Fb): 100 %!"),
        ):
            self.assert_clean(source, target)
        self.assert_reported("Save 50 %d today.", "Save 50 today.", "possible placeholders after a number", level="warnings")
        self.assertEqual(self.compare_texts("Save 50 %d today.", "Save 50 today."), [])

    def test_relative_link_targets_are_checked(self):
        self.assert_reported("Read [more](/a) now.", "Read [more](/b) now!", "link targets changed;", level="warnings")
        self.assert_reported("Read [more](/a) now.", "Read more now!", "link target drift")
        self.assert_reported("Read <a href='/a'>more</a> now.", "Read <a>more</a> now!", "link target drift", ".html")
        self.assert_reported("![x](img/a.png)", "![y](img/b.png)", "link targets changed;", level="warnings")

    def test_every_kind_of_code_fence_is_exact(self):
        for source, target in (
            ("~~~js\nlet a = 1\n~~~\nText", "~~~js\nlet b = 1\n~~~\nTexte"),
            ("````md\n```\na\n```\n````\nText", "````md\n```\nb\n```\n````\nTexte"),
            ("- Item\n  ~~~\n  a\n  ~~~", "- Point\n  ~~~\n  b\n  ~~~"),
        ):
            self.assert_reported(source, target, "fenced_code drift")
        self.assert_clean("Text `a`\n~~~\n\n# ` {x\n~~~\nand `b`", "Texte `a`\n~~~\n\n# ` {x\n~~~\net `b`")
        self.assert_reported("Text\n~~~\na", "Texte\n~~~\nb", "never closed", level="warnings")

    def test_guillemets_after_a_url_are_punctuation(self):
        self.assert_clean("Open \u201chttps://example.test/a\u201d.", "\u00bbhttps://example.test/a\u00ab!")
        self.assert_clean("Open \u201chttps://example.test/a\u201d.", "\u00abhttps://example.test/a\u00bb!")

    def test_hostile_input_is_checked_in_linear_time(self):
        size = 10000
        text = "\n\n".join((
            "<a " * size, "[\n" * size, "`" + " ``" * size, "{a, plural, one {" * size, "{a, plural, one {'{" * size,
            "{n, plural, " + "one {a} " * size, "|" + " " * size + "x|", "* * *" + " " * size + "x", "~~~~ a\n~~~ b\n" * size, "](" * size,
            "%" + "0" * size, "{n, plural, other {" * 2000 + "}}" * 2000,
        ))
        started = time.monotonic()
        self.compare_payload(text, text + " x")
        self.assertLess(time.monotonic() - started, 25)

    @staticmethod
    def review_record(source, target):
        return {
            "target_locale": "fr-FR", "decision": "approved", "reviewer_role": "native reviewer",
            "record_ref": "review-1", "reviewed_at": "2026-01-01", "unresolved_terms": [],
            "source_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
            "target_sha256": hashlib.sha256(target.encode("utf-8")).hexdigest(),
        }

    def test_approved_manifest_without_files_warns_that_hashes_were_not_checked(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            value = json.loads(json.dumps(PROJECT))
            value["target"].update({"status": "approved", "review_record": self.review_record("one", "two")})
            self.write_controls(directory)
            payload = json.loads(self.run_validator(self.write_project(directory, value)).stdout)
            self.assertTrue(payload["passed"])
            self.assertTrue(any("approval hashes were NOT checked" in item for item in payload["warnings"]))

    def test_one_manifest_can_approve_several_pairs(self):
        config = {"status": "approved", "review_records": [self.review_record("one", "two"), self.review_record("three", "four")]}
        self.assertEqual(self.compare_texts("one", "two", target_config=config), [])
        self.assertEqual(self.compare_texts("three", "four", target_config=config), [])
        self.assertIn("review_records[1].target_sha256 does not match", self.compare_texts("three", "edited", target_config=config)[0])
        self.assertIn("no target.review_records entry matches", self.compare_texts("five", "six", target_config=config)[0])
        self.assertEqual(len(self.compare_texts("one", "four", target_config=config)), 2)
        both = {"status": "approved", "review_record": self.review_record("one", "two"), "review_records": [self.review_record("three", "four")]}
        self.assertEqual(self.compare_texts("one", "two", target_config=both), [])
        self.assertEqual(self.compare_texts("three", "four", target_config=both), [])
        incomplete = {"status": "approved", "review_records": [self.review_record("one", "two"), {}]}
        self.assertTrue(any("review_records[1].decision" in item for item in self.compare_texts("one", "two", target_config=incomplete)))
        self.assertTrue(any("non-empty array" in item for item in self.compare_texts("one", "two", target_config={"status": "approved", "review_records": []})))

    def test_approval_covers_only_the_reviewed_bytes(self):
        def approved(source, target):
            return {"status": "approved", "review_record": {
                "target_locale": "fr-FR", "decision": "approved", "reviewer_role": "native reviewer",
                "record_ref": "review-1", "reviewed_at": "2026-01-01", "unresolved_terms": [],
                "source_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
                "target_sha256": hashlib.sha256(target.encode("utf-8")).hexdigest(),
            }}

        self.assertEqual(self.compare_texts("one", "two", target_config=approved("one", "two")), [])
        errors = self.compare_texts("one, edited", "two", target_config=approved("one", "two"))
        self.assertEqual(len(errors), 1)
        self.assertIn("review_record.source_sha256 does not match", errors[0])
        self.assertIn("target_sha256", self.compare_texts("one", "two, edited", target_config=approved("one", "two"))[0])

    def test_approved_output_requires_a_complete_review_record(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            invalid = json.loads(json.dumps(PROJECT))
            invalid["target"].update({"status": "approved", "review_record": {}})
            result = self.run_validator(self.write_project(directory, invalid))
            self.assertEqual(result.returncode, 1)
            errors = json.loads(result.stdout)["errors"]
            self.assertTrue(any("review_record.target_locale" in item for item in errors))

    def test_null_manifest_and_controls_fail_with_structured_errors(self):
        for null_field in ("manifest", "voice_profile", "dictionary", "both_controls"):
            with self.subTest(null_field=null_field), tempfile.TemporaryDirectory() as raw:
                directory = Path(raw)
                project = self.write_project(directory, None if null_field == "manifest" else PROJECT)
                self.write_controls(
                    directory,
                    dictionary=None if null_field in ("dictionary", "both_controls") else DICTIONARY,
                    voice_profile=None if null_field in ("voice_profile", "both_controls") else VOICE_PROFILE,
                )
                result = self.run_validator(project)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertTrue(json.loads(result.stdout)["errors"])
                planned = subprocess.run(
                    [sys.executable, "-B", str(PLANNER), "--project", str(project), "--base-dir", str(directory), "--format", "json"],
                    shell=False,
                    timeout=10,
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(planned.returncode, 1, planned.stdout + planned.stderr)
                self.assertTrue(json.loads(planned.stdout)["errors"])

    def test_control_symlinks_cannot_escape_project(self):
        for control in ("voice.en-us.json", "dictionary.en-us-fr-fr.json"):
            with self.subTest(control=control), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                directory = root / "project"
                directory.mkdir()
                project = self.write_project(directory)
                self.write_controls(directory)
                path = directory / "config" / control
                outside = root / control
                path.replace(outside)
                path.symlink_to(outside)
                for result in (self.run_validator(project), self.run_planner(project, directory)):
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertTrue(any("within" in error for error in json.loads(result.stdout)["errors"]))

    def test_planner_rejects_symlink_root_and_artifact_escapes(self):
        for escape in ("source_root", "target_root", "source_file", "target_file"):
            with self.subTest(escape=escape), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                directory = root / "project"
                directory.mkdir()
                project = self.write_project(directory)
                self.write_controls(directory)
                source_root = directory / "content" / "en"
                target_root = directory / "content" / "fr"
                source_root.mkdir(parents=True)
                target_root.mkdir()
                source = source_root / "about.md"
                target = target_root / "about.md"
                source.write_text("# About\n", encoding="utf-8")
                target.write_text("# À propos\n", encoding="utf-8")
                if escape.endswith("root"):
                    path = source_root if escape == "source_root" else target_root
                    outside = root / escape
                    path.rename(outside)
                    path.symlink_to(outside, target_is_directory=True)
                else:
                    path = source if escape == "source_file" else target
                    outside = root / "outside.md"
                    path.replace(outside)
                    path.symlink_to(outside)
                result = self.run_planner(project, directory)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                payload = json.loads(result.stdout)
                self.assertTrue(any("within" in error for error in payload["errors"]))
                self.assertNotIn("plan", payload)


if __name__ == "__main__":
    unittest.main()
