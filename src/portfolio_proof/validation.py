from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    domain: str  # DRIFT|DELIVERY|RELIABILITY
    level: str  # PASS|WARN|FAIL
    code: str
    message: str


def _read_json(path: Path) -> object:
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as e:
        raise ValueError(f"Unable to read {path}: {e}") from e
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in {path}: {e}") from e


def _as_dict(obj: object, *, path: Path) -> dict:
    if not isinstance(obj, dict):
        raise ValueError(f"Expected object in {path}")
    return obj


def _as_list(obj: object, *, path: Path) -> list:
    if not isinstance(obj, list):
        raise ValueError(f"Expected list in {path}")
    return obj


def _check_iac(baseline: dict, envs: list[dict]) -> list[Finding]:
    findings: list[Finding] = []
    required_tags = set(_as_list(baseline.get("required_tags", []), path=Path("baseline.required_tags")))
    required_settings = _as_dict(
        baseline.get("required_settings", {}),
        path=Path("baseline.required_settings"),
    )
    required_components = set(
        _as_list(baseline.get("required_components", []), path=Path("baseline.required_components"))
    )

    # Environment parity
    for env in envs:
        env_name = env.get("environment", "<unknown>")
        components = set(env.get("components", []))
        missing_components = sorted(required_components - components)
        if missing_components:
            findings.append(
                Finding(
                    "DRIFT",
                    "FAIL",
                    "IAC_COMPONENTS_MISSING",
                    f"{env_name}: missing required components: {missing_components}",
                )
            )

        resources = env.get("resources", [])
        if not isinstance(resources, list):
            findings.append(
                Finding("DRIFT", "FAIL", "IAC_RESOURCES_SHAPE", f"{env_name}: resources must be a list")
            )
            continue

        for r in resources:
            if not isinstance(r, dict):
                findings.append(
                    Finding("DRIFT", "FAIL", "IAC_RESOURCE_SHAPE", f"{env_name}: resource must be object")
                )
                continue
            name = r.get("name", "<unnamed>")
            tags = r.get("tags", {})
            settings = r.get("settings", {})
            if not isinstance(tags, dict):
                findings.append(
                    Finding("DRIFT", "FAIL", "IAC_TAGS_SHAPE", f"{env_name}/{name}: tags must be object")
                )
                continue
            if not isinstance(settings, dict):
                findings.append(
                    Finding(
                        "DRIFT", "FAIL", "IAC_SETTINGS_SHAPE", f"{env_name}/{name}: settings must be object"
                    )
                )
                continue

            missing_tags = sorted([t for t in required_tags if not tags.get(t)])
            if missing_tags:
                findings.append(
                    Finding(
                        "DRIFT",
                        "FAIL",
                        "IAC_REQUIRED_TAGS",
                        f"{env_name}/{name}: missing required tags: {missing_tags}",
                    )
                )

            for k, v in required_settings.items():
                if settings.get(k) != v:
                    findings.append(
                        Finding(
                            "DRIFT",
                            "FAIL",
                            "IAC_REQUIRED_SETTING",
                            f"{env_name}/{name}: setting {k!r} must be {v!r}",
                        )
                    )

            img = settings.get("runtime_image", "")
            if isinstance(img, str) and (":latest" in img or img.endswith(":latest")):
                findings.append(
                    Finding(
                        "DRIFT",
                        "WARN",
                        "IAC_UNPINNED_IMAGE",
                        f"{env_name}/{name}: runtime_image uses :latest; pin a version",
                    )
                )

    if not any(f.domain == "DRIFT" and f.level == "FAIL" for f in findings):
        findings.append(Finding("DRIFT", "PASS", "IAC_BASELINE_OK", "Baseline parity checks passed."))

    return findings


def _check_delivery(pipeline: dict) -> list[Finding]:
    findings: list[Finding] = []

    required_checks = pipeline.get("required_checks", [])
    if not isinstance(required_checks, list) or not required_checks:
        findings.append(Finding("DELIVERY", "FAIL", "DELIVERY_REQUIRED_CHECKS", "required_checks missing"))
    else:
        required = {"lint", "test", "contract-validate"}
        missing = sorted(required - set(str(x) for x in required_checks))
        if missing:
            findings.append(
                Finding(
                    "DELIVERY",
                    "FAIL",
                    "DELIVERY_MISSING_CHECKS",
                    f"pipeline contract missing required checks: {missing}",
                )
            )

    for key in ["apply_requires_approval", "canary_required", "rollback_required", "policy_gate_required"]:
        if pipeline.get(key) is not True:
            findings.append(
                Finding(
                    "DELIVERY",
                    "FAIL",
                    "DELIVERY_CONTRACT",
                    f"pipeline contract requires {key}=true",
                )
            )

    if not any(f.domain == "DELIVERY" and f.level == "FAIL" for f in findings):
        findings.append(
            Finding("DELIVERY", "PASS", "DELIVERY_CONTRACT_OK", "Delivery contract checks passed.")
        )

    return findings


def _check_ai_testing(ai_testing: dict) -> list[Finding]:
    findings: list[Finding] = []
    cats = ai_testing.get("required_test_categories", [])
    if not isinstance(cats, list) or not cats:
        return [Finding("DELIVERY", "FAIL", "AI_TESTING_CONTRACT", "required_test_categories missing")]

    required = {
        "unit",
        "integration",
        "performance",
        "data_quality",
        "model_evaluation",
        "bias_checks",
    }
    missing = sorted(required - set(str(x) for x in cats))
    if missing:
        findings.append(
            Finding(
                "DELIVERY",
                "FAIL",
                "AI_TESTING_MISSING",
                f"AI testing contract missing categories: {missing}",
            )
        )

    coverage = ai_testing.get("minimum_coverage", {})
    if not isinstance(coverage, dict):
        findings.append(
            Finding("DELIVERY", "FAIL", "AI_TESTING_COVERAGE", "minimum_coverage must be an object")
        )
    else:
        for k in ["unit", "integration"]:
            v = coverage.get(k)
            if not isinstance(v, (int, float)) or not (0.0 < float(v) <= 1.0):
                findings.append(
                    Finding(
                        "DELIVERY",
                        "FAIL",
                        "AI_TESTING_COVERAGE",
                        f"minimum_coverage.{k} must be between 0 and 1",
                    )
                )

    if not any(f.level == "FAIL" for f in findings):
        findings.append(Finding("DELIVERY", "PASS", "AI_TESTING_OK", "AI testing contract checks passed."))
    return findings


def _check_integrations(integrations: dict) -> list[Finding]:
    findings: list[Finding] = []
    connectors = integrations.get("enterprise_connectors", [])
    if not isinstance(connectors, list):
        findings.append(
            Finding(
                "DELIVERY",
                "FAIL",
                "INTEGRATIONS_SHAPE",
                "enterprise_connectors must be a list",
            )
        )
        connectors = []

    if "mulesoft" not in {str(x).lower() for x in connectors}:
        findings.append(
            Finding(
                "DELIVERY",
                "FAIL",
                "INTEGRATIONS_MULESOFT",
                "integration contract must include MuleSoft as an enterprise connector",
            )
        )

    controls = integrations.get("required_controls", [])
    if not isinstance(controls, list) or not controls:
        findings.append(
            Finding("DELIVERY", "FAIL", "INTEGRATIONS_CONTROLS", "required_controls missing")
        )
    else:
        required = {"authn_authz", "audit_logging", "rate_limiting", "request_validation"}
        missing = sorted(required - {str(x) for x in controls})
        if missing:
            findings.append(
                Finding(
                    "DELIVERY",
                    "FAIL",
                    "INTEGRATIONS_MISSING_CONTROLS",
                    f"integration contract missing controls: {missing}",
                )
            )

    if not any(f.level == "FAIL" for f in findings):
        findings.append(
            Finding(
                "DELIVERY",
                "PASS",
                "INTEGRATIONS_OK",
                "Enterprise integration contract checks passed.",
            )
        )
    return findings


def _check_reliability(slo: dict, alerts: dict, runbooks: dict, repo_root: Path) -> list[Finding]:
    findings: list[Finding] = []

    services = slo.get("services", [])
    if not isinstance(services, list) or not services:
        findings.append(Finding("RELIABILITY", "FAIL", "SLO_MISSING", "No services defined in SLO file."))
        return findings

    alert_list = alerts.get("alerts", [])
    if not isinstance(alert_list, list):
        findings.append(Finding("RELIABILITY", "FAIL", "ALERTS_SHAPE", "alerts must be a list."))
        alert_list = []

    runbook_items = runbooks.get("runbooks", [])
    if not isinstance(runbook_items, list) or len(runbook_items) < 3:
        findings.append(
            Finding(
                "RELIABILITY",
                "FAIL",
                "RUNBOOK_COVERAGE",
                "At least 3 runbooks must be indexed for incident readiness.",
            )
        )
        runbook_items = []

    for rb in runbook_items:
        if not isinstance(rb, dict) or "path" not in rb:
            findings.append(
                Finding("RELIABILITY", "FAIL", "RUNBOOK_INDEX_SHAPE", "runbook index entries must be objects")
            )
            continue
        path = repo_root / str(rb["path"])
        if not path.exists():
            findings.append(
                Finding(
                    "RELIABILITY",
                    "FAIL",
                    "RUNBOOK_MISSING_FILE",
                    f"Indexed runbook missing: {rb['path']}",
                )
            )

    for s in services:
        if not isinstance(s, dict) or "name" not in s:
            findings.append(Finding("RELIABILITY", "FAIL", "SLO_SHAPE", "service entries must be objects"))
            continue
        name = str(s["name"])
        oncall = s.get("oncall")
        if not oncall:
            findings.append(
                Finding("RELIABILITY", "FAIL", "ONCALL_MISSING", f"{name}: oncall rotation missing")
            )

        # Alert coverage for critical signals
        required_types = {"availability", "latency"}
        present = {a.get("type") for a in alert_list if isinstance(a, dict) and a.get("service") == name}
        missing_types = sorted(t for t in required_types if t not in present)
        if missing_types:
            findings.append(
                Finding(
                    "RELIABILITY",
                    "FAIL",
                    "ALERT_COVERAGE",
                    f"{name}: missing alerts for: {missing_types}",
                )
            )

    if not any(f.domain == "RELIABILITY" and f.level == "FAIL" for f in findings):
        findings.append(
            Finding(
                "RELIABILITY",
                "PASS",
                "RELIABILITY_READY",
                "SLO, alert, and runbook readiness checks passed.",
            )
        )

    return findings


def validate_examples(examples_dir: Path, strict: bool) -> list[Finding]:
    examples_dir = examples_dir.resolve()
    repo_root = Path.cwd().resolve()

    baseline_path = examples_dir / "iac" / "baseline.json"
    env_dir = examples_dir / "iac" / "environments"
    pipeline_path = examples_dir / "delivery" / "pipeline.json"
    ai_testing_path = examples_dir / "ai" / "testing_contract.json"
    integrations_path = examples_dir / "integrations" / "integration_contract.json"
    slo_path = examples_dir / "reliability" / "slo.json"
    alerts_path = examples_dir / "reliability" / "alerts.json"
    runbooks_path = examples_dir / "reliability" / "runbook_index.json"

    baseline = _as_dict(_read_json(baseline_path), path=baseline_path)
    envs: list[dict] = []
    for p in sorted(env_dir.glob("*.json")):
        envs.append(_as_dict(_read_json(p), path=p))

    pipeline = _as_dict(_read_json(pipeline_path), path=pipeline_path)
    ai_testing = _as_dict(_read_json(ai_testing_path), path=ai_testing_path)
    integrations = _as_dict(_read_json(integrations_path), path=integrations_path)
    slo = _as_dict(_read_json(slo_path), path=slo_path)
    alerts = _as_dict(_read_json(alerts_path), path=alerts_path)
    runbooks = _as_dict(_read_json(runbooks_path), path=runbooks_path)

    findings = []
    findings.extend(_check_iac(baseline, envs))
    findings.extend(_check_delivery(pipeline))
    findings.extend(_check_ai_testing(ai_testing))
    findings.extend(_check_integrations(integrations))
    findings.extend(_check_reliability(slo, alerts, runbooks, repo_root=repo_root))

    if strict:
        # Make WARN actionable in strict mode by surfacing a summary.
        warns = [f for f in findings if f.level == "WARN"]
        if warns:
            findings.append(
                Finding(
                    "DELIVERY",
                    "WARN",
                    "STRICT_MODE",
                    f"Strict mode: {len(warns)} warning(s) must be addressed.",
                )
            )

    return findings
