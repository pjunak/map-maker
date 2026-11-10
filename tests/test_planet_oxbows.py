# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Oxbow lakes beside meandering rivers on regional maps (ADR-0127)."""

from __future__ import annotations

import numpy as np
from scipy.ndimage import distance_transform_edt, label

from map_maker.terrain.adapters.planet_natural import (
    RiverLine,
    draw_river_lines,
    meander_bends,
)
from map_maker.terrain.adapters.planet_oxbows import (
    OXBOWS_PER_WAVELENGTH,
    draw_oxbows,
    oxbow_bends,
)

WAVE = 40.0  # meander wavelength, pixels
SHAPE = (700, 4100)


def _count(mask: np.ndarray) -> int:
    parts = np.zeros(mask.shape, dtype=np.int32)
    label(mask, structure=np.ones((3, 3)), output=parts)
    return int(parts.max())


def _distance(mask: np.ndarray) -> np.ndarray:
    return np.asarray(distance_transform_edt(mask), dtype=np.float64)


def _river(start: int = 0, swing: float = 40.0) -> RiverLine:
    """A gently wandering river 4,000 pixels long, drawn from node ``start`` on."""
    t = np.arange(4001.0)
    path = np.stack((t, 350.0 + swing * np.sin(t / 150.0)), axis=1)[start:]
    marks = np.random.default_rng(11).random(len(t))[start:]
    wound, bends = meander_bends(path, np.full(len(path), WAVE), marks)
    return RiverLine(wound, np.arange(len(path), dtype=np.int64), bends)


def test_oxbows_belong_to_the_bend_not_to_where_the_river_is_drawn_from() -> None:
    whole = [bend[0].path for bend in oxbow_bends(_river())]
    part = [bend[0].path for bend in oxbow_bends(_river(600))]
    # A window whose routing starts at node 600 draws the same oxbows a few
    # wavelengths past where its river starts.
    middle = [p for p in part if 600 + 10 * WAVE < p[:, 0].mean() < 4000 - 3 * WAVE]
    assert len(middle) >= 10
    for path in middle:
        assert any(
            len(other) == len(path) and np.abs(other - path).max() < 0.5 for other in whole
        )


def test_oxbows_lie_beside_meandering_rivers_at_earths_density() -> None:
    line = _river()
    widths = np.full(len(line.chain), 4.0)
    rivers = draw_river_lines([line], [], widths, SHAPE)
    room = np.ones(SHAPE, dtype=bool)
    oxbows = draw_oxbows([line], widths, rivers, room) > 0.3
    channel = np.hypot(*np.diff(line.path, axis=0).T).sum() / WAVE
    count = _count(oxbows)
    assert 0.6 < count / (OXBOWS_PER_WAVELENGTH * channel) < 1.4
    # Apart from the river, and on its floodplain within a wavelength and a half.
    clear = _distance(rivers < 0.25)
    assert clear[oxbows].min() >= 1.0
    assert clear[oxbows].max() < 1.5 * WAVE
    # Thinner than the river, as Earth's are.
    assert _distance(oxbows).max() < _distance(rivers > 0.3).max()


def test_oxbows_need_room_water_and_meanders() -> None:
    line = _river()
    widths = np.full(len(line.chain), 4.0)
    rivers = draw_river_lines([line], [], widths, SHAPE)
    room = np.ones(SHAPE, dtype=bool)
    full = draw_oxbows([line], widths, rivers, room) > 0.3
    # None off the floodplain's room (lakes, ice, sea) ...
    assert not draw_oxbows([line], widths, rivers, np.zeros(SHAPE, dtype=bool)).any()
    half = room.copy()
    half[:, : SHAPE[1] // 2] = False
    assert not (draw_oxbows([line], widths, rivers, half) > 0.3)[:, : SHAPE[1] // 2].any()
    # ... fewer where the climate is drier, none where too dry to hold water ...
    some = draw_oxbows([line], widths, rivers, room, np.full(SHAPE, 0.5)) > 0.3
    assert 0 < _count(some) < _count(full)
    assert not draw_oxbows([line], widths, rivers, room, np.zeros(SHAPE)).any()
    # ... and none beside a river that does not meander.
    straight = RiverLine(np.stack((np.arange(4001.0), np.full(4001, 350.0)), axis=1),
                         np.arange(4001, dtype=np.int64))
    assert not oxbow_bends(straight)
