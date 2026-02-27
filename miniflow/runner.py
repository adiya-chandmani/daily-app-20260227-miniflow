from __future__ import annotations

import json
import subprocess
from dataclasses import asdict
from pathlib import Path

import requests
import yaml

from .models import RunReport, StepResult, Workflow
from .util import now_ts, render_template, safe_mkdir


def load_workflow(path: Path) -> Workflow:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Workflow YAML must be a mapping")
    return Workflow.from_dict(data)


def _run_shell(cmd: str, env: dict[str, str] | None = None) -> tuple[int, str, str]:
    p = subprocess.run(
        cmd,
        shell=True,
        text=True,
        capture_output=True,
        env=env,
    )
    return p.returncode, p.stdout, p.stderr


def run_workflow(
    workflow_path: Path,
    out_dir: Path,
    extra_vars: dict[str, str] | None = None,
) -> tuple[RunReport, Path]:
    wf = load_workflow(workflow_path)
    vars_ = dict(wf.vars)
    if extra_vars:
        vars_.update(extra_vars)

    started = now_ts()
    results: list[StepResult] = []

    run_stamp = f"{int(started)}"
    run_dir = out_dir / run_stamp
    safe_mkdir(run_dir)

    ok = True

    for step in wf.steps:
        s_started = now_ts()
        step_ok = True
        err: str | None = None
        exit_code: int | None = None
        stdout: str | None = None
        stderr: str | None = None
        output_path: str | None = None
        http_status: int | None = None

        try:
            if step.type == "shell":
                if not step.cmd:
                    raise ValueError("shell step missing cmd")
                cmd = render_template(step.cmd, vars_)
                env = dict(**(step.env or {}))
                exit_code, stdout, stderr = _run_shell(cmd, env=(env or None))
                step_ok = exit_code == 0
            elif step.type == "http_get":
                if not step.url:
                    raise ValueError("http_get step missing url")
                url = render_template(step.url, vars_)
                r = requests.get(url, timeout=step.timeout_s)
                http_status = r.status_code
                output_file = run_dir / f"{step.id}.http.txt"
                output_file.write_text(r.text, encoding="utf-8", errors="replace")
                output_path = str(output_file)
                step_ok = 200 <= r.status_code < 300
            elif step.type == "write_file":
                if not step.path:
                    raise ValueError("write_file step missing path")
                content = render_template(step.content or "", vars_)
                out_path = Path(render_template(step.path, vars_))
                if not out_path.is_absolute():
                    out_path = run_dir / out_path
                safe_mkdir(out_path.parent)
                out_path.write_text(content, encoding="utf-8")
                output_path = str(out_path)
                step_ok = True
            else:
                raise ValueError(f"Unsupported step type: {step.type}")
        except Exception as e:  # noqa: BLE001
            step_ok = False
            err = f"{type(e).__name__}: {e}"

        s_ended = now_ts()
        res = StepResult(
            id=step.id,
            type=step.type,
            name=step.name,
            ok=step_ok,
            started_at=s_started,
            ended_at=s_ended,
            duration_s=round(s_ended - s_started, 6),
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            output_path=output_path,
            http_status=http_status,
            error=err,
        )
        results.append(res)

        if not step_ok:
            if not step.continue_on_error:
                ok = False
                break

    ended = now_ts()
    report = RunReport(
        workflow_name=wf.name,
        started_at=started,
        ended_at=ended,
        duration_s=round(ended - started, 6),
        ok=ok,
        results=results,
        vars=vars_,
    )

    report_path = run_dir / "report.json"
    report_path.write_text(json.dumps(asdict(report), ensure_ascii=False, indent=2), encoding="utf-8")

    md_path = run_dir / "report.md"
    md_path.write_text(_report_to_markdown(report), encoding="utf-8")

    return report, run_dir


def _report_to_markdown(report: RunReport) -> str:
    lines: list[str] = []
    lines.append(f"# MiniFlow Run Report: {report.workflow_name}")
    lines.append("")
    lines.append(f"- OK: **{report.ok}**")
    lines.append(f"- Duration: {report.duration_s}s")
    lines.append("")
    lines.append("## Steps")
    lines.append("")
    for r in report.results:
        lines.append(f"### {r.id} ({r.type}) — {'OK' if r.ok else 'FAIL'}")
        if r.name:
            lines.append(f"- Name: {r.name}")
        lines.append(f"- Duration: {r.duration_s}s")
        if r.exit_code is not None:
            lines.append(f"- Exit code: {r.exit_code}")
        if r.http_status is not None:
            lines.append(f"- HTTP status: {r.http_status}")
        if r.output_path:
            lines.append(f"- Output: `{r.output_path}`")
        if r.error:
            lines.append(f"- Error: `{r.error}`")
        if r.stdout:
            lines.append("- Stdout:")
            lines.append("```")
            lines.append(r.stdout.rstrip()[:4000])
            lines.append("```")
        if r.stderr:
            lines.append("- Stderr:")
            lines.append("```")
            lines.append(r.stderr.rstrip()[:4000])
            lines.append("```")
        lines.append("")
    return "\n".join(lines)
