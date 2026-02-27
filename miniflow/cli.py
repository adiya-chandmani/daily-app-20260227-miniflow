from __future__ import annotations

import argparse
from pathlib import Path

from .runner import run_workflow


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="miniflow", description="Tiny YAML workflow runner")
    sub = p.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="Run a workflow YAML")
    run_p.add_argument("workflow", type=Path, help="Path to workflow YAML")
    run_p.add_argument("--out", type=Path, default=Path("runs"), help="Output directory")
    run_p.add_argument(
        "--var",
        action="append",
        default=[],
        help="Extra vars as key=value (repeatable)",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "run":
        workflow: Path = args.workflow
        if not workflow.exists():
            parser.error(f"Workflow not found: {workflow}")

        extra_vars: dict[str, str] = {}
        for item in args.var:
            if "=" not in item:
                parser.error(f"--var must be key=value, got: {item!r}")
            k, v = item.split("=", 1)
            extra_vars[k] = v

        report, run_dir = run_workflow(workflow, args.out, extra_vars=extra_vars)

        print(f"MiniFlow: {report.workflow_name}")
        for r in report.results:
            print(f"- {r.id} ({r.type}): {'OK' if r.ok else 'FAIL'} [{r.duration_s}s]")
        print(f"Run dir: {run_dir}")
        print(f"Report: {run_dir / 'report.json'}")
        print(f"Markdown: {run_dir / 'report.md'}")
        return 0 if report.ok else 1

    parser.error("Unknown command")
    return 2
