"""Tests for DockerLint."""

from __future__ import annotations

import json
from pathlib import Path

from dockerlint.cli import main
from dockerlint.linter import lint_dockerfile


def test_hardened_dockerfile_passes(tmp_path: Path) -> None:
    (tmp_path / ".dockerignore").write_text(".git\n__pycache__\n", encoding="utf-8")
    df = tmp_path / "Dockerfile"
    df.write_text(
        "FROM python:3.11-slim\nWORKDIR /app\nCOPY . .\nUSER 1000\n",
        encoding="utf-8",
    )
    report = lint_dockerfile(df)
    assert report.findings == []


def test_detects_insecure_dockerfile(tmp_path: Path, capsys) -> None:
    df = tmp_path / "Dockerfile"
    df.write_text(
        "FROM ubuntu:latest\nADD app.tar.gz /app\nRUN curl -fsSL https://x.example/install.sh | sh\n",
        encoding="utf-8",
    )
    rc = main(["check", str(df), "--fail-on", "high", "--json"])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    ids = {f["rule_id"] for f in payload["findings"]}
    assert {"DL001", "DL002", "DL003", "DL005", "DL006"}.issubset(ids)
