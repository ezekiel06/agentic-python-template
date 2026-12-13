"""PreToolUse hook: blocks risky shell commands. Exit 2 = block (reason on stderr)."""
import json, re, sys

try:
    data = json.load(sys.stdin)
    cmd = (data.get("tool_input") or {}).get("command") or ""
except Exception:
    print("Blocked: could not read hook input", file=sys.stderr)
    sys.exit(2)

rules = [
    # Options before the subcommand are allowed for, so "git -C dir push" and
    # "git -c key=value merge" are caught too (but not the word "push" in a commit message).
    (r"\bgit(\s+-[cC]\s+\S+|\s+-\S+)*\s+push\b", "Agents don't push. The project owner pushes and approves merges."),
    (r"\bgit(\s+-[cC]\s+\S+|\s+-\S+)*\s+merge\b", "Agents don't merge. The project owner approves merges."),
    (r"\bgh\s+pr\s+merge\b", "Agents don't merge PRs. The project owner clicks Merge."),
    (r"\bgh\s+(api|ruleset|repo\s+edit)\b", "Agents don't change GitHub settings."),
    (r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*r", "Recursive force delete is blocked."),
    (r"\bkubectl\s+(apply|delete|create|replace|patch|edit|set|scale|rollout\s+restart)\b"
     r"|\bdocker\s+push\b|\bhelm\s+(install|upgrade|uninstall|delete|rollback)\b",
     "Deploys need the project owner's approval."),
    # .env and .env.<anything> except .env.example, however it is quoted or redirected.
    (r"(?<![\w.-])\.env(\.(?!example\b)[\w-]+)?(?![\w.-])", "Agents don't touch .env files."),
]
for pattern, reason in rules:
    if re.search(pattern, cmd):
        print("Blocked: " + reason, file=sys.stderr)
        sys.exit(2)
sys.exit(0)
