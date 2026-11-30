"""Keys on Linux: one file per key in ~/.config/brain-secrets/ (folder 0700, files 0600).

A server has no Keychain, so `brain secret` keeps each key in a file only the user can read,
outside the brain folder (so it never lands in a snapshot, report or the AI's working folder).
The guard, the deny rules and AGENTS.md treat this folder like the Keychain: the AI may not
read it. Values never appear in argv, output, logs or error messages. Writes are atomic
(temporary file, then rename); links are refused; a key file or folder that other users could
read is refused until fixed, as ssh does with keys.
The folder ignores XDG_CONFIG_HOME on purpose: the deny rule names this exact path.
"""

from __future__ import annotations

import os
import stat
from pathlib import Path
from typing import Optional

DIR_NAME = "brain-secrets"
DISPLAY = f"~/.config/{DIR_NAME}"
DIR_MODE = 0o700
FILE_MODE = 0o600
LOOSE = 0o077  # any group or other permission bit
MAX_BYTES = 4096


class FileSecretError(RuntimeError):
    """Messages name the key and the folder, never the value."""


def folder(home: Optional[Path] = None) -> Path:
    return Path(str(home) if home else str(Path.home())) / ".config" / DIR_NAME


def _path(name: str, home: Optional[Path]) -> Path:
    if not name or "/" in name or name.startswith("."):
        raise FileSecretError("bad key name")
    return folder(home) / name


def _check_folder(home: Optional[Path], create: bool) -> Optional[Path]:
    """The key folder, made private; None when it doesn't exist and create is False."""
    path = folder(home)
    try:
        info = os.lstat(str(path))
    except FileNotFoundError:
        if not create:
            return None
        path.parent.mkdir(parents=True, exist_ok=True)
        os.mkdir(str(path), DIR_MODE)
        info = os.lstat(str(path))
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        raise FileSecretError(f"{DISPLAY} isn't a plain folder, so keys can't be kept there")
    if info.st_uid != os.getuid():
        raise FileSecretError(f"{DISPLAY} belongs to another user")
    if info.st_mode & LOOSE:
        if not create:
            raise FileSecretError(f"{DISPLAY} can be opened by other users; "
                                  f"run `chmod 700 {DISPLAY}`")
        os.chmod(str(path), DIR_MODE)
    return path


def exists(name: str, home: Optional[Path] = None) -> bool:
    path = _path(name, home)
    if _check_folder(home, create=False) is None:
        return False
    return os.path.lexists(str(path))


def get(name: str, home: Optional[Path] = None) -> Optional[str]:
    """The stored value, or None when nothing is stored."""
    path = _path(name, home)
    if _check_folder(home, create=False) is None:
        return None
    try:
        fd = os.open(str(path), os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise FileSecretError(f"couldn't open the saved key {name} ({exc.strerror})") from None
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
            raise FileSecretError(f"the saved key {name} isn't a plain file of yours")
        if info.st_mode & LOOSE:
            raise FileSecretError(f"the saved key {name} can be read by other users; "
                                  f"run `chmod 600 {DISPLAY}/{name}`")
        data = os.read(fd, MAX_BYTES + 1)
    finally:
        os.close(fd)
    if len(data) > MAX_BYTES:
        raise FileSecretError(f"the saved key {name} is too long")
    return data.decode("utf-8", errors="replace").strip() or None


def store(name: str, value: str, home: Optional[Path] = None) -> None:
    """Save (or replace) the value: written to a temporary file (0600), then renamed over."""
    path = _path(name, home)
    directory = _check_folder(home, create=True)
    tmp = directory / f".{name}.tmp-{os.getpid()}"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(str(tmp), flags, FILE_MODE)
        try:
            os.write(fd, (value + "\n").encode("utf-8"))
            os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(str(tmp), str(path))
    except OSError as exc:
        raise FileSecretError(f"couldn't save the key {name} in {DISPLAY} ({exc.strerror})") from None
    finally:
        if os.path.lexists(str(tmp)):
            os.unlink(str(tmp))


def delete(name: str, home: Optional[Path] = None) -> bool:
    """True when something was deleted, False when nothing was stored."""
    path = _path(name, home)
    if _check_folder(home, create=False) is None:
        return False
    try:
        os.unlink(str(path))
    except FileNotFoundError:
        return False
    except OSError as exc:
        raise FileSecretError(f"couldn't delete the key {name} ({exc.strerror})") from None
    return True


def problem(home: Optional[Path] = None) -> Optional[str]:
    """For `brain doctor`: why the key folder isn't safe, or None (also when it doesn't exist)."""
    try:
        directory = _check_folder(home, create=False)
        if directory is None:
            return None
        for entry in os.listdir(str(directory)):
            info = os.lstat(str(directory / entry))
            if stat.S_ISLNK(info.st_mode):  # chmod would change the link's target, not the link
                return (f"the saved key {entry} is a link, which isn't allowed; remove it with "
                        f"`brain secret delete {entry}`, then save the key again with "
                        f"`brain secret set {entry}`")
            if info.st_mode & LOOSE:
                return f"the saved key {entry} can be read by other users; run `chmod 600 {DISPLAY}/{entry}`"
    except (FileSecretError, OSError) as exc:
        return str(exc)
    return None
