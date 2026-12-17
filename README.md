# agentic-python-template

A starting point for a small Python web app built by AI coding agents (Claude Code) with a human
approving every merge and deploy. It gives you the guardrails up front: agent rules, review
agents, hooks that block risky commands, a secret scan, a dependency scan, CI with real-browser
tests, a non-root Docker image and a Helm chart. The app itself is a placeholder: one page and a
`/health` address.

## Status

Kept up to date by the `doc-keeper` agent from build reports and `/docs-update` results.
Labels: `built YYYY-MM-DD` (code exists, tests passed), `deployed YYYY-MM-DD` (running
somewhere, shown answering), `verified YYYY-MM-DD` (checked working live). `UNVERIFIED` means
it was claimed but no report or test output showed it.

| Feature | Built | Deployed | Verified | Evidence |
|---|---|---|---|---|
| `/health` and the placeholder page | built 2026-12-16 | not deployed | not verified | `pytest` 69 passed, 2 skipped, 2026-12-16: [report](docs/reports/2026-12-16-doc-keeper.md); CI tests passed on PR #3 |
| `doc-keeper` agent, file guard hook, `/docs-update` | built 2026-12-16 (merged in [PR #3](https://github.com/ezekiel06/agentic-python-template/pull/3) on 2026-12-17 UTC) | not deployed | hook blocked doc-keeper from `app/` and `docs/CLAUDE.md` in a live run 2026-12-16; `/docs-update` UNVERIFIED (not run live) | [report](docs/reports/2026-12-16-doc-keeper.md); CI passed on PR #3 (all 8 checks) |
| `.env` read-deny rules | built 2026-12-16 (merged in [PR #3](https://github.com/ezekiel06/agentic-python-template/pull/3) on 2026-12-17 UTC) | not deployed | verified 2026-12-16: main session and a subagent were denied reading `.env`, `app/.env.local`, `docs/.env.production`; `.env.example` not denied. Checked only with files that don't exist. | `pytest` 81 passed, 2 skipped, 2026-12-16: [report](docs/reports/2026-12-16-env-read-deny.md); CI passed on PR #3 (all 8 checks) |
| Shell guard for PowerShell, `*.pem`/`*.key` read-deny | built 2026-12-16 (merged in [PR #3](https://github.com/ezekiel06/agentic-python-template/pull/3) on 2026-12-17 UTC) | not deployed | verified 2026-12-16: PowerShell tool blocked `Test-Path .env` and `Test-Path .ENV`, ran `Test-Path .env.example; git status --short`; Read tool denied `certs/server.pem` and `id.key` (files don't exist). Read opened a dummy `.env.example`. Open (narrowed 2026-12-16): direct reads of `*.pem`/`*.key` with `Get-Content` and `cat` are refused (tested on non-existent files); scripts that open the file themselves are not covered, and other shell read commands are untested. | `pytest` 244 passed, 2 skipped, 2026-12-16: [report](docs/reports/2026-12-16-powershell-guard-key-deny.md); retest: [report](docs/reports/2026-12-16-key-and-env-example-retest.md); CI passed on PR #3 (all 8 checks) |

History: [CHANGELOG.md](CHANGELOG.md) (merged pull requests),
[docs/reports/](docs/reports/) (saved build and test reports),
[docs/PIPELINE-EVIDENCE.md](docs/PIPELINE-EVIDENCE.md) (mistakes the pipeline caught).

## Start a project from this template

1. On GitHub, open this repo (its **Settings → General → Template repository** box must be
   ticked for the button to show) and click **Use this template → Create a new repository**.
   (Command line alternative: `gh repo create <name> --template ezekiel06/agentic-python-template --private --clone`.)
2. Clone the new repo and work through **[SETUP.md](SETUP.md)**: rename the `myapp` placeholder,
   turn on the ruleset and CodeQL, install the pre-commit hook.
3. Fill in **[SPEC.md](SPEC.md)**. It is the source of truth: agents build what it says and ask
   when something is missing.
4. Start Claude Code in the repo folder and ask it to build the first feature from SPEC.md.
   [CLAUDE.md](CLAUDE.md) tells it how to work: branch, test, review, update the docs, then wait
   for your approval.
5. After you deploy or test the app live, type `/docs-update` in Claude Code and paste the
   results after it (below).

## Keeping the docs true: doc-keeper and /docs-update

The `doc-keeper` agent keeps the docs matching what actually happened. It runs:

- **At the end of every build**, after the reviewers. Claude hands it the final build report.
- **When you type `/docs-update`** after a deploy or live test, followed by the pasted results
  (command output, what you saw in the browser, "PR #3 merged"). Example:

      /docs-update Deployed to k3s. kubectl port-forward worked, /health returned {"status":"ok"}. PR #3 merged.

What it does with that evidence:

| Where | What it writes |
|---|---|
| `README.md` → Status | Dated `built` / `deployed` / `verified` labels per feature; `UNVERIFIED` for anything claimed but not shown |
| `docs/reports/YYYY-MM-DD-<topic>.md` | The report or pasted results, saved as given |
| `CHANGELOG.md` | One line per merged pull request |
| `docs/PIPELINE-EVIDENCE.md` | Each case where a reviewer, test, hook or CI check caught a mistake |

It can only edit `README.md`, `CHANGELOG.md` and `.md` files under `docs/`. Its tool list has
no shell, and `guard_files.py` blocks it from writing any other file (Claude Code tells the hook
which agent is calling). `/docs-update` is a project skill in `.claude/skills/docs-update/`.

## What's in it

| Path | What it does |
|---|---|
| `SPEC.md` | Fill-in spec: features, out of scope, stack, security rules, definition of done, decisions |
| `CLAUDE.md` | Rules every agent follows (workflow, security, working style) |
| `.claude/agents/` | `test-writer` (writes and runs tests), `code-reviewer` and `security-reviewer` (read-only reviewers), `doc-keeper` (Markdown docs only) |
| `.claude/skills/docs-update/` | The `/docs-update` command: hands pasted deploy or test results to `doc-keeper` |
| `.claude/hooks/` | `guard_bash.py` (run for both the Bash and PowerShell tools) blocks push, merge, GitHub-settings changes, recursive force delete (`rm -rf`, PowerShell `Remove-Item -Recurse -Force`), deploys (`kubectl`, `helm`, `docker push`) and `.env`; `guard_files.py` blocks writing `.env`, `.env.*` (except `.env.example`), `*.pem`, `*.key`, and limits `doc-keeper` to `README.md`, `CHANGELOG.md` and `docs/**/*.md` |
| `CHANGELOG.md`, `docs/` | Merged pull requests, saved reports, and mistakes the pipeline caught (kept by `doc-keeper`) |
| `.pre-commit-config.yaml` | gitleaks secret scan before every commit |
| `app/` | Minimal FastAPI app: `/health` and one Jinja2 page |
| `.claude/settings.json` | Wires the hooks, and denies agents reading `.env` / `.env.*`, `*.pem` and `*.key` anywhere in the project (`.env.example` stays readable) |
| `tests/` | pytest tests for `/health`, both guard hooks and the read-deny rules, and one Playwright browser test (the page loads) |
| `Dockerfile` | Pinned base image, runs as a non-root user, `/data` for files that must persist |
| `chart/` | Helm chart: non-root, local image only, a PVC for `/data`, internal-only (ClusterIP) service |
| `.github/workflows/ci.yml` | CI on every pull request and push to `main` (below) |
| `.github/workflows/weekly-audit.yml` | Re-runs the dependency scan every Monday |

The hooks are a guardrail against mistakes, not a security boundary: they match the usual
way of writing each command.

### CI checks

| Job | What it proves |
|---|---|
| `tests` | `pytest` passes, including the browser test in headless Chromium |
| `pip-audit` | No dependency has a known vulnerability |
| `gitleaks` | No known kind of secret in the commits |
| `docker-build` | The image builds, starts, and answers `/health` with `{"status":"ok"}` |
| `helm-lint` | The chart passes `helm lint --strict` and renders with `helm template` |

Actions are pinned to full commits (a tag can be moved, a commit can't). On the push that
creates main (normally a new repo's first push), the `gitleaks` job
downloads the gitleaks program directly (checked against a fixed SHA-256 hash) and scans the
whole history, because the action can't scan a range that starts at the very first commit.
Workflows get read-only access by default.

## Run it locally (Windows Command Prompt)

    py -3.14 -m venv .venv
    .venv\Scripts\activate.bat
    pip install -r requirements-dev.txt
    python -m playwright install chromium
    uvicorn app.main:app --reload

Then open http://127.0.0.1:8000.

## Test

    pytest

## Run in Docker

    docker build -t myapp .
    docker run -d --name myapp -p 127.0.0.1:8000:8000 -v myapp-data:/data myapp

## Deploy with Helm (k3s)

The chart never downloads the image, so build it and import it into the cluster first:

    docker build -t myapp:local .
    docker save myapp:local -o myapp-image.tar
    sudo k3s ctr images import myapp-image.tar
    helm install myapp ./chart
    kubectl port-forward svc/myapp 8080:8000

Then open http://localhost:8080. After a code change, rebuild and re-import the image, then
`kubectl rollout restart deployment/myapp`. Name, image, port and disk size are in
[`chart/values.yaml`](chart/values.yaml).

**Warning:** removing the chart (`helm uninstall`) also deletes the `/data` disk (PVC) and
everything on it.
