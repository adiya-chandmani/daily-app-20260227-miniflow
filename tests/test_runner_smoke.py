from pathlib import Path

from miniflow.runner import run_workflow


def test_run_workflow_smoke(tmp_path: Path):
    wf = tmp_path / "wf.yml"
    wf.write_text(
        """
name: smoke
vars:
  x: 123
steps:
  - id: a
    type: shell
    cmd: "echo {{x}}"
  - id: b
    type: write_file
    path: "out.txt"
    content: "value={{x}}"
""".lstrip(),
        encoding="utf-8",
    )

    out_dir = tmp_path / "runs"
    report, run_dir = run_workflow(wf, out_dir, extra_vars={"RUN_AT": "now"})
    assert run_dir.exists()
    assert (run_dir / "report.json").exists()
    assert (run_dir / "report.md").exists()
    assert report.workflow_name == "smoke"
    assert report.ok is True
