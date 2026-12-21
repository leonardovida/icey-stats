"""Pure helpers of scripts/provision.py and scripts/deploy.py. Nothing here touches SSH, Dokploy or 1Password."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import vpslib  # noqa: E402

@pytest.mark.parametrize("value", ["HEAD", "0" * 39, "C" * 40, "a" * 40 + "\n", "../../etc", ""])
def test_invalid_release_revision(value: str) -> None:
    with pytest.raises(SystemExit):
        vpslib.assert_commit(value)


def test_full_release_revision() -> None:
    assert vpslib.assert_commit("d" * 40) == "d" * 40


def test_retired_provisioner_does_not_create_a_second_writer(tmp_path: Path) -> None:
    result = subprocess.run([sys.executable, str(ROOT / "scripts/provision.py")], capture_output=True,
                            cwd=tmp_path, env={"PATH": "/usr/bin:/bin"}, timeout=10)
    assert result.returncode == 2 and b"retired" in result.stderr


def test_public_workflow_never_uses_production_access() -> None:
    checks = (ROOT / ".github/workflows/ci.yml").read_text()
    assert "runs-on: ubuntu-latest" in checks
    assert "secrets." not in checks
    assert "runs-on: vps" not in checks


def test_target_matches_the_managed_app() -> None:
    target = vpslib.load_target()
    assert target["repository"] == "leonardovida/icey-stats"
    assert target["server"] == "root@178.105.139.229"
    assert target["hostname"] == "icey-stats.178-105-139-229.sslip.io"
    assert "composeId" not in target
    assert target["appLabel"] == "vps.app=icey-stats"


@pytest.mark.parametrize("script", ["deploy.py", "provision.py"])
def test_scripts_show_help_without_side_effects(script: str, tmp_path: Path) -> None:
    # Point the secrets mount at a missing file: even a regression here can never read the real one.
    env = {"PATH": "/usr/bin:/bin", "PERSONAL_APPS_ENV_FILE": str(tmp_path / "missing")}
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / script), "--help"],
                            capture_output=True, text=True, timeout=30, env=env)
    assert result.returncode == 0
    assert "usage" in result.stdout.lower()


@pytest.mark.parametrize("script", ["query", "summary", "_remote-admin"])
def test_bin_scripts_parse(script: str) -> None:
    subprocess.run(["sh", "-n", str(ROOT / "bin" / script)], check=True)
