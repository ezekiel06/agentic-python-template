"""Tests for the .env rule in .claude/hooks/guard_bash.py."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parent.parent / ".claude" / "hooks" / "guard_bash.py"


def run(command):
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
    return subprocess.run([sys.executable, str(HOOK)], input=payload,
                          capture_output=True, text=True).returncode


@pytest.mark.parametrize("command", ["cat .env", "cat app/.env.local", "type '.env'", "cp x >.env"])
def test_commands_naming_env_blocked(command):
    assert run(command) == 2


@pytest.mark.parametrize("command", ["cat .env.example", "pytest", "echo envelope"])
def test_other_commands_allowed(command):
    assert run(command) == 0
