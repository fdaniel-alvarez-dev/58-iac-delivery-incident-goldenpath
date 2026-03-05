# Architecture

This repository demonstrates a “golden path” approach: define explicit **contracts** for infrastructure, delivery, and reliability; validate them deterministically; and ship a human-readable report that links to runbooks.

## Components

- **Example inputs (`examples/`)**
  - IaC environment snapshots (`examples/iac/environments/*.json`)
  - IaC baseline contract (`examples/iac/baseline.json`)
  - Delivery pipeline contract (`examples/delivery/pipeline.json`)
  - Reliability metadata (`examples/reliability/*.json`)
- **Validator / reporter (`src/portfolio_proof/`)**
  - Loads inputs
  - Runs checks grouped by pain point
  - Produces `artifacts/report.md`
- **Runbooks (`docs/runbooks/`)**
  - Actionable steps for prevention + response

## Data flow

1. `portfolio_proof` reads `examples/` (or any folder with the same shape).
2. It evaluates guardrails:
   - Drift controls (baseline vs env snapshots)
   - Delivery controls (pipeline contract)
   - Reliability controls (SLO/alerts/runbooks)
3. It writes:
   - `artifacts/report.md` (auditable evidence)
4. `validate` returns non-zero if any `FAIL` finding exists.

## Threat model notes (high-level)

Primary assets:

- Infrastructure integrity (prevent unauthorized or accidental changes)
- Release integrity (prevent unsafe deploy paths)
- Operational readiness (reduce MTTR and repeat incidents)

Selected threats (STRIDE-style):

- **Tampering**: changes bypass review or policy gates → mitigate with pipeline contract + required approvals.
- **Repudiation**: unclear “what changed/why” → mitigate with deterministic report and explicit contracts.
- **Information disclosure**: secrets in repo/logs → mitigate via `.gitignore`, guardrails, and never printing tokens.
- **Denial of service**: fragile automation causes outages → mitigate with baseline parity checks + canary/rollback readiness.

