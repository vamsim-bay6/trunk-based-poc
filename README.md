# Trunk-based CI/CD PoC

A tiny Python service that demonstrates one PR, one build, and the same
image promoted through environments with the right approvals. Deploy steps
are simulated (they print and write a job summary); the build and image push
to GHCR are real.

## The model

- **One long-lived branch: `main`.** One PR per change, reviewed once.
- **Build once** per merge. The image is tagged with the commit SHA, never `latest`.
- **Promote the same image** dev -> qa -> prod. Environments differ only in config and approvals.
- **No `dev`/`qa`/`prod` branches.**

```
Lane 1 (engineers, no approvals)
  push  feature_x_test  ─────────────►  sandbox (auto)       never promoted

Lane 2 (release path)
  PR to main ─► pr-checks (lint+tests) + 1 review
        merge ─► build image :<sha>
              ─► dev   (auto)
              ─► qa    (⏸ approval)
              ─► prod  (⏸ approval)
```

| Workflow | Trigger | Gate |
|---|---|---|
| `pr-checks.yml` | PR to `main` | required check + review |
| `sandbox.yml` | push to `*_test` branch | none |
| `release.yml` | merge to `main` | `qa` and `prod` environment reviewers |
| `promote.yml` | manual (`sha` + target) | target environment reviewers |

## One-time GitHub setup (repo admin)

1. **Settings -> Environments**, create: `sandbox`, `dev`, `qa`, `prod`.
   - `sandbox`, `dev`: no protection.
   - `qa`: **Required reviewers** (QA lead). 
   - `prod`: **Required reviewers** (tech lead) and **Prevent self-review**.
   - Optional: limit `dev`/`qa`/`prod` to branch `main`, and `sandbox` to `*_test`.
2. **Settings -> Branches -> rule for `main`**: require a PR, 1 approval,
   require status check `checks`, block direct pushes.
3. Environment reviewers on private repos need GitHub Team or Enterprise.

## Demo script for the team

1. **Sandbox (no approval):** `git switch -c alice_test`, change something, `git push -u origin alice_test`.
   Open Actions: `sandbox` runs and deploys with no approval.
2. **PR checks:** open a PR from a normal feature branch to `main`. `pr-checks` runs. Break a test to show it blocking the merge.
3. **Release:** merge the PR. `release` builds the image, deploys dev automatically, then pauses at `qa`.
4. **Approve:** Actions -> the run -> **Review deployments** -> tick `qa` -> **Approve and deploy**. Then repeat for `prod`.
5. **Pick a specific commit:** merge two PRs quickly. Two runs wait at `qa`. Approve the one you want; reject the other.
6. **Promote / rollback:** Actions -> `promote` -> Run workflow, enter an older short SHA and `prod`.

## Run locally

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
ruff check . && pytest -q
APP_ENV=local python -m app.main   # http://localhost:8000/version
```

## Notes

- To make it real, replace the `echo` steps with your ECS deploy (OIDC role per environment, SHA-tagged image).
- Add feature flags so unfinished work can merge to `main` safely.
- Keep branches short-lived: merge at least daily.
