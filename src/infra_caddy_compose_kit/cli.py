"""CLI for infra-caddy-compose-kit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import validate_files


def build_parser():
    p = argparse.ArgumentParser(
        prog="infra-caddy-compose-kit",
        description="Validate a production Caddy and app Compose stack.",
    )
    p.add_argument("--compose", type=Path, default=Path("docker-compose.yml"))
    p.add_argument("--caddyfile", type=Path, default=Path("Caddyfile"))
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-findings", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = validate_files(args.compose, args.caddyfile)
        if args.format == "json":
            print(json.dumps(report.to_dict(), indent=2))
        else:
            print(f"services={', '.join(report.services)} ok={report.ok}")
            for finding in report.findings:
                print(f"{finding.rule}: {finding.message}")
        return 1 if args.fail_on_findings and not report.ok else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
