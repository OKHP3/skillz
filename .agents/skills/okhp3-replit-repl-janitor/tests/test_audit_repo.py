from __future__ import annotations

import ast
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).parents[1] / "scripts" / "audit-repo.py"
SPEC = importlib.util.spec_from_file_location("audit_repo", SCRIPT)
assert SPEC and SPEC.loader
audit_repo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_repo)


class AuditRepoTests(unittest.TestCase):
    def test_shipped_runtime_and_safety_fixture_boundary_matches_canonical(self) -> None:
        repository = SCRIPT.resolve().parents[4]
        shipped_package = repository / "replit" / "okhp3-replit-repository-janitor"
        shipped_script = shipped_package / "scripts" / "audit-repo.py"
        shipped_tests = shipped_package / "tests" / "test_audit_repo.py"
        self.assertTrue(shipped_script.is_file(), "shipped script mirror is missing")
        self.assertTrue(shipped_tests.is_file(), "shipped safety fixtures are missing")
        self.assertEqual(SCRIPT.read_bytes(), shipped_script.read_bytes())

        def test_names(path: Path) -> set[str]:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            test_class = next(
                node for node in tree.body
                if isinstance(node, ast.ClassDef) and node.name == "AuditRepoTests"
            )
            return {
                node.name for node in test_class.body
                if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
            }

        canonical_safety_fixtures = {
            "test_pre_delete_remote_tip_change_holds_after_independent_remote_advance",
            "test_missing_remote_branch_fails_pre_delete_visibly",
            "test_pre_delete_matching_tip_keeps_remote_first_sequence",
            "test_pre_delete_never_offers_main_base_or_checked_out_branches",
            "test_pre_delete_holds_when_the_remote_base_was_deleted_or_rewound",
            "test_pre_delete_holds_symbolic_refs_and_separate_push_urls",
            "test_emitted_commands_delete_the_branch_and_not_a_tag",
            "test_audit_report_protects_remote_default_and_squash_merged_branches",
            "test_pre_delete_requires_merge_into_the_remote_tracking_base",
            "test_pre_delete_requires_merge_into_the_current_checkout",
            "test_pre_delete_checks_an_upstream_that_git_branch_would_check",
            "test_pre_delete_requires_the_remote_tip_in_the_base",
            "test_pre_delete_base_spellings",
            "test_pre_delete_protects_the_remote_default_branch",
            "test_branches_used_by_another_worktree_are_kept",
            "test_pre_delete_holds_squash_merged_branch_for_owner",
            "test_fetch_never_prunes_even_when_git_is_configured_to",
            "test_unsafe_cleanup_evidence_is_held_for_review",
            "test_cli_rejects_invalid_hosted_lookup_reports_without_branch_decisions",
            "test_active_branches_stashes_and_archive_refs_are_protected",
            "test_discovery_does_not_prune_refs",
        }
        shipped_safety_fixtures = {
            "test_pre_delete_remote_tip_change_holds_after_independent_remote_advance",
            "test_missing_remote_branch_fails_pre_delete_visibly",
            "test_pre_delete_matching_tip_keeps_remote_first_sequence",
            "test_pre_delete_never_offers_main_base_or_checked_out_branches",
            "test_pre_delete_holds_when_the_remote_base_was_deleted_or_rewound",
            "test_pre_delete_holds_symbolic_refs_and_separate_push_urls",
            "test_emitted_commands_delete_the_branch_and_not_a_tag",
            "test_audit_report_protects_remote_default_and_squash_merged_branches",
            "test_pre_delete_requires_merge_into_the_remote_tracking_base",
            "test_pre_delete_requires_merge_into_the_current_checkout",
            "test_pre_delete_checks_an_upstream_that_git_branch_would_check",
            "test_pre_delete_requires_the_remote_tip_in_the_base",
            "test_pre_delete_base_spellings",
            "test_pre_delete_protects_the_remote_default_branch",
            "test_branches_used_by_another_worktree_are_kept",
            "test_pre_delete_holds_squash_merged_branch_for_owner",
            "test_fetch_never_prunes_even_when_git_is_configured_to",
            "test_cli_rejects_missing_deletion_approval_details",
            "test_unsafe_cleanup_evidence_is_held_for_review",
            "test_hosted_lookup_file_is_read_only_report_input",
            "test_hosted_lookup_reports_fail_closed_and_invalid_reports_fail_visibly",
            "test_stashes_archive_refs_and_discovery_refs_are_preserved",
        }
        self.assertTrue(canonical_safety_fixtures <= test_names(SCRIPT.parent.parent / "tests" / "test_audit_repo.py"))
        self.assertTrue(shipped_safety_fixtures <= test_names(shipped_tests))

    def test_pre_delete_tip_change_holds_and_emits_no_deletion_commands(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            remote = self._add_remote(root, Path(directory))
            self._git(root, "switch", "-q", "-c", "feature/cleanup")
            (root / "reviewed.txt").write_text("reviewed\n", encoding="utf-8")
            self._git(root, "add", "reviewed.txt")
            self._git(root, "commit", "-qm", "reviewed work")
            self._git(root, "push", "-qu", "origin", "feature/cleanup")
            reviewed_head = self._git(root, "rev-parse", "HEAD").strip()

            (root / "moved.txt").write_text("changed\n", encoding="utf-8")
            self._git(root, "add", "moved.txt")
            self._git(root, "commit", "-qm", "moved branch tip")

            check = audit_repo.prepare_branch_deletion(
                root,
                "feature/cleanup",
                reviewed_head,
            )
            self.assertEqual(check["bucket"], "review")
            self.assertEqual(check["reviewed_head"], reviewed_head)
            self.assertEqual(
                check["current_head"],
                self._git(root, "rev-parse", "HEAD").strip(),
            )
            self.assertEqual(check["deletion_commands"], [])

    def test_cli_rejects_missing_deletion_approval_details(self) -> None:
        invalid_invocations = [
            (["--reviewed-head", "reviewed-sha"], "--check-delete requires --branch and --reviewed-head"),
            (["--branch", "feature/cleanup"], "--check-delete requires --branch and --reviewed-head"),
        ]
        for arguments, expected_error in invalid_invocations:
            with self.subTest(arguments=arguments), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self._init_repo(root)
                result = subprocess.run(
                    [
                        sys.executable, str(SCRIPT), "--root", str(root),
                        "--check-delete", *arguments,
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(result.returncode, 0)
                error_report = json.loads(result.stdout)
                self.assertEqual(error_report["error"], expected_error)
                self.assertNotIn("deletion_commands", error_report)
                self.assertNotIn('"bucket": "delete"', result.stdout)

    def test_pre_delete_remote_tip_change_holds_after_independent_remote_advance(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            remote = self._add_remote(root, Path(directory))
            self._git(root, "switch", "-q", "-c", "feature/cleanup")
            (root / "reviewed.txt").write_text("reviewed\n", encoding="utf-8")
            self._git(root, "add", "reviewed.txt")
            self._git(root, "commit", "-qm", "reviewed work")
            self._git(root, "push", "-qu", "origin", "feature/cleanup")
            reviewed_head = self._git(root, "rev-parse", "HEAD").strip()

            writer = Path(directory) / "remote-writer"
            subprocess.run(
                [
                    "git",
                    "clone",
                    "-q",
                    "--branch",
                    "feature/cleanup",
                    str(remote),
                    str(writer),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self._git(writer, "config", "user.email", "writer@example.com")
            self._git(writer, "config", "user.name", "Remote Writer")
            (writer / "remote-change.txt").write_text("advanced\n", encoding="utf-8")
            self._git(writer, "add", "remote-change.txt")
            self._git(writer, "commit", "-qm", "advance remote branch")
            refreshed_remote_head = self._git(writer, "rev-parse", "HEAD").strip()
            self._git(writer, "push", "-q", "origin", "feature/cleanup")

            check = audit_repo.prepare_branch_deletion(
                root,
                "feature/cleanup",
                reviewed_head,
            )

            self.assertEqual(check["bucket"], "review")
            self.assertEqual(check["reviewed_head"], reviewed_head)
            self.assertEqual(check["current_head"], reviewed_head)
            self.assertEqual(check["reviewed_remote_head"], reviewed_head)
            self.assertEqual(check["current_remote_head"], refreshed_remote_head)
            self.assertEqual(check["reason"], "remote branch tip changed since review")
            self.assertEqual(check["deletion_commands"], [])

    def test_missing_remote_branch_fails_pre_delete_visibly(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._add_remote(root, Path(directory))
            self._git(root, "switch", "-q", "-c", "feature/not-published")
            reviewed_head = self._git(root, "rev-parse", "HEAD").strip()

            with self.assertRaises(audit_repo.AuditError) as error:
                audit_repo.prepare_branch_deletion(
                    root,
                    "feature/not-published",
                    reviewed_head,
                )

            self.assertIn("git ls-remote", str(error.exception))

    def test_pre_delete_never_offers_main_base_or_checked_out_branches(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._add_remote(root, Path(directory))
            for branch in ["develop", "feature/other-worktree"]:
                self._git(root, "branch", branch)
                self._git(root, "push", "-q", "origin", branch)
            self._git(
                root, "worktree", "add", "-q",
                str(root / "linked"), "feature/other-worktree",
            )
            head = self._git(root, "rev-parse", "HEAD").strip()

            # On main, off main, as the audit base, and in a linked worktree.
            for checkout, branch in [
                ("main", "main"),
                ("develop", "main"),
                ("develop", "develop"),
                ("main", "develop"),
                ("main", "feature/other-worktree"),
            ]:
                with self.subTest(checkout=checkout, branch=branch):
                    self._git(root, "switch", "-q", checkout)
                    check = audit_repo.prepare_branch_deletion(
                        root, branch, head, base="origin/develop",
                    )
                    self.assertEqual(check["bucket"], "keep")
                    self.assertEqual(check["deletion_commands"], [])

            branches, _ = audit_repo.audit_branches(
                root,
                "origin/develop",
                hosted_prs={"develop": {
                    "state": "closed", "merged": True, "head_sha": head,
                    "merge_commit_reachable": True,
                }},
            )
            develop = next(item for item in branches if item["branch"] == "develop")
            self.assertEqual(develop["bucket"], "keep")

    def test_pre_delete_holds_squash_merged_branch_for_owner(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._add_remote(root, Path(directory))
            self._git(root, "switch", "-q", "-c", "feature/squashed")
            (root / "reviewed.txt").write_text("reviewed\n", encoding="utf-8")
            self._git(root, "add", "reviewed.txt")
            self._git(root, "commit", "-qm", "reviewed work")
            self._git(root, "push", "-qu", "origin", "feature/squashed")
            reviewed_head = self._git(root, "rev-parse", "HEAD").strip()
            self._git(root, "switch", "-q", "main")
            self._git(root, "merge", "-q", "--squash", "feature/squashed")
            self._git(root, "commit", "-qm", "squash merge")

            check = audit_repo.prepare_branch_deletion(
                root, "feature/squashed", reviewed_head,
            )
            self.assertEqual(check["bucket"], "review")
            self.assertIn("squash merge", check["reason"])
            self.assertIn("owner must decide", check["reason"])
            self.assertEqual(check["deletion_commands"], [])

    def test_fetch_never_prunes_even_when_git_is_configured_to(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            remote = self._add_remote(root, Path(directory))
            self._git(root, "push", "-q", "origin", "main:stale")
            self._git(root, "fetch", "-q", "origin")
            self._git(remote, "update-ref", "-d", "refs/heads/stale")
            self._git(root, "tag", "local-only")
            self._git(root, "config", "fetch.prune", "true")
            self._git(root, "config", "fetch.pruneTags", "true")

            subprocess.run(
                [sys.executable, str(SCRIPT), "--root", str(root), "--fetch"],
                check=True, capture_output=True, text=True,
            )
            self._git(root, "show-ref", "--verify", "refs/remotes/origin/stale")
            self._git(root, "show-ref", "--verify", "refs/tags/local-only")

    def test_pre_delete_matching_tip_keeps_remote_first_sequence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            remote = self._add_remote(root, Path(directory))
            self._git(root, "remote", "add", "upstream", str(remote))
            self._git(root, "switch", "-q", "-c", "feature/cleanup")
            (root / "reviewed.txt").write_text("reviewed\n", encoding="utf-8")
            self._git(root, "add", "reviewed.txt")
            self._git(root, "commit", "-qm", "reviewed work")
            self._git(root, "push", "-qu", "origin", "feature/cleanup")
            reviewed_head = self._git(root, "rev-parse", "HEAD").strip()
            self._git(root, "switch", "-q", "main")
            self._git(root, "merge", "-q", "--ff-only", "feature/cleanup")
            self._git(root, "push", "-q", "origin", "main")

            check = audit_repo.prepare_branch_deletion(
                root,
                "feature/cleanup",
                reviewed_head,
                remote="upstream",
            )
            self.assertEqual(check["bucket"], "delete")
            self.assertEqual(check["reviewed_head"], reviewed_head)
            self.assertEqual(check["current_head"], reviewed_head)
            self.assertEqual(check["reviewed_remote_head"], reviewed_head)
            self.assertEqual(check["current_remote_head"], reviewed_head)
            self.assertEqual(check["deletion_commands"], [
                ["git", "push", "upstream", "--delete", "refs/heads/feature/cleanup"],
                ["git", "branch", "-d", "--", "feature/cleanup"],
            ])

    def test_unsafe_cleanup_evidence_is_held_for_review(self) -> None:
        unsafe_fixtures = [
            (
                "unknown-hosted-lookup",
                {},
                {"lookup_status": "unknown"},
            ),
            (
                "failed-hosted-lookup",
                {},
                {"lookup_status": "failed", "error": "host unavailable"},
            ),
            (
                "unavailable-hosted-lookup",
                {},
                None,
            ),
            (
                "exact-head-mismatch",
                {"expected_head": "reviewed-head"},
                {
                    "state": "closed",
                    "merged": True,
                    "head_sha": "reviewed-head",
                    "merge_commit_reachable": True,
                },
            ),
            (
                "missing-hosted-head",
                {},
                {
                    "state": "closed",
                    "merged": True,
                    "merge_commit_reachable": True,
                },
            ),
            (
                "closed-but-unmerged-pr",
                {},
                {
                    "state": "closed",
                    "merged": False,
                    "head_sha": "branch-head",
                    "merge_commit_reachable": False,
                },
            ),
            (
                "unreachable-merge-commit",
                {},
                {
                    "state": "closed",
                    "merged": True,
                    "head_sha": "branch-head",
                    "merge_commit_reachable": False,
                },
            ),
        ]
        for name, options, hosted_pr in unsafe_fixtures:
            with self.subTest(name=name):
                decision = audit_repo.classify_branch_for_cleanup(
                    {
                        "branch": f"feature/{name}",
                        "is_current": False,
                        "merged_into_base": True,
                        "head_sha": "branch-head",
                    },
                    hosted_pr=hosted_pr,
                    **options,
                )
                self.assertEqual(decision["bucket"], "review")
                self.assertNotEqual(decision["bucket"], "delete")
                if "lookup" in name:
                    self.assertIn("hosted evidence is missing", decision["reason"])

    def test_merged_hosted_pull_request_is_deletable(self) -> None:
        decision = audit_repo.classify_branch_for_cleanup(
            {
                "branch": "feature/merged-work",
                "is_current": False,
                "is_remote_default": False,
                "merged_into_base": True,
                "head_sha": "branch-head",
            },
            hosted_pr={
                "state": "closed",
                "merged": True,
                "head_sha": "branch-head",
                "merge_commit_reachable": True,
            },
        )
        self.assertEqual(decision, {
            "bucket": "delete",
            "reason": "branch tip is reachable from the base",
        })

    def test_audit_report_surfaces_missing_hosted_evidence_as_review(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            for branch in [
                "feature/unknown",
                "feature/failed",
                "feature/unavailable",
            ]:
                self._git(root, "branch", branch)

            branches, _ = audit_repo.audit_branches(
                root,
                "main",
                hosted_prs={
                    "feature/unknown": {"lookup_status": "unknown"},
                    "feature/failed": {
                        "lookup_status": "failed",
                        "error": "host unavailable",
                    },
                    "feature/unavailable": None,
                },
            )
            by_name = {str(item["branch"]): item for item in branches}

            self.assertEqual(by_name["feature/unknown"]["bucket"], "review")
            self.assertEqual(
                by_name["feature/unknown"]["hosted_lookup"],
                {"status": "unknown"},
            )
            self.assertIn(
                "hosted evidence is missing",
                str(by_name["feature/unknown"]["reason"]),
            )

            self.assertEqual(by_name["feature/failed"]["bucket"], "review")
            self.assertEqual(
                by_name["feature/failed"]["hosted_lookup"],
                {"status": "failed"},
            )
            self.assertIn(
                "hosted evidence is missing",
                str(by_name["feature/failed"]["reason"]),
            )

            self.assertEqual(by_name["feature/unavailable"]["bucket"], "review")
            self.assertEqual(
                by_name["feature/unavailable"]["hosted_lookup"],
                {"status": "unavailable"},
            )
            self.assertIn(
                "hosted evidence is missing",
                str(by_name["feature/unavailable"]["reason"]),
            )
            self.assertNotIn(
                "delete",
                {
                    str(by_name[name]["bucket"])
                    for name in [
                        "feature/unknown",
                        "feature/failed",
                        "feature/unavailable",
                    ]
                },
            )

    def test_hosted_lookup_file_is_read_only_report_input(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._git(root, "branch", "feature/unknown")
            lookup_file = root / "lookups.json"
            lookup_file.write_text(
                json.dumps({"feature/unknown": {"lookup_status": "unknown"}}),
                encoding="utf-8",
            )

            loaded = audit_repo.load_hosted_prs(lookup_file)
            self.assertEqual(
                loaded,
                {"feature/unknown": {"lookup_status": "unknown"}},
            )
            before = self._git(root, "status", "--short")
            branches, _ = audit_repo.audit_branches(
                root,
                "main",
                hosted_prs=loaded,
            )
            after = self._git(root, "status", "--short")

            unknown = next(
                item for item in branches if item["branch"] == "feature/unknown"
            )
            self.assertEqual(unknown["bucket"], "review")
            self.assertEqual(before, after)

    def test_cli_report_keeps_failed_hosted_lookup_in_review(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._git(root, "branch", "feature/failed")
            self._git(root, "branch", "feature/invalid")
            synthetic_marker = "synthetic-token-do-not-log"
            lookup_file = root / "lookups.json"
            lookup_file.write_text(
                json.dumps({
                    "feature/failed": {
                        "lookup_status": "failed",
                        "error": f"connector failed with {synthetic_marker}",
                    },
                    "feature/invalid": {
                        "lookup_status": synthetic_marker,
                        "state": "closed",
                        "merged": True,
                        "head_sha": self._git(root, "rev-parse", "feature/invalid"),
                        "merge_commit_reachable": True,
                    },
                }),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--root",
                    str(root),
                    "--base",
                    "main",
                    "--hosted-lookups",
                    str(lookup_file),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            report = json.loads(result.stdout)
            failed = next(
                item for item in report["branches"]
                if item["branch"] == "feature/failed"
            )

            self.assertEqual(failed["bucket"], "review")
            self.assertEqual(
                failed["hosted_lookup"],
                {"status": "failed"},
            )
            self.assertIn("hosted evidence is missing", failed["reason"])
            self.assertNotEqual(failed["bucket"], "delete")
            invalid = next(
                item for item in report["branches"]
                if item["branch"] == "feature/invalid"
            )
            self.assertEqual(invalid["hosted_lookup"], {"status": "unknown"})
            self.assertEqual(invalid["bucket"], "review")
            self.assertNotIn(synthetic_marker, result.stdout)

    def test_cli_report_keeps_missing_hosted_result_in_review(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._git(root, "branch", "feature/missing")
            lookup_file = root / "lookups.json"
            lookup_file.write_text(
                json.dumps({
                    "feature/other": {
                        "lookup_status": "not_found",
                    },
                }),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--root",
                    str(root),
                    "--base",
                    "main",
                    "--hosted-lookups",
                    str(lookup_file),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            report = json.loads(result.stdout)
            missing = next(
                item for item in report["branches"]
                if item["branch"] == "feature/missing"
            )

            self.assertEqual(missing["bucket"], "review")
            self.assertEqual(missing["hosted_lookup"], {"status": "unavailable"})
            self.assertIn("hosted evidence is missing", missing["reason"])
            self.assertNotEqual(missing["bucket"], "delete")

    def test_cli_rejects_invalid_hosted_lookup_reports_without_branch_decisions(self) -> None:
        invalid_reports = [
            ("malformed-json", '{"feature/candidate":'),
            ("non-object-payload", json.dumps(["feature/candidate"])),
        ]
        for name, contents in invalid_reports:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self._init_repo(root)
                self._git(root, "branch", "feature/candidate")
                lookup_file = root / "lookups.json"
                lookup_file.write_text(contents, encoding="utf-8")

                result = subprocess.run(
                    [
                        sys.executable,
                        str(SCRIPT),
                        "--root",
                        str(root),
                        "--base",
                        "main",
                        "--hosted-lookups",
                        str(lookup_file),
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                )

                self.assertNotEqual(result.returncode, 0)
                error_report = json.loads(result.stdout)
                self.assertIn("error", error_report)
                self.assertNotIn("branches", error_report)
                self.assertNotIn('"bucket": "delete"', result.stdout)
                if name == "malformed-json":
                    self.assertIn("could not read hosted lookup report", error_report["error"])
                else:
                    self.assertIn("must be a JSON object", error_report["error"])

    def test_active_branches_stashes_and_archive_refs_are_protected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._git(root, "branch", "active-work")
            (root / "draft.txt").write_text("keep me\n", encoding="utf-8")
            self._git(root, "stash", "push", "--include-untracked", "-m", "recovery")
            self._git(root, "update-ref", "refs/archive/recovery", "HEAD")

            branches, _ = audit_repo.audit_branches(root, "main")
            names = {str(item["branch"]) for item in branches}
            self.assertIn("main", names)
            self.assertIn("active-work", names)
            self.assertNotIn("refs/stash", names)
            self.assertNotIn("refs/archive/recovery", names)
            self.assertEqual(
                audit_repo.classify_branch_for_cleanup(
                    {
                        "branch": "active-work",
                        "is_current": False,
                        "merged_into_base": True,
                        "head_sha": "branch-head",
                    },
                    hosted_pr={"state": "open", "merged": False, "head_sha": "branch-head"},
                )["bucket"],
                "keep",
            )
            self.assertEqual(
                self._git(root, "show-ref", "--verify", "refs/stash").split()[0],
                self._git(root, "rev-parse", "refs/stash").strip(),
            )
            self.assertEqual(
                self._git(root, "show-ref", "--verify", "refs/archive/recovery").split()[0],
                self._git(root, "rev-parse", "refs/archive/recovery").strip(),
            )

    def test_discovery_does_not_prune_refs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            with patch.object(audit_repo, "run", wraps=audit_repo.run) as run:
                audit_repo.audit_branches(root, "main")
            commands = [" ".join(call.args[0]) for call in run.call_args_list]
            self.assertTrue(commands)
            self.assertTrue(all("prune" not in command for command in commands))

    def test_naming_exceptions_and_violations(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in [
                "SiteTokens.css", "useDebounce.ts", "ChatPane.tsx",
                "My Document.md", "README.md", "robots.txt", "my_file.json",
                "photo.PNG",
            ]:
                (root / name).write_text("x", encoding="utf-8")
            violations = {
                item["path"]: item["reason"]
                for item in audit_repo.audit_naming(root)
            }
            self.assertEqual(violations["SiteTokens.css"], "mixed/camel/Pascal case")
            self.assertEqual(violations["My Document.md"], "contains spaces")
            self.assertEqual(violations["my_file.json"], "uses underscores instead of hyphens")
            self.assertEqual(violations["photo.PNG"], "uppercase extension")
            self.assertNotIn("useDebounce.ts", violations)
            self.assertNotIn("ChatPane.tsx", violations)
            self.assertNotIn("README.md", violations)
            self.assertNotIn("robots.txt", violations)

    def test_nested_detritus_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            nested = root / "docs" / "attached_assets"
            nested.mkdir(parents=True)
            (nested / "note.txt").write_text("x", encoding="utf-8")
            folders = audit_repo.audit_detritus(root)
            self.assertEqual(folders[0]["folder"], "docs/attached_assets")

    def test_missing_base_fails_visibly(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            with self.assertRaises(audit_repo.AuditError):
                audit_repo.ensure_base(root, "origin/main")

    def _merged_branch(
        self, root: Path, name: str = "feature/done", *, push_main: bool = True,
    ) -> str:
        """Publish a branch, merge it into main, and return its tip."""
        self._git(root, "switch", "-q", "-c", name)
        self._git(root, "commit", "-q", "--allow-empty", "-m", f"work on {name}")
        self._git(root, "push", "-qu", "origin", name)
        head = self._git(root, "rev-parse", "HEAD").strip()
        self._git(root, "switch", "-q", "main")
        self._git(root, "merge", "-q", "--ff-only", name)
        if push_main:
            self._git(root, "push", "-q", "origin", "main")
        return head

    def _assert_held(self, check: dict, bucket: str, reason: str) -> None:
        self.assertEqual(check["bucket"], bucket, check["reason"])
        self.assertIn(reason, check["reason"])
        self.assertEqual(check["deletion_commands"], [])

    def test_pre_delete_requires_merge_into_the_remote_tracking_base(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._add_remote(root, root)
            head = self._merged_branch(root, push_main=False)
            for base in ("origin/main", "main"):
                with self.subTest(base=base):
                    self._assert_held(
                        audit_repo.prepare_branch_deletion(
                            root, "feature/done", head, base=base,
                        ),
                        "review", "not in refs/remotes/origin/main",
                    )
                    branches, _ = audit_repo.audit_branches(root, base)
                    done = next(i for i in branches if i["branch"] == "feature/done")
                    self.assertFalse(done["merged_into_base"])

            self._git(root, "push", "-q", "origin", "main")
            check = audit_repo.prepare_branch_deletion(root, "feature/done", head)
            self.assertEqual(check["bucket"], "delete", check["reason"])

    def test_pre_delete_requires_merge_into_the_current_checkout(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._add_remote(root, root)
            self._git(root, "branch", "older")
            head = self._merged_branch(root)
            self._git(root, "switch", "-q", "older")
            self._assert_held(
                audit_repo.prepare_branch_deletion(root, "feature/done", head),
                "review", "not in HEAD",
            )
            self._git(root, "switch", "-q", "--detach", "main")
            self._assert_held(
                audit_repo.prepare_branch_deletion(root, "feature/done", head),
                "review", "HEAD is detached",
            )
            hosted = {"feature/done": {
                "state": "closed", "merged": True, "head_sha": head,
                "merge_commit_reachable": True,
            }}
            branches, _ = audit_repo.audit_branches(root, "origin/main", hosted_prs=hosted)
            done = next(i for i in branches if i["branch"] == "feature/done")
            self.assertEqual(done["bucket"], "review")

    def test_pre_delete_checks_an_upstream_that_git_branch_would_check(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._add_remote(root, root)
            self._git(root, "push", "-q", "origin", "main:refs/heads/older")
            head = self._merged_branch(root)
            self._git(root, "branch", "-q", "-u", "origin/older", "feature/done")
            self._assert_held(
                audit_repo.prepare_branch_deletion(root, "feature/done", head),
                "review", "not in refs/remotes/origin/older",
            )

    def test_pre_delete_requires_the_remote_tip_in_the_base(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            remote = self._add_remote(root, root)
            head = self._merged_branch(root)
            tree = self._git(root, "rev-parse", "HEAD^{tree}").strip()

            # The object exists only on the remote, then also locally.
            self._git(remote, "config", "user.email", "test@example.com")
            self._git(remote, "config", "user.name", "Remote Writer")
            tip = self._git(
                remote, "commit-tree", tree, "-p", head, "-m", "remote only",
            ).strip()
            self._git(remote, "update-ref", "refs/heads/feature/done", tip)
            for reason in ("not available locally", "remote branch commits are not in"):
                with self.subTest(reason=reason):
                    self._assert_held(
                        audit_repo.prepare_branch_deletion(
                            root, "feature/done", head, reviewed_remote_head=tip,
                        ),
                        "review", reason,
                    )
                self._git(root, "fetch", "-q", "origin")

    def test_pre_delete_base_spellings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            remote = self._add_remote(root, root)
            head = self._merged_branch(root)
            self._git(root, "branch", "-q", "-m", "main", "master")
            self._git(root, "push", "-qu", "origin", "master")
            self._git(remote, "symbolic-ref", "HEAD", "refs/heads/master")
            self._git(root, "remote", "set-head", "origin", "master")
            self._git(root, "branch", "local-only")
            master = self._git(root, "rev-parse", "master").strip()
            # A second checkout frees master, so only the base rule protects it.
            self._git(root, "switch", "-q", "-c", "elsewhere")

            for base in (
                "origin/HEAD", "origin", "remotes/origin/master",
                "refs/remotes/origin/master", "heads/master", "master",
                "master@{u}",
            ):
                with self.subTest(base=base):
                    self._assert_held(
                        audit_repo.prepare_branch_deletion(root, "master", master, base=base),
                        "keep", "base branch",
                    )
                    check = audit_repo.prepare_branch_deletion(
                        root, "feature/done", head, base=base,
                    )
                    self.assertEqual(check["bucket"], "delete", check["reason"])
                    branches, _ = audit_repo.audit_branches(root, base)
                    item = next(i for i in branches if i["branch"] == "master")
                    self.assertTrue(item["is_base"])

            for base in ("master~0", master, "local-only"):
                with self.subTest(base=base):
                    self._assert_held(
                        audit_repo.prepare_branch_deletion(root, "master", master, base=base),
                        "keep", "default branch",
                    )
                    self._assert_held(
                        audit_repo.prepare_branch_deletion(
                            root, "feature/done", head, base=base,
                        ),
                        "review", "not a remote-tracking branch",
                    )
                    branches, _ = audit_repo.audit_branches(root, base)
                    self.assertEqual({i["merged_into_base"] for i in branches}, {None})

            with self.assertRaises(audit_repo.AuditError):
                audit_repo.prepare_branch_deletion(
                    root, "feature/done", head, base="nonexistent",
                )

    def test_pre_delete_protects_the_remote_default_branch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            remote = self._add_remote(root, root)
            head = self._merged_branch(root, "trunk")
            self._git(remote, "symbolic-ref", "HEAD", "refs/heads/trunk")
            self._assert_held(
                audit_repo.prepare_branch_deletion(root, "trunk", head),
                "keep", "default branch of origin",
            )
            # A remote HEAD that names no existing branch reports no default.
            self._git(remote, "symbolic-ref", "HEAD", "refs/heads/absent")
            self._assert_held(
                audit_repo.prepare_branch_deletion(root, "trunk", head),
                "review", "could not determine the default branch",
            )

    def test_branches_used_by_another_worktree_are_kept(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._add_remote(root, root)
            names = ["feature/open", "feature/rebase", "feature/bisect"]
            heads = {name: self._merged_branch(root, name) for name in names}
            for name in names:
                linked = root / "linked" / name.rpartition("/")[2]
                self._git(root, "worktree", "add", "-q", str(linked), name)
                if name == "feature/rebase":
                    # A failing step stops the rebase with a detached HEAD.
                    with self.assertRaises(subprocess.CalledProcessError):
                        self._git(linked, "rebase", "--force-rebase", "--exec", "false", "HEAD~1")
                if name == "feature/bisect":
                    self._git(linked, "bisect", "start", "HEAD", "HEAD~2")

            hosted = {name: {
                "state": "closed", "merged": True, "head_sha": heads[name],
                "merge_commit_reachable": True,
            } for name in names}
            branches, _ = audit_repo.audit_branches(root, "origin/main", hosted_prs=hosted)
            ledger = {item["branch"]: item for item in branches}
            for name, reason in zip(
                names, ["checked out", "rebase or bisect", "rebase or bisect"],
            ):
                with self.subTest(name=name):
                    self._assert_held(
                        audit_repo.prepare_branch_deletion(root, name, heads[name]),
                        "keep", reason,
                    )
                    self.assertEqual(ledger[name]["bucket"], "keep")
                    self.assertIn(reason, ledger[name]["reason"])

    def test_pre_delete_holds_when_the_remote_base_was_deleted_or_rewound(self) -> None:
        for change in ("deleted", "rewound", "symbolic"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self._init_repo(root)
                remote = self._add_remote(root, root)
                before = self._git(root, "rev-parse", "HEAD").strip()
                head = self._merged_branch(root, push_main=False)
                self._git(root, "push", "-q", "origin", "main:refs/heads/int")
                check = audit_repo.prepare_branch_deletion(
                    root, "feature/done", head, base="origin/int",
                )
                self.assertEqual(check["bucket"], "delete", check["reason"])
                if change == "deleted":
                    self._git(remote, "update-ref", "-d", "refs/heads/int")
                    reason = "no longer exists on origin"
                elif change == "rewound":
                    self._git(remote, "update-ref", "refs/heads/int", before)
                    reason = "moved on origin"
                else:
                    self._git(remote, "symbolic-ref", "refs/heads/int", "refs/heads/feature/done")
                    reason = "base branch int is a symbolic ref"
                self._assert_held(
                    audit_repo.prepare_branch_deletion(
                        root, "feature/done", head, base="origin/int",
                    ),
                    "review", reason,
                )
                result = subprocess.run(
                    [
                        sys.executable, str(SCRIPT), "--root", str(root), "--fetch",
                        "--check-delete", "--branch", "feature/done",
                        "--reviewed-head", head, "--base", "origin/int",
                    ],
                    check=True, capture_output=True, text=True,
                )
                self.assertEqual(json.loads(result.stdout)["bucket"], "review")

    def test_pre_delete_holds_symbolic_refs_and_separate_push_urls(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            remote = self._add_remote(root, root)
            head = self._merged_branch(root)
            other = str(root / "other.git")
            for option, undo in (
                ("--push", ["config", "--unset-all", "remote.origin.pushurl"]),
                ("--add", ["remote", "set-url", "--delete", "origin", "other.git$"]),
            ):
                with self.subTest(option=option):
                    self._git(root, "remote", "set-url", option, "origin", other)
                    self._assert_held(
                        audit_repo.prepare_branch_deletion(root, "feature/done", head),
                        "review", "pushes to a different URL",
                    )
                self._git(root, *undo)
            self._git(remote, "symbolic-ref", "refs/heads/feature/done", "refs/heads/main")
            self._assert_held(
                audit_repo.prepare_branch_deletion(
                    root, "feature/done", head, reviewed_remote_head=head,
                ),
                "review", "symbolic ref on origin",
            )

    def test_emitted_commands_delete_the_branch_and_not_a_tag(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            remote = self._add_remote(root, root)
            head = self._merged_branch(root)
            self._git(root, "tag", "feature/done")
            self._git(root, "push", "-q", "origin", "refs/tags/feature/done")
            check = audit_repo.prepare_branch_deletion(root, "feature/done", head)
            self.assertEqual(check["bucket"], "delete", check["reason"])
            for command in check["deletion_commands"]:
                self.assertEqual(command[0], "git")
                self._git(root, *command[1:])
            for repository in (root, remote):
                refs = self._git(repository, "for-each-ref", "--format=%(refname)")
                self.assertNotIn("refs/heads/feature/done", refs)
                self.assertIn("refs/tags/feature/done", refs)

    def test_audit_report_protects_remote_default_and_squash_merged_branches(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._init_repo(root)
            self._add_remote(root, root)
            heads = {n: self._merged_branch(root, n) for n in ("trunk", "feature/done")}
            self._git(root, "switch", "-q", "-c", "feature/squashed")
            self._git(root, "commit", "-q", "--allow-empty", "-m", "squashed work")
            heads["feature/squashed"] = self._git(root, "rev-parse", "HEAD").strip()
            self._git(root, "switch", "-q", "main")
            hosted = {name: {
                "state": "closed", "merged": True, "head_sha": head,
                "merge_commit_reachable": True,
            } for name, head in heads.items()}

            def buckets() -> dict:
                branches, _ = audit_repo.audit_branches(root, "origin/main", hosted_prs=hosted)
                return {i["branch"]: (i["bucket"], i["reason"]) for i in branches}

            unknown = buckets()
            for name in ("trunk", "feature/done"):
                self.assertEqual(unknown[name][0], "review")
                self.assertIn("default branch is unknown", unknown[name][1])
            self._git(root, "remote", "set-head", "origin", "trunk")
            known = buckets()
            self.assertEqual(known["trunk"], ("keep", "default branch of a remote"))
            self.assertEqual(known["feature/done"][0], "delete")
            self.assertEqual(known["feature/squashed"][0], "review")
            self.assertIn("squash merge", known["feature/squashed"][1])

    @staticmethod
    def _git(root: Path, *args: str) -> str:
        result = subprocess.run(
            ["git", *args],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout

    def _init_repo(self, root: Path) -> None:
        self._git(root, "init", "-q", "-b", "main")
        self._git(root, "config", "user.email", "test@example.com")
        self._git(root, "config", "user.name", "Audit Test")
        (root / "README.md").write_text("fixture\n", encoding="utf-8")
        self._git(root, "add", "README.md")
        self._git(root, "commit", "-qm", "initial")

    def _add_remote(self, root: Path, directory: Path) -> Path:
        remote = directory / "remote.git"
        subprocess.run(
            ["git", "init", "-q", "--bare", "-b", "main", str(remote)],
            check=True,
            capture_output=True,
            text=True,
        )
        self._git(root, "remote", "add", "origin", str(remote))
        self._git(root, "push", "-q", "origin", "main")
        return remote


if __name__ == "__main__":
    unittest.main()
