"""Tests for .claude/hooks/guard_bash.py, which guards both the Bash and the PowerShell tool."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parent.parent / ".claude" / "hooks" / "guard_bash.py"
SHELL_TOOLS = ["Bash", "PowerShell"]


def run(command, tool="Bash"):
    payload = json.dumps({"tool_name": tool, "tool_input": {"command": command}})
    return subprocess.run([sys.executable, str(HOOK)], input=payload,
                          capture_output=True, text=True).returncode


# Commands every shell tool must block, written the way each shell is usually written.
BLOCKED = [
    # .env files
    "cat .env", "cat app/.env.local", "type '.env'", "cp x >.env",
    "Get-Content .env", "Get-Content -Path app\\.env.local", "gc '.env'",
    # push / merge / GitHub settings
    "git push", "git -C repo push origin main", "git merge main", "gh pr merge 3",
    "gh api repos/x/y", "gh repo edit --visibility public",
    # recursive force delete
    "rm -rf build", "rm -fr build",
    "Remove-Item -Recurse -Force build", "Remove-Item build -Force -Recurse",
    "remove-item -r -fo build", "rm -r -fo build", "ri build -Recurse -Force",
    "rd build -Recurse -Force", "del build -Force -Recurse",
    "rm -Rf build", "rm -r -f build", "rm -f -r build", "rm --recursive --force build",
    "Remove-Item -Recurse:$true -Force:$true build", "cmd /c rd /s /q build", "rmdir /S build",
    # deploys
    "kubectl apply -f x.yaml", "helm install myapp ./chart", "docker push myapp",
    "kubectl -n prod apply -f x", "kubectl --context prod delete pod x", "helm -n prod install a ./chart",
    "docker image push x", "docker buildx build --push .",
    # more GitHub settings
    "gh secret set TOKEN", "gh variable set X", "gh repo delete x/y",
    # capital letters (PowerShell and Windows ignore case)
    "Git push", "GIT merge main", "GH pr merge 3", "Kubectl apply -f x", "Helm install a .",
    "Docker push x", "Get-Content .ENV", "RM -RF build",
    # program.exe and quoted program names
    "git.exe push", "gh.exe pr merge 3", "kubectl.exe apply -f x", "docker.exe push x",
    "& \"git\" push", "& 'gh' pr merge 3", "git -C \"my repo\" push",
    # PowerShell backtick escapes and line continuation
    "g`it push", "Get-Content .e`nv", "git `\npush", "Remove-Item build `\n -Recurse -Force",
]

ALLOWED = [
    "cat .env.example", "Get-Content .env.example", "pytest", "echo envelope",
    "git status", "git commit -m 'note: push later'", "git log --format=%H",
    "Remove-Item build", "Remove-Item -Recurse build", "Remove-Item -Force x.txt",
    "Get-ChildItem -Recurse -Force", "Remove-Item -Recurse build; Get-Item x -Force",
    "Remove-Item -Recurse x | Write-Output -Force", "Remove-Item -Recurse -Filter *.tmp",
    "rm -r build", "rm -f x.txt", "rd build",
    "kubectl get pods", "kubectl config set-context dev", "helm lint ./chart",
    "docker build -t myapp .", "gh pr view 3", "gh repo view",
]


# The hook doesn't look at tool_name, so running every case for both tools checks the same
# logic twice; what proves PowerShell is covered is the matcher test in test_settings.py.
# Both are kept so a future tool-specific branch in the hook can't skip one of them.
@pytest.mark.parametrize("tool", SHELL_TOOLS)
@pytest.mark.parametrize("command", BLOCKED)
def test_risky_commands_blocked(command, tool):
    assert run(command, tool) == 2


@pytest.mark.parametrize("tool", SHELL_TOOLS)
@pytest.mark.parametrize("command", ALLOWED)
def test_ordinary_commands_allowed(command, tool):
    assert run(command, tool) == 0


@pytest.mark.parametrize("bad", ["", "not json", "null", '{"tool_input": {"command": 5}}'])
def test_bad_input_blocks(bad):
    result = subprocess.run([sys.executable, str(HOOK)], input=bad, capture_output=True, text=True)
    assert result.returncode == 2
