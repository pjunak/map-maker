"""The heavy-run guard's memory ceiling, on a small child that holds 400 MB, and its
time limit, on a child that sleeps."""

import os
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="the ceiling uses a Windows job")

GUARD = Path(__file__).resolve().parents[1] / "tools" / "heavy.py"
CHILD = "held = bytearray(400 * 2**20); held[::4096] = b'x' * len(held[::4096]); print('held')"
SLEEPER = "import time; print('asleep', flush=True); time.sleep(120); print('woke')"


def _run(*options: str, child: str = CHILD) -> subprocess.CompletedProcess[str]:
    """The child under the guard, with a private mutex so it never queues behind real runs."""
    env = {"MAP_MAKER_HEAVY_MUTEX": f"Local\\map-maker-test-{uuid.uuid4().hex}"}
    return subprocess.run(
        [sys.executable, str(GUARD), "--idle-load", "1.0", *options, "--",
         sys.executable, "-c", child],
        capture_output=True, text=True, timeout=120, env={**os.environ, **env},
    )


def test_ceiling_stops_a_command_that_holds_more() -> None:
    result = _run("--memory", "0.2")
    assert result.returncode != 0
    assert "held" not in result.stdout
    assert "ran into the memory ceiling" in result.stderr


def test_command_under_the_ceiling_runs_and_reports_its_peak() -> None:
    result = _run("--memory", "2")
    assert result.returncode == 0
    assert "held" in result.stdout
    assert "peak committed memory" in result.stderr
    assert "ran into" not in result.stderr
    assert "for at most 30 minutes" in result.stderr  # the limit nobody asked for


def test_zero_means_no_ceiling() -> None:
    result = _run("--memory", "0")
    assert result.returncode == 0
    assert "held" in result.stdout
    assert "no memory ceiling" in result.stderr


def test_a_command_past_its_time_limit_is_ended() -> None:
    result = _run("--timeout", "0.05", child=SLEEPER)
    assert result.returncode == 124
    assert "asleep" in result.stdout
    assert "woke" not in result.stdout
    assert "ended after 0.05 minutes" in result.stderr


def test_zero_minutes_means_no_time_limit() -> None:
    result = _run("--timeout", "0", "--memory", "2")
    assert result.returncode == 0
    assert "no time limit" in result.stderr
