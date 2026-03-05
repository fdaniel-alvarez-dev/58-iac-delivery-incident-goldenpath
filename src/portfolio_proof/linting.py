from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class LintIssue:
    code: str
    message: str
    path: Path


_FORBIDDEN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("NO_TODO", re.compile(r"\bTODO\b")),
    ("NO_FIXME", re.compile(r"\bFIXME\b")),
    ("NO_GITHUB_TOKEN_ECHO", re.compile(r"(?i)\becho\b[^\n]*\bGITHUB_TOKEN\b")),
    ("NO_GITHUB_TOKEN_PRINT", re.compile(r"(?i)\bprint\s*\([^\n]*\bGITHUB_TOKEN\b")),
]


def _is_probably_binary(path: Path) -> bool:
    try:
        chunk = path.read_bytes()[:1024]
    except OSError:
        return True
    return b"\x00" in chunk


def _iter_text_files(root: Path) -> list[Path]:
    paths: list[Path] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if ".git" in p.parts:
            continue
        if ".venv" in p.parts:
            continue
        if "artifacts" in p.parts:
            continue
        if p.name in {"AGENTS.md", "STORYTELLING.md"}:
            continue
        if p.suffix in {".png", ".jpg", ".jpeg", ".gif", ".zip"}:
            continue
        if _is_probably_binary(p):
            continue
        paths.append(p)
    return paths


def run_repo_lints(root: Path, env: dict[str, str]) -> int:
    issues: list[LintIssue] = []

    # Guardrail: ensure tokens aren't accidentally printed by common shell mistakes.
    # We don't attempt deep secret scanning; this is an interview-grade safety net.
    if env.get("GITHUB_TOKEN"):
        pass

    for path in _iter_text_files(root):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            issues.append(LintIssue("READ_FAIL", str(e), path))
            continue

        for code, pat in _FORBIDDEN_PATTERNS:
            if pat.search(text):
                issues.append(LintIssue(code, f"Pattern {pat.pattern!r} found", path))

    # Special-case: prevent committing secrets-like files by policy.
    for bad in [".env", ".env.local", "id_rsa", "credentials", "secrets.tfvars"]:
        p = root / bad
        if p.exists():
            issues.append(LintIssue("NO_SECRET_FILES", f"Secret-like file exists: {bad}", p))

    if issues:
        for i in issues:
            sys.stderr.write(f"LINT {i.code}: {i.path}: {i.message}\n")
        return 1

    # A minimal "compile check" for determinism without third-party linters.
    import compileall

    ok = compileall.compile_dir(str(root / "src"), quiet=1)
    if not ok:
        sys.stderr.write("LINT COMPILE: python compile failed under src/\n")
        return 1

    return 0
