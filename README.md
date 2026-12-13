# agentic-python-template

A starting point for a small Python web app built by AI coding agents (Claude Code) with a human
approving every merge and deploy. It gives you the guardrails up front: agent rules, review
agents, hooks that block risky commands, a secret scan, a dependency scan, CI with real-browser
tests, a non-root Docker image and a Helm chart. The app itself is a placeholder: one page and a
`/health` address.

## Start a project from this template

1. On GitHub, open this repo (its **Settings → General → Template repository** box must be
   ticked for the button to show) and click **Use this template → Create a new repository**.
   (Command line alternative: `gh repo create <name> --template ezekiel06/agentic-python-template --private --clone`.)
2. Clone the new repo and work through **[SETUP.md](SETUP.md)**: rename the `myapp` placeholder,
   turn on the ruleset and CodeQL, install the pre-commit hook.
3. Fill in **[SPEC.md](SPEC.md)**. It is the source of truth: agents build what it says and ask
   when something is missing.
4. Start Claude Code in the repo folder and ask it to build the first feature from SPEC.md.
   [CLAUDE.md](CLAUDE.md) tells it how to work: branch, test, review, then wait for your approval.

## What's in it

| Path | What it does |
|---|---|
| `SPEC.md` | Fill-in spec: features, out of scope, stack, security rules, definition of done, decisions |
| `CLAUDE.md` | Rules every agent follows (workflow, security, working style) |
| `.claude/agents/` | `test-writer` (writes and runs tests), `code-reviewer` and `security-reviewer` (read-only reviewers) |
| `.claude/hooks/` | `guard_bash.py` blocks push, merge, GitHub-settings changes, `rm -rf`, deploys (`kubectl`, `helm`, `docker push`) and `.env`; `guard_files.py` blocks writing `.env`, `.env.*` (except `.env.example`), `*.pem`, `*.key` |
| `.pre-commit-config.yaml` | gitleaks secret scan before every commit |
| `app/` | Minimal FastAPI app: `/health` and one Jinja2 page |
| `tests/` | One pytest test (`/health`) and one Playwright browser test (the page loads) |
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

Actions are pinned to full commits (a tag can be moved, a commit can't), except in the
`gitleaks` job, which uses version tags. On the push that creates main (normally a new repo's first push), that job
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
