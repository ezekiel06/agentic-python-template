"""Checks .claude/settings.json keeps its guard rules: the read-deny rules for .env and key
files, and the hooks wired to the right tools.

pytest can't run Claude Code's permission engine, so this pins the rules themselves.
The deny rules follow https://code.claude.com/docs/en/permissions: a bare file name matches
at any depth, and a `!` rule carves a file out only of deny rules listed before it in the
same settings file (an allow rule can't make an exception to a deny rule).
"""
import json
from pathlib import Path

SETTINGS = Path(__file__).resolve().parent.parent / ".claude" / "settings.json"


def load_settings():
    return json.loads(SETTINGS.read_text(encoding="utf-8"))


def deny_rules():
    return load_settings().get("permissions", {}).get("deny", [])


def test_env_files_denied():
    rules = deny_rules()
    assert "Read(.env)" in rules
    assert "Read(.env.*)" in rules


def test_key_files_denied():
    rules = deny_rules()
    assert "Read(*.pem)" in rules
    assert "Read(*.key)" in rules


def test_env_example_carved_out_after_the_deny_rules():
    rules = deny_rules()
    assert "Read(!.env.example)" in rules
    # Last, as SETUP.md asks, so a rule added later can't land after it by accident.
    assert rules[-1] == "Read(!.env.example)"


def test_shell_guard_covers_bash_and_powershell():
    matchers = [set(h["matcher"].split("|")) for h in load_settings()["hooks"]["PreToolUse"]]
    assert any({"Bash", "PowerShell"} <= m for m in matchers)


def test_env_example_not_in_allow_list():
    # An allow rule can't override a deny rule, so it would only mislead a reader.
    allow = load_settings().get("permissions", {}).get("allow", [])
    assert not any("Read(" in rule and ".env" in rule for rule in allow)


def test_file_guard_hook_still_wired():
    matchers = [set(h["matcher"].split("|")) for h in load_settings()["hooks"]["PreToolUse"]]
    assert any({"Edit", "Write", "MultiEdit", "NotebookEdit"} <= m for m in matchers)


def test_deny_rules_not_moved_to_local_settings():
    # settings.local.json is git-ignored, so rules there would not reach a new clone.
    local = SETTINGS.with_name("settings.local.json")
    if local.exists():
        deny = json.loads(local.read_text(encoding="utf-8")).get("permissions", {}).get("deny", [])
        assert "Read(!.env.example)" not in deny
