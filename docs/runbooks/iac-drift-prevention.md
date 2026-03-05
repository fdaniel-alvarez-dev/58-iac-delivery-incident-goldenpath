# Runbook: IaC drift prevention and recovery

## Goal

Prevent environments from silently diverging, and recover safely when drift is detected.

## Triggers

- `portfolio_proof validate` fails with drift or baseline violations.
- A manual review finds missing tags, unpinned versions, or disabled encryption flags.

## Steps (prevention)

1. Baseline first: update the baseline contract (`examples/iac/baseline.json`) to reflect approved defaults.
2. Version pinning: ensure providers, modules, and runtime images are pinned (avoid `latest`).
3. Required metadata: enforce mandatory tags (`owner`, `cost_center`, `environment`) across resources.
4. Environment parity: changes must be applied to `dev` and `prod` via the same workflow (no “hotfix-only-in-prod”).

## Steps (recovery)

1. Generate report: `make demo` and review `artifacts/report.md`.
2. Identify scope: list failing resources and which environment diverged.
3. Fix via code: update IaC source-of-truth (not click-ops), then re-run validations.
4. Post-incident: capture drift root cause and add/strengthen guardrails so it can’t recur.

