import hashlib
import json
import subprocess
import sys
import tempfile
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

    def compare_texts(self, source_text, target_text, suffix=".md", target_config=None):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            value = json.loads(json.dumps(PROJECT))
            value["target"].update(target_config or {})
            self.write_controls(directory)
            source = directory / f"source{suffix}"
            target = directory / f"target{suffix}"
            source.write_bytes(source_text.encode("utf-8"))
            target.write_bytes(target_text.encode("utf-8"))
            result = self.run_validator(self.write_project(directory, value), source, target)
            return json.loads(result.stdout)["errors"]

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
