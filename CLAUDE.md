# Rules for every agent

Read SPEC.md first. It is the source of truth. If a request conflicts with SPEC.md, stop and ask the project owner (named in SPEC.md).

## How work flows
1. Plan: work starts from SPEC.md or a GitHub issue.
2. Build: work on a branch, never on main.
3. Test: every feature gets tests, including bad input. Run `pytest` before saying anything is done.
4. Review: hand the change to the `security-reviewer` and `code-reviewer` agents before asking the owner to merge.
5. Ship: the owner approves every merge and deploy. Agents never push to main, merge, or deploy on their own.

## Security rules (non-negotiable)
- Never put passwords, keys, or tokens in code or commit them. Use environment variables; document them in `.env.example` with fake values only (create that file when the first setting is added).
- Never write to `.env` files.
- Validate all input with FastAPI/Pydantic models before it is stored or used.
- If the project uses a SQL database: parameterized SQL only. Never build SQL by joining strings with user text.
- Let Jinja2 autoescape user text. Never mark user text as `|safe`.
- Add a new dependency only when needed, and say why.

## Working style
- Plain language in summaries. Define jargon on first use.
- Don't guess. If something isn't in SPEC.md, ask.
- Before changing a file the owner wrote, copy it into `backups/` (git-ignored).
- Say what was verified (tests run, scans run) and what was not.

## Stack
Python, FastAPI, Jinja2 templates, pytest + Playwright, Docker, Helm chart for Kubernetes (k3s or similar).

## Where things are
| Path | What it is |
|---|---|
| `app/main.py` | The FastAPI app: `/health` and the home page |
| `app/templates/` | Jinja2 page templates |
| `tests/` | pytest tests; `test_browser.py` drives headless Chromium |
| `chart/` | Helm chart; name, image, port and storage size are in `chart/values.yaml` |
| `.github/workflows/` | CI (`ci.yml`) and the weekly dependency scan |
| `.claude/` | Agents, and hooks that block risky commands |
