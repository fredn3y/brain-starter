"""`brain doctor` checks that only mean something on a Linux server. Each returns None on a Mac,
so a Mac's doctor output is unchanged.

The person never runs sudo; any fix that needs it says "ask your admin" with the exact command.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from . import osinfo, secret_files, t3_server
from .doctor_base import Check, Context, run_tool

ADMIN = "ask whoever looks after this server to run `{command}`"


def check_system(ctx: Context) -> Optional[Check]:
    if not ctx.linux:
        return None
    return Check("system", "ok", f"{osinfo.linux_name()} (Linux server)")


def check_t3_server(ctx: Context) -> List[Check]:
    """T3 Code as a background service (T3's own `t3 service install`), then T3 Connect and T3's
    memory protection."""
    if not ctx.linux:
        return []
    version, exe = run_tool(ctx, "t3", ["--version"])
    if not version.ok:
        return [Check("t3 server", "info", "T3 Code (the chat window) isn't installed",
                      "run `brain tools install t3`")]
    data = t3_server.read_status(ctx.runner, exe, ctx.env)
    service, connect = t3_server.part(data, "service"), _connect(t3_server.part(data, "connect"))
    if service is not None and service.get("installed") is not True:
        return [Check("t3 server", "warn", "T3 Code is installed, but its background service isn't set up",
                      "run `brain tools install t3`")] + connect
    text = None if service is None else t3_server.service_status(ctx.runner, exe, ctx.env)
    if text is None:
        return [Check("t3 server", "warn", "couldn't read T3 Code's status", "run `t3 service status`")]
    found, after = t3_server.problems_in(text), connect + _protection(text)
    if found:
        return [Check("t3 server", "warn", f"T3 Code's background service isn't running properly "
                      f"({', '.join(found)})", "run `brain tools install t3`")] + after
    return [Check("t3 server", "ok", "T3 Code runs as a background service"
                  + (f" ({version.stdout.strip()[:40]})" if version.stdout.strip() else ""))] + after


def _connect(connect: Optional[dict]) -> List[Check]:
    """Whether T3 Connect is turned on, from `t3 status --json` (offline; reachability would need
    `t3 connect status`, which probes the network). None: unreadable, or a T3 without Connect."""
    if connect is None:
        return []
    if connect.get("enabled") is True:
        return [Check("t3 connect", "ok", "on")]
    revoked = connect.get("revoked") is True
    return [Check("t3 connect", "warn" if revoked else "info",
                  "T3 Connect removed this server's link" if revoked else
                  "T3 Connect is off, so T3 Code can't be reached from another computer",
                  ADMIN.format(command="t3 connect") + " as you")]


def _protection(text: str) -> List[Check]:
    """T3's memory protection, from `t3 service status`. Off is information only: an admin turns
    it on once (docs/runbook.md, "On a Linux server")."""
    on = t3_server.protection_in(text)
    if on is None:
        return []
    if on:
        return [Check("memory protection", "ok", "on")]
    return [Check("memory protection", "info", "off, so T3 Code can stop if agents fill the server's memory",
                  ADMIN.format(command="t3 service protect") + " as you, then `t3 service restart`")]


def check_key_files(ctx: Context) -> Optional[Check]:
    """Linux keeps saved keys in private files; say if they have become readable by others."""
    if not ctx.linux:
        return None
    problem = secret_files.problem(Path(ctx.home))
    if problem:
        return Check("saved keys", "warn", problem)
    return None
