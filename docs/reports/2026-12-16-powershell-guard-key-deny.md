# Build report 2026-12-16: shell guard for PowerShell, `*.pem`/`*.key` read-deny (branch feature/doc-keeper)

Branch: feature/doc-keeper. Not pushed, not merged, not deployed.

What changed:
- .claude/settings.json: shell hook matcher "Bash" -> "Bash|PowerShell". permissions.deny gains Read(*.pem) and Read(*.key); Read(!.env.example) stays last.
- .claude/hooks/guard_bash.py rewritten: all rules ignore case; program names may be written as git.exe or quoted ("git"); PowerShell backticks and backtick line-continuations are removed before checking; git options may have quoted values (git -C "my repo" push); recursive delete now also caught as rm -Rf, rm -r -f, rm --recursive --force, PowerShell Remove-Item (and aliases) with -Recurse and -Force, and cmd rd /s; deploy rules allow options before the subcommand (kubectl -n prod apply) and catch docker image push / --push; GitHub-settings rule adds gh secret, gh variable, gh repo delete; a non-text command blocks.
- tests/test_guard_bash.py: every blocked and allowed case run for both tool names. tests/test_settings.py: key-file rules, PowerShell matcher, carve-out is last.
- SETUP.md sections 5 and 6, README rows.

Tests: pytest 244 passed, 2 skipped, 2 warnings (Windows, 2026-12-16).

Live checks, 2026-12-16:
- PowerShell tool `Test-Path .env`: blocked by the hook ("Agents don't touch .env files"). After the rewrite, `Test-Path .ENV`: blocked. `Test-Path .env.example; git status --short`: ran.
- Read tool on certs/server.pem and id.key (files don't exist): "File is in a directory that is denied by your permission settings."
- Not checked: that the Read tool can open an existing .env.example (none exists in the repo).

Review findings:
security-reviewer (no blockers):
- MEDIUM: rules were case-sensitive, so `Git push` and `Get-Content .ENV` got through in PowerShell. Fixed, tests added.
- MEDIUM: `git.exe push` and `& "git" push` got through. Fixed, tests added.
- MEDIUM: PowerShell backtick escapes (g`it push) and line continuations got through. Fixed, tests added.
- MEDIUM: shell commands can still read *.pem/*.key. Not changed: a rule would also block harmless commands like listing key files; SETUP.md states the limit. Open for the owner.
- LOW: deploy rules missed options before the subcommand, docker image push and --push; gh secret/variable/repo delete not covered; git -C "my repo" push missed; cmd rd /s missed; rm -r -f and rm --recursive --force missed. All fixed, tests added.
- LOW: piping a file list into Remove-Item, [IO.Directory]::Delete and splatting are not caught. Not changed; SETUP.md says the delete rule doesn't catch every way.
code-reviewer (no blockers): rm -Rf / rm -r -f gap (fixed); backtick line break (fixed); cmd rd /s (fixed); stale test docstring, overlapping test, brittle first-match check, SETUP line wrap (all fixed); carve-out-last check added. Both reviewers again questioned "Read rules also block writing" in SETUP.md — not changed: the Claude Code permissions docs say verbatim "A Read deny rule also blocks the Edit and Write tools on the same path".
