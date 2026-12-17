# Build report 2026-12-16: `.env` read-deny rules (branch feature/doc-keeper)

Branch: feature/doc-keeper. Not pushed, not merged, not deployed.

What changed:
- .claude/settings.json: permissions.deny ["Read(.env)", "Read(.env.*)", "Read(!.env.example)"]. Per the Claude Code permissions docs: bare names match at any depth; a `!` deny rule carves an exception out of rules listed before it in the same file; an allow rule can't override a deny rule.
- SETUP.md: new section 6 (agents can't read .env files); doc-keeper section is now 7.
- README.md: rows for .claude/settings.json and tests.
- tests/test_settings.py (rules present, order, no allow rule, hooks wired, not moved to local settings); tests/test_guard_bash.py (Bash hook blocks commands naming .env, allows .env.example).

Live check, 2026-12-16 (none of these files exist):
- Main session Read of .env and app/.env.local: "File is in a directory that is denied by your permission settings." Read of .env.example: "File does not exist."
- Subagent (code-reviewer) Read of .env and docs/.env.production: same denial; .env.example: "File does not exist."
- No other settings file (user settings, settings.local.json) has a .env rule, so the denial comes from this change.

Tests: pytest 81 passed, 2 skipped, 2 warnings (Windows, 2026-12-16).

Review findings:
code-reviewer: no blockers. Said SETUP's "Read rules also block writing" was wrong — not changed: the docs say verbatim "A Read deny rule also blocks the Edit and Write tools on the same path". Said "denied even if the file doesn't exist" was unchecked — not changed: the live check above used files that don't exist. Matcher test was brittle — fixed (checks each tool name). Suggested a check that rules aren't moved to settings.local.json — added.
security-reviewer: no blockers.
- HIGH: SETUP said "the hooks block .env in shell commands", but the Bash hook doesn't watch the separate PowerShell tool. Fixed the wording; extending the hook to PowerShell is left open for the owner to decide.
- MEDIUM: the Bash hook only catches commands that name .env directly (e.g. `cat .en?` gets past). Fixed: SETUP now says it's a guardrail, not a wall.
- MEDIUM: *.pem / *.key can still be read (only writing is blocked). Open for the owner to decide.
- LOW: Grep/Glob coverage is best-effort. Fixed in SETUP wording.
- Added tests for the Bash hook's .env rule, which had none.
