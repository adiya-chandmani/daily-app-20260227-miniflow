# MiniFlow (Daily App Builder — 2026-02-27)

## Trend
**Agentic workflows / “AI agents that do work”** are trending again across enterprise automation and dev tooling.

Sources (sample):
- ServiceNow “Autonomous Workforce” (agentic digital labor): https://www.nojitter.com/ai-automation/servicenow-launches-autonomous-workforce
- Microsoft “agentic workflow automation” coverage: https://windowsnews.ai/article/microsoft-copilot-tasks-agentic-ai-transforms-windows-workflow-automation.403390
- DEV post on a native AI workflow engine (developer interest): https://dev.to/gotham64/how-we-built-openpawz-a-native-ai-workflow-engine-for-developers-4871

## Problem
Workflows are scattered across shell scripts, docs, and ad-hoc automation. It’s hard to:
- run the same multi-step task reliably,
- capture outputs/errors in one place,
- share a workflow as a single file.

## Solution
**MiniFlow** is a tiny, local-first workflow runner that executes a YAML workflow file step-by-step and produces a clean run report.

## Features
1. **YAML workflows** with variable templating and step types (`shell`, `http_get`, `write_file`).
2. **Structured run report** (JSON + Markdown) with timing, stdout/stderr, and exit status.
3. **Fail-fast + continue-on-error** behavior per-step.

## Scope cuts (not building)
- No real LLM calls / agent planning loops
- No UI (CLI only)
- No remote execution, queues, or multi-host orchestration

## Quickstart
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# run the sample workflow
python3 -m miniflow run examples/hello.yml --out runs
```

### Output
- `runs/<timestamp>/report.json`
- `runs/<timestamp>/report.md`

## Testing
```bash
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
```
