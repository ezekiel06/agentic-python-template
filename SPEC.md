# Spec: <project name>

Status: v0.1, draft. Owner: <your name>. Changes need a new version, approved by the owner.
Purpose: <one or two sentences: what this app is for and who uses it.>

Fill in every `<...>` before agents start building. Agents treat this file as the source of truth
and stop to ask when something they need isn't here.

## 1. What the app does (v1)
- <feature: one line each, in plain words>
- <feature>
- A `/health` address that answers `{"status":"ok"}` (already built; used by CI and Kubernetes)

Users: <single user / several users / public>. Login: <none in v1 / required>.

## 2. Out of scope for v1
- <thing that will not be built now, and why or when>

## 3. Tech stack (decided)
| Part | Choice | Plain meaning |
|---|---|---|
| Language | Python | The code |
| Framework | FastAPI | Handles web requests and checks incoming data automatically |
| Pages | Jinja2 templates | Server builds each page |
| Storage | <none / SQLite in /data / other> | Where data is kept |
| Packaging | Docker | Bundles the app so it runs the same anywhere |
| Running it | <Docker / k3s via the Helm chart in chart/> | Where it runs |
| Code home | GitHub | Version history, pull requests, automated checks |

## 4. Security rules (every stage)
- No passwords, keys or tokens in the code, ever. Secrets live in environment settings / GitHub Secrets.
- Secret scanning runs before each commit (gitleaks pre-commit hook) and in CI.
- All input is validated before it is stored or used.
- Pages escape user text (prevents cross-site scripting, XSS).
- Agents only get the files and commands they need.
- Dependencies are checked for known vulnerabilities (pip-audit in CI and weekly).
- <project-specific rules, e.g. who may reach the app, data that must never be logged>

## 5. Pipeline rules (how agents work)
- Plan: work starts from this spec or a GitHub issue.
- Build: agents write code on a branch, never directly on main.
- Test: tests + security scans run automatically; failing work can't merge.
- Review: a separate review agent checks the change, with a focus on security.
- Ship: the owner approves every merge and every deploy.

## 6. Definition of done (v1)
- All features in section 1 work in a browser
- Automated tests cover each feature, including bad input
- Secret scan and dependency scan pass
- <App runs in Docker / in Kubernetes>
- The owner has approved the merge

## 7. Decisions log
- <decision> (<who>, <YYYY-MM-DD>)

## 8. Open questions
- <question still to be answered>
