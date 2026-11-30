"""Which system the brain runs on: "darwin" (a Mac) or "linux" (a server), in one place.

`detect(runner)` asks `uname -s` through the Runner, like `tools.detect_arch` asks `uname -m`, so
the installer and the tests (which fake `uname`) agree; it falls back to Python's own answer.
`current()` is Python's answer alone, for commands that never install anything.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

from .runner import Runner

MAC = "darwin"
LINUX = "linux"
OS_RELEASE = Path("/etc/os-release")
UNAME_NAMES = {"Darwin": MAC, "Linux": LINUX}


def normalise(name: str) -> str:
    """'linux2' or 'Linux' -> 'linux'; 'Darwin' -> 'darwin'; anything else lower-cased."""
    text = (name or "").strip()
    if text in UNAME_NAMES:
        return UNAME_NAMES[text]
    lower = text.lower()
    return LINUX if lower.startswith("linux") else lower or "unknown"


def current() -> str:
    return normalise(sys.platform)


def detect(runner: Runner) -> str:
    result = runner.run(["uname", "-s"], timeout=10)
    name = result.stdout.strip() if result.ok else ""
    return normalise(name) if name else current()


def is_mac(platform: str) -> bool:
    return platform == MAC


def is_linux(platform: str) -> bool:
    return platform == LINUX


def linux_name(path: Optional[Path] = None) -> str:
    """'Ubuntu 24.04.1 LTS' from /etc/os-release, or 'Linux' when it can't be read."""
    try:
        text = Path(path or OS_RELEASE).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "Linux"
    values = {}
    for line in text.splitlines():
        key, sep, value = line.partition("=")
        if sep:
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values.get("PRETTY_NAME") or values.get("NAME") or "Linux"


def describe(platform: str, path: Optional[Path] = None) -> str:
    """A short name for messages: 'macOS' or e.g. 'Ubuntu 24.04.1 LTS'."""
    if is_mac(platform):
        return "macOS"
    if is_linux(platform):
        return linux_name(path)
    return platform
