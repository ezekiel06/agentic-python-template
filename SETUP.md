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
- [ ] `README.md`: rewrite it for your project, and rename `myapp` in its commands. Keep the
      `## Status` section (heading and table header); `doc-keeper` updates it.
- [ ] `CHANGELOG.md` and `docs/PIPELINE-EVIDENCE.md`: delete the template's entries, keep
      the headings and the format notes

## 2. Ruleset: protect `main`

Repo **Settings → Rules → Rulesets → New ruleset → New branch ruleset**.

- [ ] Ruleset name: `main`. Enforcement status: **Active**.
- [ ] **Bypass list**: leave it empty, so nobody (including you) can skip these rules.
- [ ] Target branches: **Add target → Include default branch**.
- [ ] **Restrict deletions**: on.
- [ ] **Block force pushes**: on.
- [ ] **Require a pull request before merging**: on. Set required approvals to 0; GitHub
      doesn't let you approve your own pull request, so 1 would lock a solo developer out.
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
- [ ] CodeQL is not added under status checks. It has run once when the repo's **Actions** tab
      shows a finished **CodeQL** run. After that, edit the `main` ruleset
      (**Settings → Rules → Rulesets → main**), tick **Require code scanning results** under
      **Security & Quality**, keep `CodeQL` with **Security alerts: High or higher** and
      **Alerts: Errors**, and click **Save changes**.

## 4. Local secret scan before each commit

Once per clone, with the virtual environment active (see README.md):

- [ ] `pre-commit install`

From then on gitleaks checks every commit on your PC before it is made.

## 5. Claude Code hooks need `py`

- [ ] `.claude/settings.json` runs the hooks with `py` (the Windows Python launcher). The shell
      hook runs for both the Bash and the PowerShell tool, so the same commands are blocked in
      either. On macOS or Linux change both commands to `python3`, otherwise the hooks fail to
      start and don't block anything. (That includes the rule that keeps `doc-keeper` to Markdown docs.)

## 6. Agents can't read secrets files

`.claude/settings.json` has `permissions.deny` rules: `Read(.env)`, `Read(.env.*)`,
`Read(*.pem)`, `Read(*.key)` and, last, `Read(!.env.example)`. Agents can't open `.env`,
`.env.<anything>`, or private key files (`*.pem`, `*.key`) in any folder of the project;
`.env.example` (fake values only) stays readable. Read rules also
block writing those files, and cover searching (Grep, Glob) on a best-effort basis.

This is a strong guardrail, not a wall. The shell hook (`guard_bash.py`, run for both the Bash
and the PowerShell tool) only blocks commands that name `.env` directly; a shell command may
still find a way to read it (for example with a wildcard, `.en?`, which is untested). For `*.pem` and `*.key`
files, direct reads with PowerShell `Get-Content` and Bash `cat` were tested and are refused
by Claude Code (`Get-Content README.md` still works). Scripts or programs that open the file
themselves are not covered by Read deny rules, and other shell read commands are untested.
The delete rule blocks `rm -rf`, `Remove-Item -Recurse -Force` and
`rd /s`; it does not catch every way to delete a folder (for example piping a file list into
`Remove-Item`). The real protection is keeping real secrets out of the repo folder.

- [ ] Nothing to switch on: deny rules work as soon as Claude Code starts in the repo folder.
- [ ] Keep `Read(!.env.example)` **after** the other rules and in the same file. Claude Code
      only carves an exception out of deny rules listed before it. An `allow` rule can't make
      an exception to a deny rule, so don't add one.
- [ ] To check it: ask Claude to read `.env` (or `server.pem`). It should reply that the file
      is denied by your permission settings, even if the file doesn't exist.

## 7. Docs: doc-keeper and `/docs-update`

Nothing to switch on: it works once Claude Code is started in the repo folder and you have
said yes when it asks whether to trust the folder.

- [ ] Check the command is there: in Claude Code, type `/` and look for `docs-update`.
- [ ] After each deploy or live test, type `/docs-update` and paste the results after it
      (command output, what you saw, which PR was merged). `doc-keeper` saves them under
      `docs/reports/` and updates the README status, `CHANGELOG.md` and
      `docs/PIPELINE-EVIDENCE.md`.
- [ ] Rule 5 in `CLAUDE.md` tells Claude to run `doc-keeper` at the end of every build. It is
      a written rule, not a hook: if a build report doesn't list doc-keeper's changes, ask for
      them. Read its list of changed files and anything it marked `UNVERIFIED` before you merge.
