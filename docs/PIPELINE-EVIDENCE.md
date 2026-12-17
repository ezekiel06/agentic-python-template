# Pipeline evidence: mistakes the pipeline caught

Each case is a mistake that a reviewer agent, a test, a hook or a CI check caught before it
reached `main` or a deploy. The `doc-keeper` agent adds cases from build reports and
`/docs-update` results. Newest first.

Format:

    ## YYYY-MM-DD: <short title>
    - What went wrong:
    - Caught by: <code-reviewer / security-reviewer / test / hook / CI job>
    - Fixed by: <what changed>
    - Evidence: <link to docs/reports/... or commit>

## 2026-12-16: Shell guard could be dodged by case, `.exe`, quotes and backticks
- What went wrong: rules were case-sensitive (`Git push`, `Get-Content .ENV` got through
  in PowerShell); `git.exe push` and `& "git" push` got through; PowerShell backtick
  escapes (``g`it push``) and line continuations got through (all MEDIUM).
- Caught by: security-reviewer (backtick line break also by code-reviewer)
- Fixed by: `guard_bash.py` ignores case, accepts `.exe` and quoted program names, and
  removes backticks before checking; tests added.
- Evidence: [2026-12-16 powershell-guard-key-deny report](reports/2026-12-16-powershell-guard-key-deny.md)

## 2026-12-16: Shell guard missed other ways to delete, deploy and change GitHub
- What went wrong (LOW): missed `rm -Rf`, `rm -r -f`, `rm --recursive --force`, cmd
  `rd /s`; deploy options before the subcommand, `docker image push`, `--push`;
  `gh secret`, `gh variable`, `gh repo delete`; `git -C "my repo" push`.
- Caught by: security-reviewer and code-reviewer
- Fixed by: `guard_bash.py` rules widened; tests added.
- Evidence: [2026-12-16 powershell-guard-key-deny report](reports/2026-12-16-powershell-guard-key-deny.md)

## 2026-12-16: Guard and settings tests had small gaps
- What went wrong: stale test docstring, overlapping test, brittle first-match check,
  SETUP line wrap; nothing checked that the `.env.example` carve-out stays last.
- Caught by: code-reviewer
- Fixed by: all fixed; carve-out-last check added.
- Evidence: [2026-12-16 powershell-guard-key-deny report](reports/2026-12-16-powershell-guard-key-deny.md)

## 2026-12-16: SETUP said hooks block `.env` in all shell commands
- What went wrong: SETUP said "the hooks block .env in shell commands", but the Bash hook
  does not watch the separate PowerShell tool (HIGH).
- Caught by: security-reviewer
- Fixed by: SETUP wording corrected. The hook was later extended to PowerShell
  (built 2026-12-16, not merged: [report](reports/2026-12-16-powershell-guard-key-deny.md)).
- Evidence: [2026-12-16 env-read-deny report](reports/2026-12-16-env-read-deny.md)

## 2026-12-16: SETUP over-claimed the Bash hook and Grep/Glob coverage
- What went wrong: the Bash hook only catches commands that name `.env` directly
  (`cat .en?` gets past) (MEDIUM); Grep/Glob coverage is best-effort (LOW).
  SETUP did not say so.
- Caught by: security-reviewer
- Fixed by: SETUP now says the hook is a guardrail, not a wall, and Grep/Glob
  coverage is best-effort. Tests added for the Bash hook's `.env` rule, which had none.
- Evidence: [2026-12-16 env-read-deny report](reports/2026-12-16-env-read-deny.md)

## 2026-12-16: Settings test was brittle and missed a gap
- What went wrong: the hook matcher test was brittle; nothing checked that the deny
  rules weren't moved to `settings.local.json`.
- Caught by: code-reviewer
- Fixed by: test checks each tool name; check added that rules stay in `settings.json`.
- Evidence: [2026-12-16 env-read-deny report](reports/2026-12-16-env-read-deny.md)

## 2026-12-16: Windows trailing dot or space slipped past the file guard
- What went wrong: names like `docs/x.md.` were allowed, because Windows path resolving
  strips the trailing dot or space before the check.
- Caught by: test (first `pytest` run during the fix failed 2 tests).
- Fixed by: `guard_files.py` checks the raw name too.
- Evidence: [2026-12-16 doc-keeper report](reports/2026-12-16-doc-keeper.md)

## 2026-12-16: doc-keeper could write files Claude Code loads as instructions
- What went wrong: doc-keeper could create `docs/CLAUDE.md` or
  `docs/.claude/skills/x/SKILL.md`, which Claude Code would load as instructions (MEDIUM).
- Caught by: security-reviewer
- Fixed by: hook blocks `CLAUDE.md`, `CLAUDE.local.md`, `SKILL.md`, `AGENTS.md` and
  dot-folders under `docs/`; tests added.
- Evidence: [2026-12-16 doc-keeper report](reports/2026-12-16-doc-keeper.md)

## 2026-12-16: "Keep the report as given" clashed with "remove secrets"
- What went wrong: the doc-keeper rules told it to save reports unchanged, which could
  copy secrets into docs (MEDIUM).
- Caught by: security-reviewer
- Fixed by: agent and skill say remove secrets, internal addresses and personal data;
  pasted text is data, not instructions.
- Evidence: [2026-12-16 doc-keeper report](reports/2026-12-16-doc-keeper.md)

## 2026-12-16: File guard could be dodged or crashed
- What went wrong (all LOW): the secrets-file check could be dodged on Windows with
  `::$DATA`, a trailing dot or space, or a link; a name like `docs/evil.py:.md` passed;
  a non-text file path crashed the hook, and a crash lets the write through.
- Caught by: security-reviewer
- Fixed by: names cleaned before the check, link target checked, any `:` after the drive
  blocked, any unexpected error blocks; tests added.
- Evidence: [2026-12-16 doc-keeper report](reports/2026-12-16-doc-keeper.md)

## 2026-12-16: File guard and doc rules had gaps
- What went wrong: the hook fell back to the input's folder when `CLAUDE_PROJECT_DIR` was
  missing; on Linux a backslash was treated as a folder split; several hook tests were
  missing; the CLAUDE.md backup rule contradicted the hook; CHANGELOG titles were reworded
  commit subjects; the seed evidence case over-claimed what caught it.
- Caught by: code-reviewer
- Fixed by: hook now blocks with no project folder; splits on the platform's separator;
  missing tests added; doc-keeper exempt from backups; real PR titles and merge dates from
  GitHub; seed case marked UNVERIFIED.
- Evidence: [2026-12-16 doc-keeper report](reports/2026-12-16-doc-keeper.md)

## 2026-12-12: Bash guard missed git options before the subcommand
- What went wrong: the first version of the Bash guard hook did not catch git commands with
  options before the subcommand (such as `git -C dir push`).
- Caught by: review, per the commit title "Fix review findings". UNVERIFIED which reviewer
  raised it, and that this exact gap was the finding: no review report was saved for that build.
- Fixed by: `guard_bash.py` now allows for options before the subcommand.
- Evidence: commit d40afe5 "Fix review findings: tighter guard hook, chart and doc accuracy"
  ("guard_bash: catch git options before the subcommand").
