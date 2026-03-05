from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .linting import run_repo_lints
from .reporting import write_report
from .validation import validate_examples


def _path(p: str) -> Path:
    return Path(p).expanduser()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="portfolio_proof",
        description="Golden-path validator: drift, delivery, and incident readiness.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    report_p = sub.add_parser("report", help="Generate a human-readable report.")
    report_p.add_argument("--examples", type=_path, default=Path("examples"))
    report_p.add_argument("--out", type=_path, default=Path("artifacts/report.md"))

    validate_p = sub.add_parser("validate", help="Validate inputs; exits non-zero on FAIL.")
    validate_p.add_argument("--examples", type=_path, default=Path("examples"))
    validate_p.add_argument(
        "--strict",
        action="store_true",
        help="Treat WARN as failure (CI-hardening mode).",
    )

    lint_p = sub.add_parser("lint", help="Repo hygiene checks (no secrets, no TODOs, etc).")
    lint_p.add_argument("--root", type=_path, default=Path("."))

    args = parser.parse_args(argv)

    if args.cmd == "report":
        findings = validate_examples(args.examples, strict=False)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        write_report(
            out_path=args.out,
            examples_dir=args.examples,
            findings=findings,
        )
        return 0

    if args.cmd == "validate":
        findings = validate_examples(args.examples, strict=args.strict)
        failed = [f for f in findings if f.level in ("FAIL", "WARN") and args.strict] or [
            f for f in findings if f.level == "FAIL"
        ]
        for f in findings:
            stream = sys.stderr if f.level == "FAIL" else sys.stdout
            stream.write(f"{f.level}: {f.code}: {f.message}\n")
        return 1 if failed else 0

    if args.cmd == "lint":
        env = dict(os.environ)
        return run_repo_lints(Path(args.root), env=env)

    parser.error("Unhandled command")
    return 2

