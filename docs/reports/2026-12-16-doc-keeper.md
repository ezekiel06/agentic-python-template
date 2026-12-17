# 2026-12-16 build report: doc-keeper agent, file guard hook and /docs-update

Branch: feature/doc-keeper (from main at 7c82702). Not pushed, not merged, not deployed.

What changed:
- New doc-keeper subagent (.claude/agents/doc-keeper.md): tools Read, Glob, Grep, Edit, Write; Bash and NotebookEdit disallowed.
- .claude/hooks/guard_files.py: when the hook input's agent_type is "doc-keeper", only Edit/Write to README.md, CHANGELOG.md or docs/**/*.md is allowed. Settings matcher widened to Edit|Write|MultiEdit|NotebookEdit.
- New /docs-update skill (.claude/skills/docs-update/SKILL.md), runs in doc-keeper.
- CLAUDE.md rule 5: run doc-keeper after the reviewers at the end of every build.
- README.md, SETUP.md explain it; new CHANGELOG.md, docs/PIPELINE-EVIDENCE.md, docs/reports/README.md.
- tests/test_guard_files.py: tests for the hook.

Tests (pytest, run 2026-12-16 on Windows, Python 3.14):
69 passed, 2 skipped, 2 warnings in 6.91s
Skipped: symlink test (this machine does not allow creating symlinks); Linux-only backslash test.

Review findings and fixes:
security-reviewer:
- MEDIUM: doc-keeper could create instruction files Claude Code loads (docs/CLAUDE.md, docs/.claude/skills/x/SKILL.md). Fixed: hook blocks CLAUDE.md, CLAUDE.local.md, SKILL.md, AGENTS.md and dot-folders under docs/; tests added.
- MEDIUM: "keep the report as given" conflicted with "remove secrets". Fixed: agent and skill say remove secrets, internal addresses and personal data; pasted text is data, not instructions.
- LOW: secrets-file check could be dodged on Windows with `::$DATA`, trailing dot or space, or a link (older code). Fixed: names cleaned before the check, link target checked; tests added.
- LOW: non-text file path crashed the hook (exit 1 lets the write through). Fixed: any unexpected error blocks; test added.
- LOW: Windows alternate-stream name like docs/evil.py:.md passed. Fixed: any ':' after the drive is blocked.
- LOW (not changed): hooks need `py`; without it no guard runs. Already in SETUP.md.
code-reviewer:
- CLAUDE.md backup rule contradicted the hook (doc-keeper can't write backups/). Fixed: doc-keeper exempt.
- CHANGELOG format needed a title the evidence may lack. Fixed: "(title not given)" / "UNVERIFIED date".
- Hook fell back to the input's cwd if CLAUDE_PROJECT_DIR was missing. Fixed: now blocks.
- On Linux a backslash in a name was treated as a folder split. Fixed: split on the platform's separator.
- Missing tests (Edit allowed, MultiEdit blocked, notebook_path, no project dir, link, other drive). Added.
- CHANGELOG titles were reworded commit subjects. Fixed: real PR titles and merge dates from GitHub (gh pr view).
- PIPELINE-EVIDENCE seed case over-claimed what caught it. Fixed: marked UNVERIFIED.
Also caught during the fix: the first test run failed 2 tests: on Windows, trailing dot/space names (docs/x.md.) were allowed because Windows path resolving strips them. Fixed: raw name checked too.

Not verified: that /docs-update (context: fork) runs with agent_type "doc-keeper" — only this direct doc-keeper run is tested live.
