"""`brain trash` on Linux: the freedesktop.org trash (~/.local/share/Trash/files + info), with the
same refusals as on a Mac."""

from __future__ import annotations

import json
import os
from urllib.parse import unquote

import pytest

from brainkit import trash
from brainkit.paths import Workspace


@pytest.fixture
def home(tmp_path):
    h = tmp_path / "home"
    h.mkdir()
    return h


@pytest.fixture
def brain(home):
    ws = Workspace(home / "brain")
    (ws.root / ".kit").mkdir(parents=True)
    (ws.root / "tasks" / "archive").mkdir(parents=True)
    (ws.root / "AGENTS.md").write_text("kit")
    (ws.root / ".kit" / "manifest.json").write_text(json.dumps({"kit_files": {"AGENTS.md": {}}}))
    return ws


def run(paths, brain, home):
    return trash.trash_paths(paths, brain, home, cwd=brain.root, platform="linux")


def info(home, name):
    text = (home / ".local" / "share" / "Trash" / "info" / f"{name}.trashinfo").read_text()
    lines = text.splitlines()
    assert lines[0] == "[Trash Info]" and lines[2].startswith("DeletionDate=")
    return unquote(lines[1][len("Path="):])


def test_moves_into_the_xdg_trash_with_a_note(brain, home):
    folder = brain.root / "tasks" / "archive" / "old project"
    folder.mkdir()
    (folder / "a.txt").write_text("keep me")
    code, lines = run(["tasks/archive/old project"], brain, home)
    assert code == 0 and lines == ["Moved tasks/archive/old project to the Trash."]
    files = home / ".local" / "share" / "Trash" / "files"
    assert (files / "old project" / "a.txt").read_text() == "keep me"
    assert info(home, "old project") == str(folder.resolve())
    assert not (home / ".Trash").exists()
    assert oct(os.stat(str(files)).st_mode & 0o777) == "0o700"


def test_name_clashes_get_numbers_in_files_and_info(brain, home):
    for round_ in range(3):
        (brain.root / "notes.txt").write_text(str(round_))
        assert run(["notes.txt"], brain, home)[0] == 0
    files = home / ".local" / "share" / "Trash" / "files"
    assert sorted(p.name for p in files.iterdir()) == ["notes 2.txt", "notes 3.txt", "notes.txt"]
    assert (files / "notes 3.txt").read_text() == "2"
    assert info(home, "notes 3.txt").endswith("/brain/notes.txt")
    # A leftover note with no file still holds its name.
    (home / ".local" / "share" / "Trash" / "info" / "draft.md.trashinfo").write_text("[Trash Info]\n")
    (brain.root / "draft.md").write_text("d")
    code, lines = run(["draft.md"], brain, home)
    assert lines == ['Moved draft.md to the Trash as "draft 2.md" (that name was already there).']


def test_same_refusals_as_on_a_mac(brain, home):
    trash_root = home / ".local" / "share" / "Trash" / "files"
    trash_root.mkdir(parents=True)
    (trash_root / "old.txt").write_text("x")
    code, lines = run(["AGENTS.md", ".kit", str(brain.root), str(trash_root / "old.txt")], brain, home)
    assert code == 1
    assert lines == ["Not moved: AGENTS.md (it is part of the brain kit).",
                     "Not moved: .kit (it is part of the brain kit).",
                     f"Not moved: {brain.root} (it is the brain folder).",
                     f"Not moved: {trash_root / 'old.txt'} (it is already in the Trash)."]
    assert (brain.root / "AGENTS.md").is_file()


def test_failed_move_leaves_no_note(brain, home, monkeypatch):
    (brain.root / "a.txt").write_text("a")

    def refuse(src, dst):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(trash.os, "rename", refuse)
    code, lines = run(["a.txt"], brain, home)
    assert code == 1
    assert lines == ["Not moved: a.txt (the system didn't allow it). Ask whoever looks after the "
                     "server to remove it."]
    assert list((home / ".local" / "share" / "Trash" / "info").iterdir()) == []
    assert (brain.root / "a.txt").is_file()
