"""`agentson --version` must answer, not exit 2.

Before 2026-12-05 the flag was unrecognised, so the only way to learn the
version was the banner printed by every other command.
"""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from cli.main import __version__


def test_version_flag_exits_zero():
    result = subprocess.run(
        [sys.executable, "-m", "cli.main", "--version"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"agentson {__version__}"


def test_version_matches_package_metadata():
    from importlib.metadata import version

    assert __version__ == version("agentson")


def test_banner_uses_the_same_version(capsys):
    from cli.main import _display_banner

    _display_banner()
    assert f"-{__version__}-" in capsys.readouterr().out
