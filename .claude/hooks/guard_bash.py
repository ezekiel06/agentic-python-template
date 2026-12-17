"""PreToolUse hook for the Bash and PowerShell tools: blocks risky shell commands.
Exit 2 = block (reason on stderr). Both tools put the command in tool_input.command.

All rules ignore case, because PowerShell and Windows do ("Git push", "Get-Content .ENV").
"""
import json, re, sys

try:
    data = json.load(sys.stdin)
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if not isinstance(cmd, str):
        raise ValueError("command is not text")
except Exception:
    print("Blocked: could not read hook input", file=sys.stderr)
    sys.exit(2)

# PowerShell's escape character is the backtick: "g`it push" runs "git push", and a backtick
# at the end of a line joins it to the next one. Undo both before checking.
cmd = re.sub(r"`\r?\n", " ", cmd).replace("`", "")


def tool(name):
    """A program name as it may be typed: git, git.exe, "git", 'git.exe'."""
    return r"\b" + name + r"(?:\.exe)?[\"']?"


STMT = r"[^;|&\n]*"  # the rest of the same statement: stops at ; | & or a new line
VALUE = r"(?:\"[^\"]*\"|'[^']*'|\S+)"  # an option value, quoted values may contain spaces
GIT_OPTS = r"(?:\s+-c\s+" + VALUE + r"|\s+-\S+)*"  # e.g. git -C "my repo" push, git -c k=v merge

rules = [
    # Options before the subcommand are allowed for, so "git -C dir push" and
    # "git -c key=value merge" are caught too (but not the word "push" in a commit message).
    (tool("git") + GIT_OPTS + r"\s+push\b", "Agents don't push. The project owner pushes and approves merges."),
    (tool("git") + GIT_OPTS + r"\s+merge\b", "Agents don't merge. The project owner approves merges."),
    (tool("gh") + r"\s+pr\s+merge\b", "Agents don't merge PRs. The project owner clicks Merge."),
    (tool("gh") + r"\s+(api|ruleset|secret|variable|repo\s+(edit|delete))\b",
     "Agents don't change GitHub settings."),
    # Recursive force delete. Bash: rm with an r flag and an f flag, together (-rf, -Rf) or
    # apart (-r -f, --recursive --force), in either order.
    (r"\brm\b(?=" + STMT + r"\s(?:-[a-z]*r[a-z]*|--recursive)\b)(?=" + STMT + r"\s(?:-[a-z]*f[a-z]*|--force)\b)",
     "Recursive force delete is blocked."),
    # PowerShell: Remove-Item (or an alias) with both -Recurse and -Force, in either order and
    # however short the switches are written (-r, -rec, -fo, -force). -f alone could be -Filter.
    (r"\b(?:Remove-Item|ri|rmdir|del|erase|rd)\b(?=" + STMT + r"\s-r[a-z]*\b)(?=" + STMT + r"\s-fo[a-z]*\b)",
     "Recursive force delete is blocked."),
    # cmd.exe: rd /s or rmdir /s (delete a folder and everything in it).
    (r"\b(?:rd|rmdir)\b" + STMT + r"\s/s\b", "Recursive force delete is blocked."),
    # Deploys. Options may come before the subcommand (kubectl -n prod apply, helm -n x install).
    (tool("kubectl") + STMT + r"\s(?:apply|delete|create|replace|patch|edit|set|scale|rollout\s+restart)(?=\s|$)"
     r"|" + tool("helm") + STMT + r"\s(?:install|upgrade|uninstall|delete|rollback)(?=\s|$)"
     r"|" + tool("docker") + STMT + r"\s(?:push|--push)(?=[\s=]|$)",
     "Deploys need the project owner's approval."),
    # .env and .env.<anything> except .env.example, however it is quoted or redirected.
    (r"(?<![\w.-])\.env(\.(?!example\b)[\w-]+)?(?![\w.-])", "Agents don't touch .env files."),
]
for pattern, reason in rules:
    if re.search(pattern, cmd, re.IGNORECASE):
        print("Blocked: " + reason, file=sys.stderr)
        sys.exit(2)
sys.exit(0)
