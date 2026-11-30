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
BASICS = (("curl", "curl"), ("tar", "tar"))  # (command, Ubuntu package)
TAILSCALE_GET = "ask whoever looks after this server to install Tailscale (https://tailscale.com/download/linux)"


def check_system(ctx: Context) -> Optional[Check]:
    if not ctx.linux:
        return None
    return Check("system", "ok", f"{osinfo.linux_name()} (Linux server)")


def check_basics(ctx: Context) -> Optional[Check]:
    """What T3's installer and the kit's downloads need; the Mac has them built in."""
    if not ctx.linux:
        return None
    missing = [(name, package) for name, package in BASICS if ctx.run([name, "--version"]).returncode == 127]
    if not missing:
        return Check("server tools", "ok", "curl and tar are installed")
    names = " ".join(name for name, _ in missing)
    packages = " ".join(package for _, package in missing)
    return Check("server tools", "fail", f"missing on this server: {names}",
                 ADMIN.format(command=f"sudo apt-get install -y {packages}"))


def check_t3_server(ctx: Context) -> List[Check]:
    """T3 Code as a background service (T3's own `t3 service install`)."""
    if not ctx.linux:
        return []
    version, exe = run_tool(ctx, "t3", ["--version"])
    if not version.ok:
        return [Check("t3 server", "info", "T3 Code (the chat window) isn't installed",
                      "run `brain tools install t3`")]
    service = t3_server.status(ctx.runner, exe, ctx.env)
    if service is not None and service.get("installed") is not True:
        return [Check("t3 server", "warn", "T3 Code is installed, but its background service isn't set up",
                      "run `brain tools install t3`")]
    found = None if service is None else t3_server.problems(ctx.runner, exe, ctx.env)
    if found is None:
        return [Check("t3 server", "warn", "couldn't read T3 Code's status", "run `t3 service status`")]
    if found:
        return [Check("t3 server", "warn", f"T3 Code's background service isn't running properly "
                      f"({', '.join(found)})", "run `brain tools install t3`")]
    return [Check("t3 server", "ok", "T3 Code runs as a background service"
                  + (f" ({version.stdout.strip()[:40]})" if version.stdout.strip() else ""))]


def check_tailscale(ctx: Context) -> Optional[Check]:
    """People reach T3 Code over Tailscale. Information only: the brain itself works without."""
    if not ctx.linux:
        return None
    result, exe = run_tool(ctx, "tailscale", ["version"])
    if not result.ok:
        return Check("tailscale", "info", "Tailscale isn't installed, so T3 Code can't be reached from "
                     "another computer", TAILSCALE_GET)
    if ctx.run([exe, "status"]).ok:  # output not shown: it lists other machines
        return Check("tailscale", "ok", "connected")
    return Check("tailscale", "warn", "Tailscale isn't connected", ADMIN.format(command="sudo tailscale up"))


def check_key_files(ctx: Context) -> Optional[Check]:
    """Linux keeps saved keys in private files; say if they have become readable by others."""
    if not ctx.linux:
        return None
    problem = secret_files.problem(Path(ctx.home))
    if problem:
        return Check("saved keys", "warn", problem)
    return None
