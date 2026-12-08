"""Version CLI tests for weboql-server."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from weboql import main as weboql_main


def _expected_version() -> str:
    return (Path(__file__).resolve().parents[1] / "VERSION").read_text(encoding="utf-8").strip()


@pytest.mark.parametrize("flag", ["--version", "-V"])
def test_cli_version_flags(flag: str, capsys) -> None:
    expected = f"weboql-server {_expected_version()}\n"
    with pytest.raises(SystemExit) as exc:
        weboql_main.run([flag])
    assert exc.value.code == 0
    assert capsys.readouterr().out == expected


def test_cli_version_subprocess() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    existing_pp = os.environ.get("PYTHONPATH", "")
    pp = f"{repo_root}{os.pathsep}{existing_pp}" if existing_pp else str(repo_root)
    result = subprocess.run(
        [sys.executable, "-B", "-m", "weboql.main", "--version"],
        cwd=repo_root,
        env={"PATH": "", "PYTHONPATH": pp},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == f"weboql-server {_expected_version()}"
