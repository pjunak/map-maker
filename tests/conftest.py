"""Test this checkout's sources, mark the slow files and release closed Tk objects
between tests."""

import gc
import os
import sys
from collections.abc import Generator
from pathlib import Path

import pytest

# Worktrees share the main checkout's virtualenv, whose editable install points
# at the main checkout's src. Put this checkout's src first, in-process and for
# test subprocesses (PYTHONPATH precedes site-packages), so every run tests the
# code beside these tests.
SRC = str(Path(__file__).resolve().parents[1] / "src")
sys.path.insert(0, SRC)
os.environ["PYTHONPATH"] = os.pathsep.join(
    path for path in (SRC, os.environ.get("PYTHONPATH")) if path
)

# The files that each take over 15 s on the development machine, together about three
# quarters of the suite's time. `-m "not slow"` leaves them out. Measure again with
# `python -m pytest --durations=0` when this list no longer fits.
SLOW_FILES = frozenset({
    "test_history_campaign",
    "test_history_campaign_cards",
    "test_history_campaign_readers",
    "test_history_harm_days",
    "test_history_player_twin",
    "test_history_reference_report",
    "test_history_residents",
    "test_planet",
    "test_planet_drawn_lakes",
    "test_planet_ground",
    "test_planet_highlands",
    "test_planet_open",
    "test_planet_ranges",
    "test_planet_regional",
    "test_planet_rivers",
    "test_planet_sea_control",
    "test_planet_sea_fragments",
    "test_planet_sea_margins",
    "test_planet_sea_tracks",
    "test_planet_stitch",
    "test_planet_stitch_levels",
    "test_planet_ui",
    "test_sea_floor_preview",
    "test_world_context_load",
    "test_world_geology_ui",
    "test_world_lakes_ui",
    "test_world_ranges_ui",
    "test_world_rivers_ui",
    "test_world_wonders_ui",
})


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if item.path.stem in SLOW_FILES:
            item.add_marker(pytest.mark.slow)


@pytest.fixture(autouse=True)
def plenty_of_memory(monkeypatch: pytest.MonkeyPatch) -> None:
    """Builds in tests never depend on how much memory the machine has free."""
    from map_maker.terrain.application import build_memory

    monkeypatch.setattr(build_memory, "available_memory_bytes", lambda: 2**50)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_protocol(item: pytest.Item) -> Generator[None, bool | None, bool | None]:
    try:
        return (yield)
    finally:
        if item.path.stem.endswith("_ui"):
            # Fixture teardown alone is too early: pytest still owns funcargs.
            # Once the protocol returns those references are released. Collect
            # on this UI thread so a later worker cannot finalize old Tk vars
            # against a destroyed interpreter while root.update() drives tests.
            gc.collect()
