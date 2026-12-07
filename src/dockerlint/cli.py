"""Command-line interface for DockerLint."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .linter import lint_dockerfile


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dockerlint",
        description="Lint Dockerfiles for security and image-size anti-patterns.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_chk = sub.add_parser("check", help="Check a Dockerfile")
    p_chk.add_argument("dockerfile", help="Path to Dockerfile")
    p_chk.add_argument("--fail-on", choices=["high", "medium", "low"], default=None, help="Exit 1 on severity")
    p_chk.add_argument("--json", action="store_true", help="Emit JSON output")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "check":
        try:
            report = lint_dockerfile(args.dockerfile)
        except FileNotFoundError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

        if args.json:
            print(
                json.dumps(
                    {
                        "file": report.file,
                        "counts": report.count_by_severity(),
                        "findings": [
                            {
                                "rule_id": f.rule_id,
                                "severity": f.severity,
                                "line": f.line,
                                "message": f.message,
                            }
                            for f in report.findings
                        ],
                    },
                    indent=2,
                )
            )
        else:
            counts = report.count_by_severity()
            print(
                f"Checked {report.file}: "
                f"{counts['HIGH']} HIGH, {counts['MEDIUM']} MEDIUM, {counts['LOW']} LOW"
            )
            for f in report.findings:
                print(f"[{f.severity}] {f.rule_id} line {f.line} - {f.message}")

        if args.fail_on and report.should_fail(args.fail_on):
            return 1
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
