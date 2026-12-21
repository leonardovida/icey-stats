"""Helpers for owner-side releases. No panel or secret-store access."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMIT = re.compile(r"^[0-9a-f]{40}$")
SERVER = re.compile(r"^[A-Za-z0-9_.-]+@[A-Za-z0-9_.:-]+$|^[A-Za-z0-9_.-]+$")
HOSTNAME = re.compile(r"^[a-z0-9]([a-z0-9.-]{0,251}[a-z0-9])?$")


class Abort(SystemExit):
    """Stop with a message on stderr. Messages never contain secret values."""

    def __init__(self, message: str) -> None:
        print(f"error: {message}", file=sys.stderr)
        super().__init__(1)


def load_target() -> dict[str, str]:
    target = json.loads((ROOT / "deploy" / "target.json").read_text())
    if not HOSTNAME.match(target.get("hostname", "")):
        raise Abort("deploy/target.json hostname is invalid")
    if not SERVER.match(target.get("server", "")):
        raise Abort("deploy/target.json server is invalid")
    if target.get("appLabel") != "vps.app=icey-stats":
        raise Abort("unexpected deployment owner")
    return target


def git(*args: str, input: str | None = None) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True, input=input).stdout


def assert_commit(value: str) -> str:
    if not COMMIT.fullmatch(value or ""):
        raise Abort("use a full 40-character commit SHA")
    return value
