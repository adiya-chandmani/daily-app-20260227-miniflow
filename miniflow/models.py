from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


StepType = Literal["shell", "http_get", "write_file"]


@dataclass
class Step:
    id: str
    type: StepType
    name: str | None = None
    # Common
    continue_on_error: bool = False
    env: dict[str, str] = field(default_factory=dict)

    # shell
    cmd: str | None = None

    # http_get
    url: str | None = None
    timeout_s: float = 20.0

    # write_file
    path: str | None = None
    content: str | None = None

    @staticmethod
    def from_dict(d: dict[str, Any]) -> "Step":
        step_type = d.get("type")
        if step_type not in {"shell", "http_get", "write_file"}:
            raise ValueError(f"Unknown step type: {step_type!r}")
        if not d.get("id"):
            raise ValueError("Step missing required field: id")
        return Step(
            id=str(d["id"]),
            type=step_type,  # type: ignore[arg-type]
            name=d.get("name"),
            continue_on_error=bool(d.get("continue_on_error", False)),
            env=dict(d.get("env", {}) or {}),
            cmd=d.get("cmd"),
            url=d.get("url"),
            timeout_s=float(d.get("timeout_s", 20.0)),
            path=d.get("path"),
            content=d.get("content"),
        )


@dataclass
class Workflow:
    name: str
    vars: dict[str, Any] = field(default_factory=dict)
    steps: list[Step] = field(default_factory=list)

    @staticmethod
    def from_dict(d: dict[str, Any]) -> "Workflow":
        name = d.get("name") or "workflow"
        vars_ = dict(d.get("vars", {}) or {})
        raw_steps = d.get("steps")
        if not isinstance(raw_steps, list) or not raw_steps:
            raise ValueError("Workflow must have non-empty 'steps' list")
        steps = [Step.from_dict(x) for x in raw_steps]
        return Workflow(name=name, vars=vars_, steps=steps)


@dataclass
class StepResult:
    id: str
    type: str
    name: str | None
    ok: bool
    started_at: float
    ended_at: float
    duration_s: float
    exit_code: int | None = None
    stdout: str | None = None
    stderr: str | None = None
    output_path: str | None = None
    http_status: int | None = None
    error: str | None = None


@dataclass
class RunReport:
    workflow_name: str
    started_at: float
    ended_at: float
    duration_s: float
    ok: bool
    results: list[StepResult]
    vars: dict[str, Any]
