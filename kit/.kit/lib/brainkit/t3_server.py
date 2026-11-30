"""T3 Code on a Linux server: the `t3` command and T3's own background service.

T3's official installer script puts the `t3` command in ~/.local/bin (it needs only sh, tar,
sha256sum and curl; no Node). `t3 service install` then runs T3 as a systemd user service, which
starts at boot and survives logout only when the user has lingering on. Turning lingering on
needs an admin (`sudo loginctl enable-linger <user>`); the kit never runs sudo, so it checks and
names the command instead. People reach the service from their browser over Tailscale
(`t3 pair --tailscale`, see docs/runbook.md). T3 is never pinned or patched here: its installer
takes the current stable release, and T3 offers its own updates afterwards.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Callable, Dict, Mapping, Optional, Tuple

from .runner import Result, Runner

CHECK_TIMEOUT = 30
SERVICE_TIMEOUT = 600
LINGER_FIX = "sudo loginctl enable-linger {user}"
PAIR_COMMAND = "t3 pair --tailscale --ttl 1h"


def _first_line(result: Result) -> str:
    for line in (result.stderr or result.stdout or "").splitlines():
        if line.strip():
            return line.strip()[:200]
    return ""


def linger_fix(user: str) -> str:
    return LINGER_FIX.format(user=user or "$(id -un)")


def status(runner: Runner, t3: str, env: Optional[Mapping[str, str]] = None) -> Optional[Dict[str, Any]]:
    """The `service` part of `t3 status --json` ({"supported", "installed", …}); None if unreadable.
    It reads T3's settings only and never contacts the server."""
    result = runner.run([t3, "status", "--json"], env=env, timeout=CHECK_TIMEOUT)
    if not result.ok:
        return None
    try:
        data = json.loads(result.stdout or "")
    except ValueError:
        return None
    service = data.get("service") if isinstance(data, dict) else None
    return service if isinstance(service, dict) else None


def linger(runner: Runner, user: str) -> Optional[bool]:
    """Is lingering on for `user`? None when systemd can't say (no loginctl, unknown user)."""
    if not user:
        return None
    result = runner.run(["loginctl", "show-user", user, "--property=Linger", "--value"],
                        timeout=CHECK_TIMEOUT)
    if not result.ok:
        return None
    value = result.stdout.strip().lower()
    return True if value == "yes" else False if value == "no" else None


def service_env(env: Mapping[str, str], uid: Optional[int] = None,
                is_dir: Callable[[str], bool] = os.path.isdir) -> Dict[str, str]:
    """`systemctl --user` needs XDG_RUNTIME_DIR. A shell reached with `sudo -iu` or `su` lacks it,
    though the user's systemd is running (lingering), so point it at /run/user/<uid>."""
    out = dict(env)
    if not out.get("XDG_RUNTIME_DIR"):
        runtime = f"/run/user/{os.getuid() if uid is None else uid}"
        if is_dir(runtime):
            out["XDG_RUNTIME_DIR"] = runtime
    return out


def ensure_service(runner: Runner, t3: str, user: str, env: Mapping[str, str],
                   uid: Optional[int] = None) -> Tuple[str, str]:
    """Make sure T3's background service is installed. Returns (status, message), status one of
    present | installed | needs-admin | failed. Never runs sudo; an installed service is left
    alone (T3 updates and restarts it itself)."""
    env = service_env(env, uid)
    current = status(runner, t3, env)
    if current and current.get("installed") is True:
        return "present", "T3 Code's background service is already set up"
    if current and current.get("supported") is False:
        return "failed", "T3 Code can't run as a background service on this server"
    if linger(runner, user) is False:
        return "needs-admin", (f"T3 Code is installed, but its background service needs an admin "
                               f"first: `{linger_fix(user)}`, then run `brain tools install t3` again")
    result = runner.run([t3, "service", "install"], env=env, timeout=SERVICE_TIMEOUT)
    if not result.ok:
        return "failed", f"`t3 service install` stopped with code {result.returncode}: {_first_line(result)}"
    after = status(runner, t3, env)
    if after is not None and after.get("installed") is not True:
        return "failed", "`t3 service install` finished, but T3 says the service isn't installed"
    return "installed", "T3 Code's background service is set up"


def add_project(runner: Runner, t3: str, folder: Path, env: Mapping[str, str]) -> bool:
    """Add the brain folder as a T3 project on the running service, so it is there when the user
    first opens T3. Best effort: False if the server isn't up yet."""
    result = runner.run([t3, "project", "add", str(folder), "--title", "brain"],
                        env=service_env(env), timeout=CHECK_TIMEOUT)
    return result.ok
