# 58-iac-delivery-incident-goldenpath

A portfolio-grade “golden path” that makes infrastructure changes **reviewable**, releases **safer**, and incidents **boring**.

This repo is intentionally **Python standard library only** and **deterministic**: `make setup`, `make demo`, and `make test` run on a clean machine with Python 3.11+.

## The problem (what breaks in real orgs)

Teams ship fast until:

- **IaC drift** accumulates: environments diverge, reviews become guesswork, and changes break in production.
- **Delivery friction** grows: pipelines are slow/flaky, releases are risky, and rollbacks happen too often.
- **Enterprise integrations** become a bottleneck: gateways/orchestration are inconsistent and hard to validate across teams.
- **On-call pain** becomes the default: unclear ownership/runbooks and weak guardrails increase incident frequency and MTTR.

## What this repo does (architecture overview)

Inputs → Checks → Outputs → Runbooks

- **Inputs**: sanitized, realistic config under `examples/` (IaC environment snapshots, delivery pipeline contract, reliability metadata).
- **Checks**: `portfolio_proof` runs guardrail validations for drift prevention, release safety, and incident readiness.
- **Outputs**: a human-readable report at `artifacts/report.md` plus a non-zero exit code when controls fail.
- **Runbooks**: concrete operational steps under `docs/runbooks/` mapped from findings.

## Quick start

```bash
make setup
make demo
```

The demo generates `artifacts/report.md`.

## Demo: how it maps to the 3 pain points

Run:

```bash
make demo
```

Then open:

- `artifacts/report.md`

The report is structured into:

1) **Infrastructure drift & fragile automation**: baseline vs environment snapshots, version pinning, required tags, and security defaults.

2) **Delivery friction & risky releases**: pipeline + AI testing + enterprise integration contract checks (MuleSoft, policy gates, approvals, canary + rollback).

3) **Reliability under real on-call pressure**: SLO + alerts + runbook coverage checks, plus incident readiness guardrails.

## CLI

```bash
python3 -m portfolio_proof report --examples examples --out artifacts/report.md
python3 -m portfolio_proof validate --examples examples
```

## Security (what’s in / out)

In-scope:

- Secret guardrails (repo-level rules; never print tokens; safe patterns).
- Validation of least-privilege intent via config contracts (e.g., required tags, encryption flags, approvals).
- Threat-model notes in `docs/architecture.md` and controls in `docs/security.md`.

Out-of-scope (by design):

- Managing real cloud accounts (this is a portable portfolio repo). The guardrails are written so the same checks can be applied to real exports without code changes.

## Repository map

- `src/portfolio_proof/`: CLI + validations + report generator
- `examples/`: sample inputs used by `make demo`
- `docs/runbooks/`: operational runbooks tied to findings
- `artifacts/`: generated outputs (gitignored)
