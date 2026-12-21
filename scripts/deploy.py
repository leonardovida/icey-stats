#!/usr/bin/env python3
"""Build a tested release on the private host and hand it to the operations controller."""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path
from vpslib import Abort, ROOT, assert_commit, git


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("deploy", help="test and release the current main commit")
    for action in ("rollback", "adopt"):
        sub.add_parser(action).add_argument("commit")
    args = parser.parse_args()
    ops = Path(os.environ.get("VPS_OPS_ROOT", Path.home() / ".local/share/vps-ops"))
    if git("status", "--porcelain").strip():
        raise Abort("clean the checkout before deploying")
    git("fetch", "--quiet", "origin", "main")
    head = assert_commit(git("rev-parse", "HEAD").strip())
    if head != git("rev-parse", "origin/main").strip():
        raise Abort("release from the merged main revision")
    commit = assert_commit(getattr(args, "commit", head))
    if subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"], cwd=ROOT).returncode:
        raise Abort("not a main commit")
    if args.action != "rollback":
        subprocess.run(["uv", "run", "--frozen", "pytest", "-q"], cwd=ROOT, check=True)
    command = [ops / "bin/release", args.action, "icey-stats", commit]
    if args.action == "deploy":
        with subprocess.Popen(["git", "archive", commit], cwd=ROOT, stdout=subprocess.PIPE) as archive:
            subprocess.run(command, stdin=archive.stdout, check=True)
            if archive.wait():
                raise Abort("archive failed")
    else:
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
