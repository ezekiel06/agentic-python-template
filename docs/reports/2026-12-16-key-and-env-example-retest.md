# Retest report 2026-12-16: `*.pem`/`*.key` shell reads and Read on `.env.example`

Run in the main session, 2026-12-16, branch feature/doc-keeper.

Test files: a dummy `.env.example` with one fake line
(`DUMMY_SETTING=fake-value-for-permission-test`) was created for the test and deleted afterwards.
`test.pem` and `test.key` never existed (creating test.pem was refused; test.key was never created).

| Test | Result | Exact message |
|---|---|---|
| Read tool on the dummy `.env.example` | Opened | `1	DUMMY_SETTING=fake-value-for-permission-test` |
| Write tool creating `test.pem` | Refused | `File is covered by a Read deny rule in your permission settings and cannot be written.` |
| Edit tool on `test.pem` | Refused | `File is covered by a Read deny rule in your permission settings and cannot be edited.` |
| PowerShell `Get-Content test.pem` | Refused | `get-content targeting '[removed]\agentic-python-template\test.pem' was blocked. For security, Claude Code may only access files in the allowed working directories for this session: '[removed]\agentic-python-template'.` |
| Bash `cat test.pem` | Refused | `Permission to use Bash with command cat test.pem has been denied.` |
| PowerShell `Get-Content test.key` | Refused | `get-content targeting '[removed]\agentic-python-template\test.key' was blocked. For security, Claude Code may only access files in the allowed working directories for this session: '[removed]\agentic-python-template'.` |
| Bash `cat test.key` | Refused | `Permission to use Bash with command cat test.key has been denied.` |
| PowerShell `Get-Content README.md` (control) | Worked | Printed the whole README, starting `# agentic-python-template` |

Notes:
- The refusals came from Claude Code's permission system, not the project's hook
  (a hook refusal begins "PreToolUse… hook error").
- The PowerShell message names "allowed working directories" although the files are
  inside the project folder.
- Because test.pem and test.key did not exist, this shows the read commands are refused
  before they run.
- Not covered: scripts or programs that open the file themselves.
- Untested: other shell read commands.
