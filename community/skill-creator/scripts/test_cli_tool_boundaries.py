"""Check that the optimization subprocesses expose only the tools they need."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from scripts import improve_description, run_eval


class ClaudeToolBoundaryTests(unittest.TestCase):
    def test_trigger_eval_keeps_skill_invocation_without_other_tools(self):
        with tempfile.TemporaryDirectory() as project_root:
            skill_name = "sample-2"
            command_name = "sample-2-skill-cafefeed"
            events = [
                {"type": "stream_event", "event": {"type": "content_block_start",
                 "content_block": {"type": "tool_use", "name": "Skill"}}},
                {"type": "stream_event", "event": {"type": "content_block_delta",
                 "delta": {"type": "input_json_delta",
                           "partial_json": json.dumps({"skill": command_name})}}},
            ]
            stream = ("\n".join(json.dumps(event) for event in events) + "\n").encode()
            process = Mock()
            process.poll.return_value = None
            process.stdout.fileno.return_value = 123
            with (
                patch.object(run_eval.uuid, "uuid4", return_value=SimpleNamespace(hex="cafefeed")),
                patch.object(run_eval.subprocess, "Popen", return_value=process) as launch,
                patch.object(run_eval.select, "select", return_value=([process.stdout], [], [])),
                patch.object(run_eval.os, "read", return_value=stream),
            ):
                triggered = run_eval.run_single_query(
                    "A realistic trigger query", skill_name, "Sample description", 5, project_root
                )
            self.assertTrue(triggered)
            argv = launch.call_args.args[0]
            self.assertEqual(argv[argv.index("--tools") + 1], "Skill")
            self.assertEqual(argv[argv.index("--allowedTools") + 1], "Skill")
            self.assertEqual(argv[argv.index("--disallowedTools") + 1], "mcp__*")
            self.assertIn("--strict-mcp-config", argv)
            self.assertEqual(json.loads(argv[argv.index("--mcp-config") + 1]), {"mcpServers": {}})
            self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")
            self.assertNotIn("--bare", argv)
            self.assertNotIn("--restricted", argv)
            self.assertEqual(launch.call_args.kwargs["cwd"], project_root)
            self.assertFalse((Path(project_root) / ".claude" / "commands" / f"{command_name}.md").exists())
            process.kill.assert_called_once()
            process.wait.assert_called_once()

    def test_trigger_rejects_invalid_name_before_creating_command(self):
        with tempfile.TemporaryDirectory() as project_root:
            with patch.object(run_eval.subprocess, "Popen") as launch:
                with self.assertRaisesRegex(ValueError, "Skill name must use"):
                    run_eval.run_single_query("Example query", "Example Skill", "Description", 5, project_root)

            self.assertFalse((Path(project_root) / ".claude").exists())
            launch.assert_not_called()

    def test_trigger_uses_current_git_workspace_when_a_parent_has_claude_settings(self):
        with tempfile.TemporaryDirectory() as temporary:
            outer = Path(temporary).resolve()
            (outer / ".claude").mkdir()
            project = outer / "project"
            nested = project / "src"
            nested.mkdir(parents=True)
            (project / ".git").write_text("gitdir: ../worktrees/project\n", encoding="utf-8")
            with patch.object(Path, "cwd", return_value=nested):
                self.assertEqual(run_eval.find_project_root(), project)

    def test_trigger_preserves_an_existing_command_on_name_collision(self):
        with tempfile.TemporaryDirectory() as project_root:
            directory = Path(project_root) / ".claude" / "commands"
            directory.mkdir(parents=True)
            command = directory / "sample-2-skill-cafefeed.md"
            command.write_text("Existing project command\n", encoding="utf-8")
            with (
                patch.object(run_eval.uuid, "uuid4", return_value=SimpleNamespace(hex="cafefeed")),
                patch.object(run_eval.subprocess, "Popen") as launch,
            ):
                with self.assertRaises(FileExistsError):
                    run_eval.run_single_query("Example query", "sample-2", "Description", 5, project_root)
            self.assertEqual(command.read_text(encoding="utf-8"), "Existing project command\n")
            launch.assert_not_called()

    def test_eval_cli_rejects_invalid_name_before_starting_workers(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            fixture = Path(temp_dir)
            (fixture / "SKILL.md").write_text("---\nname: Example Skill\ndescription: Example\n---\n")
            eval_set = fixture / "evals.json"
            eval_set.write_text(json.dumps([{"query": "Example query", "should_trigger": True}]))
            args = ["run_eval", "--eval-set", str(eval_set), "--skill-path", str(fixture)]
            with patch.object(sys, "argv", args), patch.object(run_eval, "ProcessPoolExecutor") as workers:
                with self.assertRaisesRegex(ValueError, "Skill name must use"):
                    run_eval.main()

            workers.assert_not_called()

    def test_description_improvement_has_no_tools_or_prompts(self):
        response = SimpleNamespace(returncode=0, stdout="Improved description", stderr="")
        with patch.object(improve_description.subprocess, "run", return_value=response) as launch:
            result = improve_description._call_claude("Review this description", None)
        self.assertEqual(result, "Improved description")
        argv = launch.call_args.args[0]
        self.assertEqual(argv[argv.index("--tools") + 1], "")
        self.assertEqual(argv[argv.index("--disallowedTools") + 1], "mcp__*")
        self.assertIn("--strict-mcp-config", argv)
        self.assertEqual(json.loads(argv[argv.index("--mcp-config") + 1]), {"mcpServers": {}})
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")
        self.assertEqual(launch.call_args.kwargs["input"], "Review this description")
        self.assertNotIn("--bare", argv)
        self.assertNotIn("--restricted", argv)


if __name__ == "__main__":
    unittest.main()
