"""Linux: the platform overrides in tools.json, T3 Code's command-line server and its service,
and `brain install` on a server (Linux commands faked through FakeRunner)."""

from __future__ import annotations

import io
import json
import logging

import pytest

from brainkit import osinfo
from brainkit.install import EX_TOOLS, BLOCK_BEGIN, profile_paths, run_install
from brainkit.paths import Workspace
from brainkit.runner import FakeRunner, Result
from brainkit.tools import ToolError, default_names, install_tool, load_tools
from release_helpers import make_release_dir, write

LOG = logging.getLogger("test-linux-tools")
USER = "alice"
T3_TOOL = {"name": "t3", "required": False, "check": ["t3", "--version"],
           "install": {"type": "t3-server", "url": "https://t3.codes/install.sh", "shell": "sh"}}


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    path = tmp_path / "home"
    path.mkdir()
    monkeypatch.setenv("HOME", str(path))
    monkeypatch.setenv("USER", USER)
    monkeypatch.delenv("BRAIN_HOME", raising=False)
    return path


# ---------------------------------------------------------------- osinfo


def test_osinfo_names_the_system(tmp_path):
    assert osinfo.normalise("Linux") == osinfo.normalise("linux2") == "linux"
    assert osinfo.normalise("Darwin") == "darwin"
    assert osinfo.detect(FakeRunner().on("uname", "-s", result=Result(0, "Linux\n"))) == "linux"
    assert osinfo.detect(FakeRunner().on("uname", "-s", result=Result(0, "Darwin\n"))) == "darwin"
    assert osinfo.detect(FakeRunner()) == osinfo.current()  # uname missing: Python's answer
    release = write(tmp_path / "os-release", 'NAME="Ubuntu"\nPRETTY_NAME="Ubuntu 24.04.1 LTS"\n')
    assert osinfo.linux_name(release) == "Ubuntu 24.04.1 LTS"
    assert osinfo.linux_name(tmp_path / "missing") == "Linux"


# ---------------------------------------------------------------- tools.json


def test_repo_tools_json_on_linux_and_mac(repo):
    path = repo / "kit" / ".kit" / "tools.json"
    raw = {t["name"]: t for t in json.loads(path.read_text())["tools"]}
    mac = {t["name"]: t for t in load_tools(path, "darwin")}
    linux = {t["name"]: t for t in load_tools(path, "linux")}
    # The Mac sees exactly what it saw before Linux support: the tool minus the "linux" object.
    for name, tool in raw.items():
        assert mac[name] == {k: v for k, v in tool.items() if k != "linux"}
    assert mac["t3"]["install"]["type"] == "mac-app-feed"
    # Linux: Claude Code and Codex use the same vendor scripts.
    assert linux["claude"] == mac["claude"] and linux["codex"] == mac["codex"]
    assert default_names(list(linux.values())) == ["claude", "t3"]
    # T3 Code: T3's own CLI installer, never pinned.
    assert linux["t3"]["check"] == ["t3", "--version"]
    assert linux["t3"]["install"] == {"type": "t3-server", "url": "https://t3.codes/install.sh",
                                      "shell": "sh"}
    # gws: upstream's Linux builds at the same pinned version as the Mac's.
    gws = linux["gws"]["install"]
    assert gws["version"] == mac["gws"]["install"]["version"]
    for arch, triple in (("arm64", "aarch64-unknown-linux-gnu"), ("x86_64", "x86_64-unknown-linux-gnu")):
        assert gws["assets"][arch]["url"].endswith(f"google-workspace-cli-{triple}.tar.gz")
        assert gws["version"] in gws["assets"][arch]["url"]
        assert len(gws["assets"][arch]["sha256"]) == 64
    assert all("linux" not in t for t in linux.values())


def test_load_tools_defaults_to_the_system_it_runs_on(repo, monkeypatch):
    path = repo / "kit" / ".kit" / "tools.json"
    for system in ("linux", "darwin"):
        monkeypatch.setattr(osinfo, "current", lambda: system)
        assert load_tools(path) == load_tools(path, system)


def test_load_tools_rejects_bad_overrides(tmp_path):
    base = {"name": "x", "check": ["x"], "install": {"type": "manual", "instructions": "x"}}
    for override in ({"url": "https://x"}, {"install": {"type": "nope"}}, "linux"):
        path = write(tmp_path / "tools.json", json.dumps({"tools": [dict(base, linux=override)]}))
        with pytest.raises(ToolError):
            load_tools(path)


# ---------------------------------------------------------------- T3 Code server


class FakeServer:
    """`t3` that appears once T3's installer has run, a service that appears once installed."""

    def __init__(self, home, cli=False, service=False, service_ok=True, supported=True, stopped=False):
        self.home, self.cli, self.service = home, cli, service
        self.service_ok, self.supported, self.stopped = service_ok, supported, stopped
        self.t3 = str(home / ".local" / "bin" / "t3")

    def runner(self) -> FakeRunner:
        fake = FakeRunner()
        fake.on("bash", "-c", result=self._installer)
        fake.on(self.t3, "--version", result=self._version)
        fake.on(self.t3, "status", "--json", result=self._status)
        fake.on(self.t3, "service", "status", result=self._service_status)
        fake.on(self.t3, "service", "install", result=self._service)
        fake.on(self.t3, "project", "add", result=Result(0))
        return fake

    def _installer(self, argv):
        write(self.home / ".local" / "bin" / "t3", "#!/bin/sh\n", 0o755)
        self.cli = True
        return Result(0)

    def _version(self, argv):
        return Result(0, "t3 v0.1.14\n") if self.cli else Result(127)

    def _status(self, argv):
        return Result(0, json.dumps({"service": {"supported": self.supported, "installed": self.service},
                                     "lan": {"enabled": False}}))

    def _service_status(self, argv):
        lines = ["T3 Code service", "  Status: installed · t3@0.1.14", "  Unit: x", "  Logs: y",
                 "  [restart-pending] A newer version is installed ..."]
        if self.stopped:
            lines.append("  [service-stopped] The service is not running. ...")
        return Result(0, "\n".join(lines) + "\n")

    def _service(self, argv):
        if not self.service_ok:
            return Result(1, "", "[linger-disabled] Lingering is disabled. Run `sudo loginctl enable-linger "
                                 "\"$(id -un)\"` on this machine, then retry.\nmore detail")
        self.service, self.stopped = True, False
        return Result(0)


def argvs(fake, *prefix):
    return [a for a in fake.argvs() if a[:len(prefix)] == list(prefix)]


def test_fresh_server_installs_the_cli_then_the_service_and_adds_the_project(home):
    server = FakeServer(home)
    fake = server.runner()
    outcome = install_tool(T3_TOOL, fake, home, LOG, platform="linux")
    assert (outcome.status, outcome.message) == ("installed", "t3 v0.1.14")
    script = argvs(fake, "bash", "-c")
    assert script == [["bash", "-c", "set -o pipefail; curl -fsSL https://t3.codes/install.sh | sh"]]
    assert argvs(fake, server.t3, "service", "install")
    assert argvs(fake, server.t3, "project", "add") == [
        [server.t3, "project", "add", str(home / "brain"), "--title", "brain"]]
    # T3 turns lingering on itself: the kit never runs sudo or loginctl.
    assert not any(a[0] in ("sudo", "loginctl") for a in fake.argvs())


def test_installed_server_is_left_alone(home):
    server = FakeServer(home, cli=True, service=True)
    write(home / ".local" / "bin" / "t3", "#!/bin/sh\n", 0o755)
    fake = server.runner()
    outcome = install_tool(T3_TOOL, fake, home, LOG, platform="linux")
    assert outcome.status == "present"  # a pending restart is T3's to offer, not a fault
    assert not argvs(fake, "bash") and not argvs(fake, server.t3, "service", "install")
    assert not argvs(fake, server.t3, "project", "add")


def test_stopped_service_is_repaired_without_adding_the_project_again(home):
    server = FakeServer(home, cli=True, service=True, stopped=True)
    write(home / ".local" / "bin" / "t3", "#!/bin/sh\n", 0o755)
    fake = server.runner()
    assert install_tool(T3_TOOL, fake, home, LOG, platform="linux").status == "installed"
    assert argvs(fake, server.t3, "service", "install") and not argvs(fake, "bash")
    assert not argvs(fake, server.t3, "project", "add")


def test_cli_present_but_no_service_installs_the_service_and_adds_the_project(home):
    """The second run after a failed service set-up (`brain tools install t3`)."""
    server = FakeServer(home, cli=True)
    write(home / ".local" / "bin" / "t3", "#!/bin/sh\n", 0o755)
    fake = server.runner()
    assert install_tool(T3_TOOL, fake, home, LOG, platform="linux").status == "installed"
    assert not argvs(fake, "bash") and argvs(fake, server.t3, "service", "install")
    assert len(argvs(fake, server.t3, "project", "add")) == 1


def test_service_failures_show_t3s_own_first_line(home):
    fake = FakeServer(home, service_ok=False).runner()
    outcome = install_tool(T3_TOOL, fake, home, LOG, platform="linux")
    assert outcome.status == "failed" and "sudo loginctl enable-linger" in outcome.message
    assert "more detail" not in outcome.message
    assert not argvs(fake, str(home / ".local" / "bin" / "t3"), "project", "add")
    fake = FakeServer(home, supported=False).runner()
    assert install_tool(T3_TOOL, fake, home, LOG, platform="linux").status == "failed"


def test_mac_app_types_are_refused_off_a_mac(home):
    tool = {"name": "t3", "required": False, "check": [],
            "install": {"type": "mac-app-feed", "feed": "https://example.invalid/latest-mac.yml",
                        "zip_suffix": {"x86_64": "-x64.zip"}, "app_glob": "T3 Code*.app"}}
    fake = FakeRunner()
    outcome = install_tool(tool, fake, home, LOG, platform="linux")
    assert outcome.status == "unavailable" and fake.calls == []


# ---------------------------------------------------------------- brain install on Linux


TOOLS = {"tools": [
    {"name": "claude", "required": True, "default": True, "check": ["claude", "--version"],
     "install": {"type": "script", "url": "https://claude.ai/install.sh", "shell": "bash"}},
    {"name": "t3", "required": False, "default": True, "check": [],
     "install": {"type": "mac-app-feed", "feed": "https://example.invalid/latest-mac.yml",
                 "zip_suffix": {"x86_64": "-x64.zip"}, "app_glob": "T3 Code*.app"},
     "linux": {"check": ["t3", "--version"], "install": T3_TOOL["install"]}},
]}


@pytest.fixture
def release(tmp_path):
    files = {"AGENTS.md": "rules\n", ".kit/tools.json": json.dumps(TOOLS)}
    return make_release_dir(tmp_path / "rel", "0.1.0", files=files, templates={"me.md": "# Me\n"})


def linux_install(release, home, fake, **kwargs):
    ws = Workspace(home / "brain")
    out = io.StringIO()
    code = run_install(release, ws, home, fake, LOG, out=out, platform="linux", **kwargs)
    return ws, code, out.getvalue()


def test_install_on_linux_without_tools(release, home):
    ws, code, text = linux_install(release, home, FakeRunner(), no_tools=True)
    assert code == 0, text
    assert BLOCK_BEGIN in (home / ".profile").read_text()
    assert not (home / ".zprofile").exists()
    assert "run `t3 connect`" in text and "app.t3.codes" in text and "set me up" in text
    assert "tailnet" not in text and "t3 pair" not in text
    assert "choose Add project and select ~/brain" in text
    assert "new Terminal window" not in text
    assert f"as {USER}" in text


def test_install_on_linux_sets_up_t3_and_adds_the_brain_project(release, home):
    server = FakeServer(home)
    fake = server.runner().on("claude", "--version", result=Result(0, "2.1.0 (Claude Code)\n"))
    ws, code, text = linux_install(release, home, fake)
    assert code == 0, text
    assert "t3: installed" in text
    assert argvs(fake, server.t3, "project", "add") == [
        [server.t3, "project", "add", str(ws.root), "--title", "brain"]]
    assert "latest-mac.yml" not in " ".join(" ".join(a) for a in fake.argvs())
    assert "Fix T3 Code first" not in text


def test_reinstall_on_linux_doesnt_add_the_project_again(release, home):
    server = FakeServer(home, cli=True, service=True)
    write(home / ".local" / "bin" / "t3", "#!/bin/sh\n", 0o755)
    fake = server.runner().on("claude", "--version", result=Result(0, "2.1.0 (Claude Code)\n"))
    ws, code, text = linux_install(release, home, fake)
    assert code == 0 and "t3: already installed" in text
    assert not argvs(fake, server.t3, "project", "add")


def test_install_on_linux_when_the_service_cant_be_set_up(release, home):
    server = FakeServer(home, service_ok=False)
    fake = server.runner().on("claude", "--version", result=Result(0, "2.1.0 (Claude Code)\n"))
    ws, code, text = linux_install(release, home, fake)
    assert code == 0, text  # T3 is not required: the brain folder works, the admin fixes T3
    assert "t3: FAILED" in text and "sudo loginctl enable-linger" in text
    assert "Fix T3 Code first" in text
    assert not argvs(fake, server.t3, "project", "add")


def test_install_on_linux_without_claude_stops_with_exit_3(release, home):
    fake = FakeServer(home).runner()  # no claude, and its installer "succeeds" without one
    ws, code, text = linux_install(release, home, fake)
    assert code == EX_TOOLS and "Claude Code didn't install" in text


def test_linux_next_steps_use_codex_device_login():
    from brainkit.install import next_steps_linux

    text = next_steps_linux("~/brain", USER, codex=True)
    assert "`codex login --device-auth`" in text and "ChatGPT security settings" in text
    assert "codex" not in next_steps_linux("~/brain", USER)


def test_profile_paths(home):
    assert profile_paths(home, "darwin") == [home / ".zprofile"]
    assert profile_paths(home, "linux") == [home / ".profile"]
    write(home / ".bash_profile", "# mine\n")
    assert profile_paths(home, "linux") == [home / ".profile", home / ".bash_profile"]


def test_add_project_retries_while_the_server_starts(tmp_path):
    # Seen on a real server (30 Nov 2026): the first `t3 project add` ran before T3 was up.
    from brainkit import t3_server

    class StartingServer:
        def __init__(self, failures):
            self.failures, self.calls = failures, 0

        def run(self, argv, **_):
            self.calls += 1
            return Result(1 if self.calls <= self.failures else 0)

    waits = []
    slow = StartingServer(failures=2)
    assert t3_server.add_project(slow, "t3", tmp_path, {}, sleep=waits.append) is True
    assert slow.calls == 3 and len(waits) == 2

    down = StartingServer(failures=99)
    assert t3_server.add_project(down, "t3", tmp_path, {}, tries=3, sleep=waits.append) is False
    assert down.calls == 3
