# Setup checklist for a new repo made from this template

GitHub doesn't copy settings from a template, only files. Do these once per new repo.
Tick each box as you go.

## 1. Rename the placeholder `myapp`

- [ ] `chart/values.yaml`: `name` and `image`
- [ ] `chart/Chart.yaml`: `name`
- [ ] `app/main.py`: `FastAPI(title=...)`
- [ ] `app/templates/index.html`: `<title>` and `<h1>`
- [ ] `Dockerfile`: the build/run example comments at the top
- [ ] `SPEC.md`: fill in every `<...>`

## 2. Ruleset: protect `main`

Repo **Settings → Rules → Rulesets → New ruleset → New branch ruleset**.

- [ ] Ruleset name: `main`. Enforcement status: **Active**.
- [ ] Target branches: **Add target → Include default branch**.
- [ ] **Restrict deletions**: on.
- [ ] **Block force pushes**: on.
- [ ] **Require a pull request before merging**: on.
- [ ] **Require status checks to pass**: on. Click **Add checks** and add these five. If a
      check isn't offered in the search box, it hasn't run yet: open one pull request first so
      CI runs, then come back.
  - [ ] `tests`
  - [ ] `pip-audit`
  - [ ] `gitleaks`
  - [ ] `docker-build`
  - [ ] `helm-lint`
- [ ] Click **Create**.

If a CI job is renamed in `.github/workflows/ci.yml`, update this list in the ruleset too,
or the pull request will wait for a check that never comes.

## 3. CodeQL code scanning (default setup)

CodeQL is GitHub's code analyser: it looks for security bugs in the Python code on every pull
request. Free for public repos; private repos need GitHub Code Security.

- [ ] Repo **Settings → Advanced Security** (older layout: **Code security**).
- [ ] Under **Code scanning → CodeQL analysis**, click **Set up → Default**, then **Enable CodeQL**.
- [ ] Optional: add the `CodeQL` check to the ruleset's required checks (step 2) once it has run.

## 4. Local secret scan before each commit

Once per clone, with the virtual environment active (see README.md):

- [ ] `pre-commit install`

From then on gitleaks checks every commit on your PC before it is made.

## 5. Claude Code hooks need `py`

- [ ] `.claude/settings.json` runs the hooks with `py` (the Windows Python launcher). On
      macOS or Linux change both commands to `python3`, otherwise the hooks fail to start
      and don't block anything.

## 6. Weekly dependency scan

- [ ] Nothing to do: `weekly-audit.yml` starts running every Monday once it is on `main`.
      In a public repo GitHub pauses scheduled workflows after 60 days with no activity;
      re-enable it on the **Actions** tab if that happens.
