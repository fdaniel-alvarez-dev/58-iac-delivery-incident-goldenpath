from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(REPO_ROOT / "src")
    return subprocess.run(
        [sys.executable, "-m", "portfolio_proof", *args],
        cwd=str(REPO_ROOT),
        env=env,
        text=True,
        capture_output=True,
    )


class SmokeTests(unittest.TestCase):
    def test_validate_examples_passes(self) -> None:
        p = _run(["validate", "--examples", "examples"])
        self.assertEqual(p.returncode, 0, msg=p.stderr + p.stdout)

    def test_report_is_generated(self) -> None:
        out = REPO_ROOT / "artifacts" / "report.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        p = _run(["report", "--examples", "examples", "--out", str(out)])
        self.assertEqual(p.returncode, 0, msg=p.stderr + p.stdout)

        text = out.read_text(encoding="utf-8")
        self.assertIn("Golden Path Report", text)
        self.assertIn("Infrastructure drift", text)
        self.assertIn("Safe delivery", text)
        self.assertIn("Incident readiness", text)

