"""Tests for .claude/hooks/guard_files.py: secrets files, and the doc-keeper Markdown-only rule."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / ".claude" / "hooks" / "guard_files.py"


def run_hook(payload, project_dir=ROOT):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(project_dir))
    stdin = payload if isinstance(payload, str) else json.dumps(payload)
    result = subprocess.run(
        [sys.executable, str(HOOK)], input=stdin, capture_output=True, text=True, env=env
    )
    return result.returncode, result.stderr


def call(path, agent_type=None, tool="Write"):
    payload = {"tool_name": tool, "tool_input": {"file_path": path}, "cwd": str(ROOT)}
    if agent_type is not None:
        payload["agent_type"] = agent_type
    return run_hook(payload)


@pytest.mark.parametrize(
    "path",
    [
        "README.md",
        "CHANGELOG.md",
        "docs/PIPELINE-EVIDENCE.md",
        "docs/reports/2026-12-16-first-deploy.md",
        str(ROOT / "docs" / "reports" / "x.md"),
        str(ROOT / "README.md"),
    ],
)
def test_doc_keeper_may_write_docs(path):
    assert call(path, "doc-keeper")[0] == 0


@pytest.mark.parametrize(
    "path",
    [
        "app/main.py",
        "CLAUDE.md",
        "SPEC.md",
        "SETUP.md",
        ".claude/agents/doc-keeper.md",
        ".claude/settings.json",
        "chart/values.yaml",
        "docs/notes.txt",
        "docs/evil.py",
        "docs/../app/main.md",
        "docs/../../outside/docs/x.md",
        str(ROOT.parent / "README.md"),
        "README.md.py",
        "",
        # Files Claude Code reads as instructions or skills.
        "docs/CLAUDE.md",
        "docs/reports/claude.md",
        "docs/CLAUDE.local.md",
        "docs/AGENTS.md",
        "docs/.claude/skills/x/SKILL.md",
        "docs/skills/x/SKILL.md",
        "docs/.hidden.md",
        # Windows tricks: alternate data stream, trailing dot or space.
        "docs/evil.py:.md",
        "docs/x.md:stream",
        "docs/x.md.",
        "docs/x.md ",
    ],
)
def test_doc_keeper_blocked_outside_docs(path):
    code, err = call(path, "doc-keeper")
    assert code == 2
    assert "doc-keeper" in err


def test_doc_keeper_blocked_from_other_tools():
    code, err = call("README.md", "doc-keeper", tool="NotebookEdit")
    assert code == 2
    assert "NotebookEdit" in err


def test_doc_keeper_missing_tool_input_blocked():
    code, _ = run_hook({"tool_name": "Write", "agent_type": "doc-keeper"})
    assert code == 2


@pytest.mark.parametrize("agent_type", [None, "", "test-writer", "Doc-Keeper"])
def test_other_agents_not_limited_to_docs(agent_type):
    assert call("app/main.py", agent_type)[0] == 0


@pytest.mark.parametrize(
    "path",
    [".env", "app/.env.local", "certs/server.pem", "id.key",
     ".env::$DATA", ".env ", "id.key.", ".ENV"],
)
@pytest.mark.parametrize("agent_type", [None, "doc-keeper"])
def test_secrets_files_blocked_for_everyone(path, agent_type):
    assert call(path, agent_type)[0] == 2


def test_env_example_allowed_for_main_agent():
    assert call(".env.example")[0] == 0


@pytest.mark.parametrize("bad", ["", "not json", "[]", "null"])
def test_bad_input_blocks(bad):
    assert run_hook(bad)[0] == 2


def test_doc_keeper_may_use_edit_on_docs():
    assert call("docs/PIPELINE-EVIDENCE.md", "doc-keeper", tool="Edit")[0] == 0


def test_doc_keeper_blocked_from_multiedit():
    assert call("README.md", "doc-keeper", tool="MultiEdit")[0] == 2


def test_doc_keeper_upper_case_md_allowed():
    assert call("docs/reports/NOTES.MD", "doc-keeper")[0] == 0


def test_secrets_file_via_notebook_path_blocked():
    payload = {"tool_name": "NotebookEdit", "tool_input": {"notebook_path": ".env"}}
    assert run_hook(payload)[0] == 2


def test_doc_keeper_blocked_without_project_dir():
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
    payload = {"tool_name": "Write", "agent_type": "doc-keeper", "cwd": str(ROOT),
               "tool_input": {"file_path": "README.md"}}
    result = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload),
                            capture_output=True, text=True, env=env)
    assert result.returncode == 2


def test_doc_keeper_link_out_of_docs_blocked(tmp_path):
    project = tmp_path / "project"
    (project / "docs").mkdir(parents=True)
    (project / "app").mkdir()
    try:
        os.symlink(project / "app", project / "docs" / "link", target_is_directory=True)
    except OSError:
        pytest.skip("this machine does not allow creating symlinks")
    payload = {"tool_name": "Write", "agent_type": "doc-keeper",
               "tool_input": {"file_path": "docs/link/x.md"}}
    assert run_hook(payload, project_dir=project)[0] == 2
    payload["tool_input"]["file_path"] = "docs/x.md"
    assert run_hook(payload, project_dir=project)[0] == 0


@pytest.mark.skipif(os.name != "nt", reason="drive letters are Windows-only")
def test_doc_keeper_other_drive_blocked():
    other = "Y:\\" if str(ROOT).upper().startswith("Z:") else "Z:\\"
    assert call(other + "docs\\x.md", "doc-keeper")[0] == 2


@pytest.mark.skipif(os.name == "nt", reason="on Windows a backslash is a separator")
def test_backslash_name_at_root_blocked_on_linux():
    assert call("docs\\x.md", "doc-keeper")[0] == 2


@pytest.mark.parametrize("path", [["a.md"], 5, {"x": 1}])
def test_non_text_path_blocks(path):
    assert run_hook({"tool_name": "Write", "tool_input": {"file_path": path}})[0] == 2
