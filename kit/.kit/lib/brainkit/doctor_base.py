"""What every `brain doctor` check builds on: the Check result, the Context it reads, and a few
helpers. Shared by doctor.py (all systems) and doctor_linux.py (server-only checks)."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .config import Config
from .paths import Workspace
from .runner import Result, Runner


@dataclass
class Check:
    name: str
    status: str  # ok | warn | fail | info
    message: str
    fix: str = ""

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass
class Context:
    ws: Workspace
    config: Config
    runner: Runner
    quick: bool
    platform: str
    env: Optional[Dict[str, str]]
    now: datetime
    home: str
    settings_problems: List[str] = field(default_factory=list)
    cache: Dict[str, Any] = field(default_factory=dict)

    @property
    def mac(self) -> bool:
        return self.platform == "darwin"

    @property
    def linux(self) -> bool:
        return self.platform.startswith("linux")

    def run(self, argv: Sequence[str], timeout: float = 30) -> Result:
        return self.runner.run(list(argv), env=self.env, timeout=timeout)

    def expand(self, path: str) -> Path:
        return Path(self.home + path[1:]) if path.startswith("~") else Path(path)

    def show(self, path: Any) -> str:
        """A path for messages: '~/brain' rather than the full home folder."""
        text = str(path)
        if text == self.home or text.startswith(self.home + "/"):
            return "~" + text[len(self.home):]
        return text

    @property
    def folder(self) -> str:
        return self.show(os.path.abspath(str(self.ws.root)))


def _first_line(result: Result) -> str:
    lines = (result.stdout or result.stderr or "").strip().splitlines()
    return lines[0].strip()[:120] if lines else ""


def _json_or_none(text: str) -> Any:
    try:
        return json.loads(text or "")
    except ValueError:
        return None


def run_tool(ctx: Context, name: str, args: Sequence[str], timeout: float = 30) -> Tuple[Result, str]:
    """Run `name args`; when `name` isn't on PATH, try ~/.local/bin/<name> (the native
    installers put claude and codex there without adding it to PATH). Returns (result, exe)."""
    result = ctx.run([name] + list(args), timeout)
    if result.returncode == 127:
        fallback = Path(ctx.home) / ".local" / "bin" / name
        if fallback.exists():
            return ctx.run([str(fallback)] + list(args), timeout), str(fallback)
    return result, name
