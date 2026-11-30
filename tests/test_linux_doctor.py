"""`brain doctor` on a Linux server (Linux commands faked through FakeRunner), and the report."""

from __future__ import annotations

import json
import os
import sys
import zipfile
from collections import namedtuple

import pytest

from brainkit import doctor, osinfo, report
from brainkit import secrets
from brainkit.config import Config
from brainkit.paths import Workspace
from brainkit.runner import FakeRunner, Result
from release_helpers import write

Usage = namedtuple("Usage", "total used free")
GB = 1024 ** 3
USER = "alice"


def server_runner(service=True, problems=(), tailscale=True):
    fake = FakeRunner()
    fake.on("uname", "-m", result=Result(0, "x86_64\n"))
    fake.on("curl", "--version", result=Result(0, "curl 8.5.0\n"))
    fake.on("tar", "--version", result=Result(0, "tar (GNU tar) 1.35\n"))
    fake.on("claude", "--version", result=Result(0, "2.1.300 (Claude Code)\n"))
    fake.on("claude", "auth", "status", result=Result(0, '{"loggedIn": true}'))
    fake.on("t3", "--version", result=Result(0, "t3 v0.1.14\n"))
    fake.on("t3", "status", "--json",
            result=Result(0, json.dumps({"service": {"supported": True, "installed": service}})))
    status = "".join(f"  [{name}] ...\n" for name in problems)
    fake.on("t3", "service", "status", result=Result(0, "T3 Code service\n  Status: installed\n" + status))
    if tailscale:
        fake.on("tailscale", "version", result=Result(0, "1.90.0\n"))
        fake.on("tailscale", "status", result=Result(0, "100.64.0.1 server alice@ linux -\n"))
    return fake


class Server:
    def __init__(self, tmp_path, at, monkeypatch):
        self.home = tmp_path / "home"
        self.ws = Workspace(self.home / "brain")
        self.ws.root.mkdir(parents=True)
        self.ws.ensure_dirs()
        self.ws.tasks.mkdir()
        self.now = at(2026, 10, 20, 10, 0)
        data = {"projects": {str(self.ws.root): {"hasTrustDialogAccepted": True}}}
        write(self.home / ".claude.json", json.dumps(data))
        release = write(tmp_path / "os-release", 'PRETTY_NAME="Ubuntu 24.04.1 LTS"\n')
        monkeypatch.setattr(osinfo, "OS_RELEASE", release)
        monkeypatch.setattr(doctor, "disk_usage", lambda path: Usage(80 * GB, 40 * GB, 40 * GB))
        self.runner = server_runner()

    def checks(self, quick=False):
        env = {"PATH": "/usr/bin", "HOME": str(self.home), "USER": USER}
        return doctor.run_checks(self.ws, Config(), self.runner, quick=quick, platform="linux",
                                 env=env, now=self.now, home=str(self.home))

    def by_name(self):
        return {check.name: check for check in self.checks()}


@pytest.fixture
def server(tmp_path, at, monkeypatch):
    monkeypatch.setitem(sys.modules, "brainkit.slack_api", None)
    return Server(tmp_path, at, monkeypatch)


def test_healthy_memory_only_server_has_no_problems(server):
    checks = server.checks()
    problems = [(c.name, c.message) for c in checks if c.status in ("warn", "fail")]
    assert problems == []
    names = [c.name for c in checks]
    assert names == ["system", "cpu", "server tools", "python", "kit", "folders", "settings", "claude",
                     "claude login", "claude trust", "codex", "google", "slack", "schedule", "disk",
                     "t3 server", "tailscale"]
    found = {c.name: c for c in checks}
    assert found["system"].message == "Ubuntu 24.04.1 LTS (Linux server)"
    assert found["t3 server"].status == "ok" and "background service" in found["t3 server"].message
    assert found["slack"].status == "info" and found["schedule"].status == "info"
    assert "Linux" in found["schedule"].message
    for mac_only in ("macos", "command line tools", "time machine", "mdm", "t3 app"):
        assert mac_only not in found
    assert not any(argv[0] in ("security", "launchctl", "sw_vers", "xcode-select", "tmutil", "profiles")
                   for argv in server.runner.argvs())


def test_claude_login_fix_points_to_a_server_terminal(server):
    server.runner.rules.insert(0, (("claude", "auth", "status"), Result(1, '{"loggedIn": false}')))
    check = server.by_name()["claude login"]
    assert check.status == "fail" and "T3 Code's terminal, or SSH" in check.fix


def test_t3_service_problems_name_the_fix(server):
    server.runner = server_runner(service=False)
    check = server.by_name()["t3 server"]
    assert check.status == "warn" and check.fix == "run `brain tools install t3`"
    for problems in (["service-stopped"], ["service-disabled", "service-stopped"], ["linger-disabled"]):
        server.runner = server_runner(problems=problems)
        check = server.by_name()["t3 server"]
        assert check.status == "warn" and problems[0] in check.message
        assert check.fix == "run `brain tools install t3`"
    server.runner = server_runner(problems=["restart-pending"])  # T3 offers that itself
    assert server.by_name()["t3 server"].status == "ok"


def test_missing_t3_and_tailscale_are_information(server):
    server.runner = server_runner(tailscale=False)
    server.runner.rules = [r for r in server.runner.rules if r[0][0] != "t3"]
    found = server.by_name()
    assert found["t3 server"].status == "info" and "brain tools install t3" in found["t3 server"].fix
    assert found["tailscale"].status == "info" and "tailscale.com" in found["tailscale"].fix
    assert not any(c.status == "fail" for c in found.values())


def test_missing_server_tools_fail_with_the_apt_line(server):
    server.runner.rules.insert(0, (("curl",), Result(127)))
    check = server.by_name()["server tools"]
    assert check.status == "fail" and "curl" in check.message
    assert "sudo apt-get install -y curl" in check.fix


def test_slack_and_the_claude_token_come_from_key_files(server, monkeypatch):
    secrets.store(FakeRunner(), "slack", "xoxp-1111-2222-3333-supersecrettoken", platform="linux",
                  home=server.home)
    found = server.by_name()
    assert found["slack"].status == "ok" and found["slack"].message == "token saved"
    os.chmod(str(server.home / ".config" / "brain-secrets" / "slack"), 0o644)
    found = server.by_name()
    assert found["saved keys"].status == "warn" and "chmod 600" in found["saved keys"].message
    key = server.home / ".config" / "brain-secrets" / "slack"
    key.unlink()
    os.symlink(str(server.home / "elsewhere"), str(key))
    message = server.by_name()["saved keys"].message
    assert "is a link" in message and "brain secret delete slack" in message and "chmod" not in message


def test_report_names_the_linux_system(ws, tmp_path, at, monkeypatch):
    release = write(tmp_path / "os-release", 'PRETTY_NAME="Ubuntu 24.04.1 LTS"\n')
    monkeypatch.setattr(osinfo, "OS_RELEASE", release)
    path = report.make_report(ws, Config(), FakeRunner(), at(2026, 10, 20, 9, 12), platform="linux",
                              home=str(tmp_path))
    with zipfile.ZipFile(str(path)) as archive:
        summary = archive.read("summary.txt").decode()
    assert "system: Ubuntu 24.04.1 LTS" in summary
