# Runbook: Incident response (AI platform)

## Goal

Shorten MTTR with consistent triage, communication, and mitigation steps.

## Triggers

- SLO breach (latency, error rate, or availability).
- AI gateway or orchestration failures impacting downstream applications.

## Triage (first 15 minutes)

1. Confirm impact: user-facing symptoms, affected services, and error budget burn.
2. Establish incident lead and a comms channel; start a running timeline.
3. Check recent changes: last deploy, config changes, and feature flags.

## Stabilization

1. Mitigate fast: rollback, disable risky route, or reduce load.
2. Verify recovery: confirm alert clears and user experience improves.
3. Preserve evidence: logs, relevant configs, and report outputs (as CI artifacts).

## Follow-up

1. Root cause analysis: contributing factors (drift, delivery gaps, missing runbook/alerts).
2. Prevent recurrence: strengthen the contract checks and update runbooks.
3. Postmortem hygiene: assign owners and deadlines for action items.

