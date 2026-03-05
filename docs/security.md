# Security

## Principles

- **No secrets in git**: `.env*`, keys, credentials, tfstate, and generated artifacts are ignored via `.gitignore`.
- **No token logging**: the tool avoids printing sensitive env vars (e.g., `GITHUB_TOKEN`) and detects obvious leak patterns.
- **Least privilege by contract**: sample inputs model intent like encryption defaults, approvals, and environment separation.
- **Auditability**: `artifacts/report.md` is designed for human review and CI artifacts, not for committing to git.

## Recommended controls (real-world mapping)

- Enforce branch protection + required status checks on main.
- Use OIDC to cloud providers instead of long-lived keys.
- Require code review for IaC changes; gate applies behind approvals.
- Run policy checks (OPA/Sentinel) in CI (modeled here as a contract check).
- Keep runbooks in the same repo as the service and verify they exist.

