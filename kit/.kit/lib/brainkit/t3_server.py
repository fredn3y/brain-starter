"""T3 Code on a Linux server: the `t3` command and T3's own background service.

T3's official installer script puts the `t3` command in ~/.local/bin (it needs only sh, tar,
sha256sum and curl; no Node). `t3 service install` then runs T3 as a systemd user service; it
turns lingering on itself (`loginctl enable-linger`, which systemd allows a user to do for
themselves) and finds the user's systemd without a login session, so the kit never runs sudo or
checks either. If T3 can't, its own message says what an admin should run. People reach the
service through T3 Connect, which an admin turns on once with `t3 connect` (docs/runbook.md).
T3 is never pinned or patched here: its installer takes the current stable release, and T3 offers
its own updates afterwards.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

from .runner import Result, Runner

CHECK_TIMEOUT = 30
SERVICE_TIMEOUT = 600
PROBLEM_TAG = re.compile(r"^\s*\[([a-z-]+)\]", re.M)  # `  [service-stopped] The service is …`
NOT_A_FAULT = "restart-pending"  # a newer T3 waiting for its restart: T3 offers it itself
PROTECTION = re.compile(r"^\s*Memory protection: (on|off)\b", re.M)  # `  Memory protection: off, …`


def _first_line(result: Result) -> str:
    for line in (result.stderr or result.stdout or "").splitlines():
        if line.strip():
            return line.strip()[:200]
    return ""


def read_status(runner: Runner, t3: str, env: Optional[Mapping[str, str]] = None) -> Optional[Dict[str, Any]]:
    """`t3 status --json` ({"service": {"supported", "installed", …}, "connect": {"enabled",
    "revoked"} or null}); None if unreadable. It reads T3's settings only and contacts nothing."""
    result = runner.run([t3, "status", "--json"], env=env, timeout=CHECK_TIMEOUT)
    if not result.ok:
        return None
    try:
        data = json.loads(result.stdout or "")
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def part(data: Optional[Dict[str, Any]], name: str) -> Optional[Dict[str, Any]]:
    value = data.get(name) if data else None  # `service` or `connect`; None if missing
    return value if isinstance(value, dict) else None


def status(runner: Runner, t3: str, env: Optional[Mapping[str, str]] = None) -> Optional[Dict[str, Any]]:
    return part(read_status(runner, t3, env), "service")


def service_status(runner: Runner, t3: str, env: Optional[Mapping[str, str]] = None) -> Optional[str]:
    """The text `t3 service status` prints; None if it failed."""
    result = runner.run([t3, "service", "status"], env=env, timeout=CHECK_TIMEOUT)
    return (result.stdout or "") if result.ok else None


def problems(runner: Runner, t3: str, env: Optional[Mapping[str, str]] = None) -> Optional[List[str]]:
    """What `t3 service status` says is wrong with an installed service (`service-stopped`,
    `service-disabled`, `linger-disabled`, …), leaving out a pending restart; None if unreadable."""
    text = service_status(runner, t3, env)
    return None if text is None else problems_in(text)


def problems_in(text: str) -> List[str]:
    return [p for p in PROBLEM_TAG.findall(text) if p != NOT_A_FAULT]


def protection_in(text: str) -> Optional[bool]:
    """Whether T3's memory protection reaches the running server (`t3 service protect`, which an
    admin runs once), from `t3 service status`; None when T3 doesn't say on or off (an older T3,
    a stopped service, or no memory controller in the kernel)."""
    match = PROTECTION.search(text)
    return None if match is None else match.group(1) == "on"


def ensure_service(runner: Runner, t3: str, env: Mapping[str, str], folder: Path) -> Tuple[str, str]:
    """Make sure T3's background service is installed and running. Returns (status, message),
    status one of present | installed | failed. A healthy service is left alone (T3 updates and
    restarts it itself); a stopped or disabled one is repaired with `t3 service install`. When
    the service is set up for the first time, `folder` is added as a T3 project."""
    current = status(runner, t3, env)
    if current and current.get("supported") is False:
        return "failed", "T3 Code can't run as a background service on this server"
    fresh = not (current and current.get("installed") is True)
    if not fresh and not problems(runner, t3, env):  # healthy, or T3 couldn't say: leave it
        return "present", "T3 Code's background service is already set up"
    result = runner.run([t3, "service", "install"], env=env, timeout=SERVICE_TIMEOUT)
    if not result.ok:
        return "failed", f"`t3 service install` stopped: {_first_line(result)}"
    after = status(runner, t3, env)
    if after is not None and after.get("installed") is not True:
        return "failed", "`t3 service install` finished, but T3 says the service isn't installed"
    if fresh:  # once, so the project is never added twice
        add_project(runner, t3, folder, env)
    return "installed", "T3 Code's background service is set up"


def add_project(runner: Runner, t3: str, folder: Path, env: Mapping[str, str],
                tries: int = 6, wait: float = 5.0, sleep=time.sleep) -> bool:
    """Add the brain folder as a T3 project on the running service, so it is there when the user
    first opens T3. The server takes a few seconds to come up after `t3 service install` (seen on
    a real server, 30 Nov 2026), so this retries. Best effort: False if it never answers (they
    can add it in T3)."""
    for attempt in range(tries):
        result = runner.run([t3, "project", "add", str(folder), "--title", "brain"],
                            env=env, timeout=CHECK_TIMEOUT)
        if result.ok:
            return True
        if attempt < tries - 1:
            sleep(wait)
    return False
