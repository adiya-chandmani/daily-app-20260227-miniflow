from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any


_TEMPLATE_RE = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")


def now_ts() -> float:
    return time.time()


def safe_mkdir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def render_template(s: str, vars_: dict[str, Any]) -> str:
    def repl(m: re.Match[str]) -> str:
        key = m.group(1)
        if key in vars_:
            return str(vars_[key])
        # allow env fallback
        if key in os.environ:
            return os.environ[key]
        return m.group(0)  # leave as-is

    return _TEMPLATE_RE.sub(repl, s)


def as_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)
