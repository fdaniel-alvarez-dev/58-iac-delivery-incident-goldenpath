from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .validation import Finding


def _group(findings: list[Finding]) -> dict[str, list[Finding]]:
    grouped: dict[str, list[Finding]] = {"DRIFT": [], "DELIVERY": [], "RELIABILITY": []}
    for f in findings:
        grouped.setdefault(f.domain, []).append(f)
    return grouped


def write_report(out_path: Path, examples_dir: Path, findings: list[Finding]) -> None:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    grouped = _group(findings)

    lines: list[str] = []
    lines.append("# Golden Path Report")
    lines.append("")
    lines.append(f"- Generated: `{ts}`")
    lines.append(f"- Inputs: `{examples_dir}`")
    lines.append("")
    lines.append("## Executive summary")
    lines.append("")
    lines.append(
        "This report provides concrete, auditable evidence that the platform follows a golden path for:"
    )
    lines.append("")
    lines.append("1. **Infrastructure drift prevention** (baseline parity, pinned versions, safe defaults).")
    lines.append("2. **Safe delivery** (tests + policy gates + approvals + canary + rollback).")
    lines.append("3. **Incident readiness** (SLOs, alerts, and runbooks present before you need them).")
    lines.append("")

    for domain, title, runbooks in [
        ("DRIFT", "Infrastructure drift & fragile automation", ["docs/runbooks/iac-drift-prevention.md"]),
        (
            "DELIVERY",
            "Delivery friction, integrations & risky releases",
            ["docs/runbooks/safe-delivery-goldenpath.md"],
        ),
        ("RELIABILITY", "Reliability under on-call pressure", ["docs/runbooks/incident-response-ai-platform.md"]),
    ]:
        lines.append(f"## {title}")
        lines.append("")
        items = grouped.get(domain, [])
        if not items:
            lines.append("- ✅ No findings.")
            lines.append("")
        else:
            for f in items:
                lines.append(f"- **{f.level}** `{f.code}`: {f.message}")
            lines.append("")
        lines.append("Runbooks:")
        for rb in runbooks:
            lines.append(f"- `{rb}`")
        lines.append("")

    lines.append("## Validation command")
    lines.append("")
    lines.append("```bash")
    lines.append("python3 -m portfolio_proof validate --examples examples")
    lines.append("```")
    lines.append("")

    out_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
