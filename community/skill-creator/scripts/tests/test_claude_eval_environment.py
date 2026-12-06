"""Exercise the Claude launch paths without starting Claude or using credentials."""

import io
import os
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from scripts import improve_description, run_eval


CLAUDE_SETTINGS = {
    "PATH": "/fixture/bin",
    "HOME": "/fixture/home",
    "CLAUDE_CONFIG_DIR": "/fixture/claude",
    "ANTHROPIC_API_KEY": "fixture-anthropic-value",
    "ANTHROPIC_AUTH_TOKEN": "fixture-gateway-value",
    "CLAUDE_CODE_OAUTH_TOKEN": "fixture-oauth-value",
    "ANTHROPIC_BASE_URL": "https://gateway.example.invalid",
    "ANTHROPIC_MODEL": "fixture-model",
    "CLAUDE_CODE_USE_VERTEX": "1",
    "ANTHROPIC_VERTEX_BASE_URL": "https://vertex.example.invalid",
    "HTTPS_PROXY": "https://proxy.example.invalid",
    "NO_PROXY": "example.invalid",
    "NODE_EXTRA_CA_CERTS": "/fixture/cert.pem",
    "LC_CTYPE": "C",
    "DO_NOT_TRACK": "1",
    "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1",
}

UNRELATED = {
    "GITHUB_TOKEN": "fixture-unrelated-value",
    "OPENAI_API_KEY": "fixture-unrelated-key",
    "NODE_OPTIONS": "fixture-unrelated-option",
    "CLAUDECODE": "1",
}

AWS_AUTH_SETTINGS = {
    "AWS_ACCESS_KEY_ID": "fixture-aws-access-key-id",
    "AWS_SECRET_ACCESS_KEY": "fixture-aws-secret-access-key",
    "AWS_SESSION_TOKEN": "fixture-aws-session-token",
    "AWS_BEARER_TOKEN_BEDROCK": "fixture-bedrock-bearer-token",
    "ANTHROPIC_AWS_API_KEY": "fixture-claude-aws-workspace-key",
}


class ClaudeEvalEnvironmentTests(unittest.TestCase):
    def test_description_subprocess_uses_scoped_environment(self):
        response = CompletedProcess([], 0, stdout="Example description", stderr="")
        with patch.dict(os.environ, CLAUDE_SETTINGS | UNRELATED | AWS_AUTH_SETTINGS, clear=True):
            with patch.object(improve_description.subprocess, "run", return_value=response) as launch:
                actual = improve_description._call_claude("Example prompt", "example-model")
            self.assertEqual(UNRELATED["GITHUB_TOKEN"], os.environ["GITHUB_TOKEN"])

        self.assertEqual("Example description", actual)
        self.assertEqual(CLAUDE_SETTINGS, launch.call_args.kwargs["env"])
        self.assertEqual("Example prompt", launch.call_args.kwargs["input"])

    def test_description_subprocess_retains_explicit_bedrock_authentication(self):
        bedrock_settings = {"PATH": "/fixture/bin", "CLAUDE_CODE_USE_BEDROCK": "1"} | AWS_AUTH_SETTINGS
        expected = {name: value for name, value in bedrock_settings.items() if name != "ANTHROPIC_AWS_API_KEY"}
        response = CompletedProcess([], 0, stdout="Example description", stderr="")
        with patch.dict(os.environ, bedrock_settings | UNRELATED, clear=True):
            with patch.object(improve_description.subprocess, "run", return_value=response) as launch:
                improve_description._call_claude("Example prompt", "example-model")

        self.assertEqual(expected, launch.call_args.kwargs["env"])

    def test_description_subprocess_retains_explicit_claude_aws_authentication(self):
        claude_aws_settings = {
            "CLAUDE_CODE_USE_ANTHROPIC_AWS": "1",
            "ANTHROPIC_AWS_WORKSPACE_ID": "fixture-workspace-id",
        } | AWS_AUTH_SETTINGS
        expected = {name: value for name, value in claude_aws_settings.items() if name != "AWS_BEARER_TOKEN_BEDROCK"}
        response = CompletedProcess([], 0, stdout="Example description", stderr="")
        with patch.dict(os.environ, claude_aws_settings | UNRELATED, clear=True):
            with patch.object(improve_description.subprocess, "run", return_value=response) as launch:
                improve_description._call_claude("Example prompt", "example-model")

        self.assertEqual(expected, launch.call_args.kwargs["env"])

    def test_trigger_subprocess_uses_scoped_environment_and_removes_fixture(self):
        process = Mock()
        process.poll.return_value = 0
        process.stdout = io.BytesIO(b"")
        with TemporaryDirectory() as temp_dir:
            with patch.dict(os.environ, CLAUDE_SETTINGS | UNRELATED, clear=True):
                with patch.object(run_eval.subprocess, "Popen", return_value=process) as launch:
                    triggered = run_eval.run_single_query(
                        "Example query", "example-skill", "Example description", 5, temp_dir
                    )
            self.assertEqual([], list((Path(temp_dir) / ".claude" / "commands").iterdir()))

        self.assertFalse(triggered)
        self.assertEqual(CLAUDE_SETTINGS, launch.call_args.kwargs["env"])
        self.assertEqual(temp_dir, launch.call_args.kwargs["cwd"])


if __name__ == "__main__":
    unittest.main()
