# Runbook: Safe delivery golden path (CI/CD)

## Goal

Reduce release risk while keeping delivery speed predictable.

## Triggers

- `portfolio_proof validate` fails with delivery contract violations.
- Recent rollbacks or a spike in change failure rate.

## Steps (pipeline requirements)

1. Always run fast checks: lint + unit tests for every PR.
2. Gate merges: require status checks + code review before main.
3. Separate plan from apply: allow “plan” on PR; require approval for “apply”.
4. Canary then rollout: deploy to a small slice first, observe, then expand.
5. Rollback readiness: ensure the pipeline can rollback from the same artifact.

## Operational notes

- Prefer small, frequent changes over large batch releases.
- Treat pipeline contracts as product requirements; violations should block unsafe changes.

