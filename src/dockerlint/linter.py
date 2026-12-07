"""Dockerfile security and best-practice linter."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

_SEVERITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}


@dataclass
class DockerFinding:
    rule_id: str
    severity: str
    line: int
    message: str


@dataclass
class LintReport:
    file: str
    findings: List[DockerFinding] = field(default_factory=list)

    def count_by_severity(self) -> Dict[str, int]:
        counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for f in self.findings:
            counts[f.severity] = counts.get(f.severity, 0) + 1
        return counts

    def should_fail(self, fail_on: str) -> bool:
        threshold = _SEVERITY_RANK[fail_on.upper()]
        return any(_SEVERITY_RANK.get(f.severity, 0) >= threshold for f in self.findings)


def lint_dockerfile(path: str | Path) -> LintReport:
    df = Path(path)
    if not df.exists():
        raise FileNotFoundError(f"Dockerfile not found: {df}")

    lines = df.read_text(encoding="utf-8", errors="replace").splitlines()
    findings: List[DockerFinding] = []
    has_non_root_user = False

    for idx, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        upper = line.upper()

        if upper.startswith("FROM "):
            image = line.split()[1]
            if image.lower() != "scratch":
                if ":latest" in image.lower() or (":" not in image and "@" not in image):
                    findings.append(
                        DockerFinding("DL001", "HIGH", idx, f"Base image '{image}' uses :latest or unpinned tag.")
                    )

        if upper.startswith("USER "):
            user_val = line.split()[1].strip().lower()
            if user_val not in ("root", "0", "0:0"):
                has_non_root_user = True

        if upper.startswith("ADD ") and not re.search(r"https?://", line, re.IGNORECASE):
            findings.append(
                DockerFinding("DL003", "MEDIUM", idx, "Prefer COPY over ADD for local files.")
            )

        if "apt-get install" in line.lower():
            if "--no-install-recommends" not in line.lower() or "/var/lib/apt/lists" not in line:
                findings.append(
                    DockerFinding(
                        "DL004",
                        "MEDIUM",
                        idx,
                        "apt-get install should use --no-install-recommends and clean /var/lib/apt/lists/*.",
                    )
                )

        if re.search(r"(curl|wget)[^|]*\|\s*(sh|bash)\b", line, re.IGNORECASE):
            findings.append(
                DockerFinding("DL005", "HIGH", idx, "Avoid piping remote scripts directly to sh/bash.")
            )

    if not has_non_root_user:
        findings.append(
            DockerFinding("DL002", "HIGH", 1, "No non-root USER instruction found; container runs as root.")
        )

    if not (df.parent / ".dockerignore").exists():
        findings.append(
            DockerFinding("DL006", "LOW", 1, "Missing .dockerignore in Dockerfile directory.")
        )

    return LintReport(file=str(df), findings=findings)
