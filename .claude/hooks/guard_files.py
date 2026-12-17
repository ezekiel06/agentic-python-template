"""PreToolUse hook for file-writing tools. Exit 2 = block (reason on stderr).

1. Nobody writes secrets files (.env, .env.*, *.pem, *.key; .env.example is allowed).
2. The doc-keeper subagent writes only Markdown docs: README.md, CHANGELOG.md, docs/**/*.md.
   Claude Code puts the subagent's name in the hook input as "agent_type" when a subagent
   makes the call (https://code.claude.com/docs/en/hooks).
"""
import json, os, sys

DOC_KEEPER = "doc-keeper"
DOC_KEEPER_TOOLS = {"Edit", "Write"}
DOC_KEEPER_ROOT_FILES = {"readme.md", "changelog.md"}
# Markdown names Claude Code reads as instructions or skills: doc-keeper must not create them.
INSTRUCTION_FILES = {"claude.md", "claude.local.md", "skill.md", "agents.md"}


def block(reason):
    print("Blocked: " + reason, file=sys.stderr)
    sys.exit(2)


def clean_name(name):
    """The name Windows would really write: cut an ':alternate stream', drop trailing dots/spaces."""
    return name.split(":", 1)[0].rstrip(". ").lower()


def is_secrets_file(path):
    for candidate in (path, os.path.realpath(path)):  # realpath: a link that points at .env
        name = clean_name(os.path.basename(candidate))
        if name == ".env" or (name.startswith(".env.") and name != ".env.example") \
                or name.endswith((".pem", ".key")):
            return True
    return False


def doc_keeper_may_write(path, project_dir):
    """True only for README.md, CHANGELOG.md, or a plain .md file under docs/, inside the project."""
    if not path or not project_dir:
        return False
    if ":" in os.path.splitdrive(path)[1]:  # Windows alternate data stream, e.g. docs/x.py:.md
        return False
    raw_name = os.path.basename(path).lower()
    if raw_name != clean_name(raw_name):  # trailing dot or space: Windows drops it on write
        return False
    root = os.path.normcase(os.path.realpath(project_dir))
    full = os.path.normcase(os.path.realpath(os.path.join(project_dir, path)))
    try:
        rel = os.path.relpath(full, root)
    except ValueError:  # different drive on Windows
        return False
    parts = rel.split(os.sep)  # on Linux a backslash is part of a file name, not a separator
    name = parts[-1].lower()
    if parts[0] == ".." or not name.endswith(".md") or name != clean_name(name):
        return False
    if len(parts) == 1:
        return name in DOC_KEEPER_ROOT_FILES
    if parts[0] != "docs" or name in INSTRUCTION_FILES:
        return False
    return not any(p.startswith(".") for p in parts[1:])  # no docs/.claude/... and the like


def main():
    data = json.load(sys.stdin)
    tool_input = data.get("tool_input") or {}
    path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    agent_type = data.get("agent_type") or ""
    tool_name = data.get("tool_name") or ""
    if not isinstance(path, str):
        block("file path is not text")

    if path and is_secrets_file(path):
        block("agents don't write secrets files (" + os.path.basename(path) + ").")

    if agent_type == DOC_KEEPER:
        project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or ""  # unset: nothing is allowed
        if tool_name not in DOC_KEEPER_TOOLS:
            block("doc-keeper may only use Edit and Write (not " + (tool_name or "unknown tool") + ").")
        if not doc_keeper_may_write(path, project_dir):
            block("doc-keeper edits only README.md, CHANGELOG.md and .md files under docs/ ("
                  + (path or "no path") + ").")
    sys.exit(0)


try:
    main()
except SystemExit:
    raise
except Exception:  # anything unexpected blocks, rather than letting the write through
    block("could not read hook input")
