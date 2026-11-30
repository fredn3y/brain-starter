"""Linux keys: private files behind the same `brain secret` commands and `secrets` API, and the
guard keeping the AI out of them."""

from __future__ import annotations

import io
import json
import os
import stat

import pytest

from brainkit import cli, guard, secret_files
from brainkit import secrets
from brainkit.runner import FakeRunner

SECRET = "xoxp-1234567890-abcdefghijkl"


@pytest.fixture
def home(tmp_path, monkeypatch):
    path = tmp_path / "home"
    path.mkdir()
    monkeypatch.setenv("HOME", str(path))
    return path


@pytest.fixture
def linux(monkeypatch, home):
    monkeypatch.setattr(secrets, "_platform", lambda: "linux")
    return home


def mode(path) -> int:
    return stat.S_IMODE(os.lstat(str(path)).st_mode)


def test_store_get_exists_delete_in_private_files(linux):
    fake = FakeRunner()
    assert secrets.uses_files() and not secrets.exists(fake, "slack")
    assert secrets.get(fake, "slack") is None
    secrets.store(fake, "slack", f"  {SECRET}\n")
    folder = linux / ".config" / "brain-secrets"
    assert mode(folder) == 0o700 and mode(folder / "slack") == 0o600
    assert (folder / "slack").read_text() == SECRET + "\n"
    assert secrets.exists(fake, "slack") and secrets.get(fake, "slack") == SECRET
    assert secrets.delete(fake, "slack") and not secrets.delete(fake, "slack")
    assert fake.calls == []  # no `security`, nothing in any argv
    assert [p.name for p in folder.iterdir()] == []  # no temporary files left behind


def test_platform_argument_picks_the_store(home):
    secrets.store(FakeRunner(), "slack", SECRET, platform="linux", home=home)
    assert secrets.get(FakeRunner(), "slack", platform="linux", home=home) == SECRET
    with pytest.raises(ValueError):
        secrets.store(FakeRunner(), "slack", "bad value with spaces", platform="linux", home=home)


def test_loose_permissions_are_refused_without_the_value(linux):
    secrets.store(FakeRunner(), "slack", SECRET)
    key = linux / ".config" / "brain-secrets" / "slack"
    os.chmod(str(key), 0o644)
    with pytest.raises(secrets.SecretError) as caught:
        secrets.get(FakeRunner(), "slack")
    assert "chmod 600" in str(caught.value) and SECRET not in str(caught.value)
    assert "can be read by other users" in secret_files.problem(linux)
    os.chmod(str(key), 0o600)
    os.chmod(str(key.parent), 0o755)
    with pytest.raises(secrets.SecretError):
        secrets.get(FakeRunner(), "slack")
    secrets.store(FakeRunner(), "slack", SECRET)  # saving again makes the folder private
    assert mode(key.parent) == 0o700 and secret_files.problem(linux) is None


def test_links_are_refused(linux, tmp_path):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir(mode=0o700)
    (linux / ".config").mkdir()
    os.symlink(str(elsewhere), str(linux / ".config" / "brain-secrets"))
    with pytest.raises(secrets.SecretError):
        secrets.store(FakeRunner(), "slack", SECRET)
    assert list(elsewhere.iterdir()) == []


def test_unknown_names_are_refused(linux):
    with pytest.raises(secrets.SecretError):
        secrets.get(FakeRunner(), "../../.ssh/id_rsa")


# ---------------------------------------------------------------- CLI


def test_cli_set_in_a_terminal(ws, linux, monkeypatch, capsys):
    monkeypatch.setattr(secrets, "_stdin_is_terminal", lambda: True)
    monkeypatch.setattr(secrets, "_ask", lambda prompt: SECRET)
    assert cli.main(["--workspace", str(ws.root), "secret", "set", "slack"]) == 0
    out, err = capsys.readouterr()
    assert "Saved: slack (in a private file only you can read (~/.config/brain-secrets))" in out
    assert SECRET not in out + err
    assert SECRET not in (ws.logs / "brain.log").read_text()
    assert cli.main(["--workspace", str(ws.root), "secret", "check", "slack"]) == 0
    assert cli.main(["--workspace", str(ws.root), "secret", "list"]) == 0
    assert cli.main(["--workspace", str(ws.root), "secret", "delete", "slack"]) == 0
    out, err = capsys.readouterr()
    assert "slack: present" in out and "airwallex-key: missing" in out and "Deleted: slack" in out
    assert SECRET not in out + err


@pytest.mark.parametrize("argv,tty", [(["--gui"], True), ([], False)], ids=["gui", "no-terminal"])
def test_cli_set_without_a_terminal_says_where_to_run_it(ws, linux, monkeypatch, capsys, argv, tty):
    monkeypatch.setattr(secrets, "_stdin_is_terminal", lambda: tty)
    monkeypatch.setattr(secrets, "_ask", lambda prompt: pytest.fail("must not ask"))
    assert cli.main(["--workspace", str(ws.root), "secret", "set", "slack"] + argv) == 2
    err = capsys.readouterr().err
    assert "no pop-up on a server" in err and "brain secret set slack" in err
    assert not (linux / ".config" / "brain-secrets").exists()


# ---------------------------------------------------------------- guard


def payload(tool, **tool_input):
    return {"tool_name": tool, "tool_input": tool_input}


@pytest.mark.parametrize("command", [
    "cat ~/.config/brain-secrets/slack",
    "head -c 100 /home/alice/.config/brain-secrets/claude-oauth-token",
    "ls ~/.config/brain-secrets && cat ~/.config/brain-secrets/*",
    "sh -c 'cat $HOME/.config/brain-secrets/slack'",
    "cp -r ~/.config/brain-secrets /tmp/x",
])
def test_guard_blocks_reading_key_files(command):
    reason = guard.check_command(command)
    assert reason and "saved keys are off limits" in reason


def test_guard_allows_the_brain_secret_commands():
    for command in ("brain secret check slack", "brain secret list", "brain secret set slack"):
        assert guard.check_command(command) is None


def test_guard_blocks_key_files_through_read_grep_and_edit(tmp_path):
    home = tmp_path / "home"
    brain = home / "brain"
    (home / ".config" / "brain-secrets").mkdir(parents=True)
    brain.mkdir()
    key = str(home / ".config" / "brain-secrets" / "slack")
    assert guard.decide(payload("Read", file_path=key), brain)
    assert guard.decide(payload("Edit", file_path=key, old_string="a", new_string="b"), brain)
    assert guard.decide(payload("Write", file_path=key, content="x"), brain)
    assert guard.check_search(key, brain, home)
    assert guard.check_search(str(home), brain, home)  # a folder holding the keys
    assert guard.check_search(str(home / ".config"), brain, home)
    assert guard.check_search("..", brain, home)  # relative to the brain folder: home
    assert guard.check_search(str(brain), brain, home) is None
    assert guard.check_search("", brain, home) is None
    assert guard.check_search("tasks", brain, home) is None


def test_guard_lets_grep_search_home_where_there_is_no_key_folder(tmp_path):
    """Every Mac: no ~/.config/brain-secrets, so searching the home folder is fine; the
    credential-path checks still apply."""
    home = tmp_path / "home"
    brain = home / "brain"
    brain.mkdir(parents=True)
    assert guard.check_search(str(home), brain, home) is None
    assert guard.check_search("..", brain, home) is None
    assert guard.check_search(str(home / ".config" / "gws" / "credentials.json"), brain, home)
    assert guard.check_search(str(home / ".config" / "brain-secrets"), brain, home)


def test_guard_hook_on_grep_end_to_end(tmp_path, monkeypatch):
    home = tmp_path / "home"
    (home / "brain").mkdir(parents=True)
    (home / ".config" / "brain-secrets").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    data = json.dumps({"tool_name": "Grep", "cwd": str(home / "brain"),
                       "tool_input": {"pattern": "xoxp", "path": str(home)}})
    assert guard.main(stdin=io.StringIO(data), environ={"CLAUDE_PROJECT_DIR": str(home / "brain")}) == 2


def test_settings_deny_and_hook_cover_the_key_folder(repo):
    settings = json.loads((repo / "kit" / ".claude" / "settings.json").read_text())
    deny = settings["permissions"]["deny"]
    assert "Read(~/.config/brain-secrets/**)" in deny and "Edit(~/.config/brain-secrets/**)" in deny
    matcher = settings["hooks"]["PreToolUse"][0]["matcher"].split("|")
    assert {"Bash", "Read", "Grep", "Edit", "Write"} <= set(matcher)
