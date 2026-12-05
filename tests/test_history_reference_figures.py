"""The figures to keep, on tiny hand-made histories with known answers, and the readers
of prototype folders and product builds."""

import json
import math
from collections.abc import Sequence
from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
from history_ground import synthetic_ground, write_planet
from numpy.typing import NDArray

from benchmarks.history_reference import figures, product_history, prototype_history
from benchmarks.history_reference.history_view import Century, HistoryView
from map_maker.history.adapters.build_files import BuildWriter
from map_maker.history.adapters.scenario_files import encode_scenario
from map_maker.history.domain.ids import cell_of, generated
from map_maker.history.domain.record import EntityKind, Event, EventKind, Place
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import Century as BuildCentury
from map_maker.history.domain.state import Column, Snapshot
from map_maker.history.pipeline import faith, relations, town_records, towns, unions
from map_maker.history.pipeline import people as hpeople

RADIUS_KM = 6000.0
Town = tuple[int, float, bool, bool, int]  # place, people, capital, plundered, kingdom
Kingdom = tuple[float, int, int, int]  # people, crown, creed, league


def century(
    year: int,
    towns: Sequence[Town] = (),
    kingdoms: Sequence[Kingdom] = (),
    *,
    people: float = 1.0,
    raids: int = 0,
    unions: tuple[int, int] = (0, 0),
    provinces: tuple[int, int] = (0, 0),
) -> Century:
    return Century(
        year=year,
        town_place=np.array([t[0] for t in towns], dtype=np.int64),
        town_people=np.array([t[1] for t in towns], dtype=np.float64),
        town_capital=np.array([t[2] for t in towns], dtype=bool),
        town_plundered=np.array([t[3] for t in towns], dtype=bool),
        town_kingdom=np.array([t[4] for t in towns], dtype=np.int64),
        kingdom_people=np.array([k[0] for k in kingdoms], dtype=np.float64),
        kingdom_crown=np.array([k[1] for k in kingdoms], dtype=np.int64),
        kingdom_creed=np.array([k[2] for k in kingdoms], dtype=np.int64),
        kingdom_league=np.array([k[3] for k in kingdoms], dtype=np.int64),
        people=people,
        raids=raids,
        unions_standing=unions[0],
        unions_broken=unions[1],
        provinces_risen=provinces[0],
        provinces_freed=provinces[1],
    )


def history(centuries: Sequence[Century], km: Sequence[float] | None = None) -> HistoryView:
    """Places on the equator, ``km`` apart along it (1,000 km apart by default)."""
    count = 1 + max((int(c.town_place.max()) for c in centuries if len(c.town_place)), default=0)
    along = np.array(km if km is not None else [1000.0 * i for i in range(count)])
    angle = along / RADIUS_KM
    xyz = RADIUS_KM * np.stack((np.cos(angle), np.sin(angle), np.zeros_like(angle)), axis=1)
    return HistoryView(radius_km=RADIUS_KM, place_xyz_km=xyz, centuries=tuple(centuries))


def alone(count: int, people: float = 1e6) -> list[Kingdom]:
    """Kingdoms of the old ways, each its own crown, in no league."""
    return [(people, i, 0, -1) for i in range(count)]


def test_plundered_counts_towns_that_reached_ten_thousand_from_five_thousand() -> None:
    start = century(100, [(0, 12000, False, False, -1), (1, 6000, False, False, -1),
                          (2, 4000, False, False, -1), (3, 8000, False, False, -1)])
    end = century(200, [(0, 12000, False, True, -1), (1, 11000, False, False, -1),
                        (2, 10000, False, True, -1), (3, 9000, False, True, -1)])
    assert figures.plundered(history([start, end])) == (50.0,)


def test_only_the_last_thousand_years_count() -> None:
    # Place 0 reached 20,000 only before the window; place 1 stood at 11,000 throughout.
    years = [century(100 * (i + 1), [(0, 20000 if i == 0 else 6000, False, i == 11, -1),
                                     (1, 11000, False, i == 11, -1)]) for i in range(12)]
    assert figures.plundered(history(years)) == (10.0,)


def test_plunder_cost_against_the_growth_of_the_time() -> None:
    sizes = {"plundered": (10000, 8000, 6000, 5000), "steady": (10000,) * 4,
             "capital": (10000, 1000, 1000, 1000)}
    years: list[Century] = []
    for j in range(4):
        towns: list[Town] = []
        for kind, places in (("plundered", range(5)), ("steady", range(5, 11)),
                             ("capital", range(11, 16))):
            towns += [(p, sizes[kind][j], kind == "capital", kind != "steady" and j == 1, -1)
                      for p in places]
        years.append(century(100 * (j + 1), towns))
    assert figures.plunder_cost(history(years)) == pytest.approx((0.8, 0.6, 0.5))


def test_too_few_plundered_towns_give_no_cost() -> None:
    years = [century(100 * (j + 1), [(0, 10000, False, j == 1, -1)]) for j in range(4)]
    assert all(math.isnan(v) for v in figures.plunder_cost(history(years)))


def test_large_state_is_a_crown_of_ten_million() -> None:
    kingdoms: list[Kingdom] = [(6e6, 0, 0, -1), (5e6, 0, 0, -1), (2e6, 2, 0, -1)]
    under = (1, 0, 2, -1, 2)
    start = century(100, [(p, 6000, p == 1, False, k) for p, k in enumerate(under)], kingdoms)
    end = century(200, [(p, 11000, p == 1, p in (0, 2), k) for p, k in enumerate(under)],
                  kingdoms)
    view = history([start, end])
    assert figures.under_large_state(view) == (40.0,)
    assert figures.plundered_by_state(view) == pytest.approx((50.0, 100 / 3))


def test_left_large_state_counts_towns_that_were_no_capital() -> None:
    kingdoms: list[Kingdom] = [(12e6, 0, 0, -1), (3e6, 1, 0, -1)]
    start = century(100, [(0, 6000, False, False, 0), (1, 6000, True, False, 0),
                          (2, 6000, False, False, 0), (3, 12000, False, False, 0)], kingdoms)
    end = century(200, [(0, 11000, False, False, 1), (1, 11000, False, False, 1),
                        (2, 11000, False, False, 0), (3, 4000, False, False, 1)], kingdoms)
    assert figures.left_large_state(history([start, end])) == (50.0,)


def test_capitals_that_lose_the_court() -> None:
    start = century(100, [(0, 12000, True, False, -1), (1, 12000, True, False, -1),
                          (2, 4000, True, False, -1)])
    end = century(200, [(0, 12000, True, False, -1), (1, 12000, False, False, -1),
                        (2, 12000, False, False, -1)])
    assert figures.capitals_lose_court(history([start, end])) == (50.0,)


def test_large_kingdoms_grow_and_lose() -> None:
    start_people = (20e6, 20e6, 20e6, 20e6, 5e6, 20e6, 20e6)
    end_people = (25e6, 6e6, 20e6, 10e6, 1e6, 30e6)
    moves = ((0, 0), (1, 1), (2, 2), (3, -1), (4, 3), (5, 4), (6, 5))  # kingdom then, now
    start = century(100, [(p, 6000, False, False, a) for p, (a, _) in enumerate(moves)],
                    [(v, i, 0, -1) for i, v in enumerate(start_people)])
    end = century(200, [(p, 11000, False, False, b) for p, (_, b) in enumerate(moves)],
                  [(v, i, 0, -1) for i, v in enumerate(end_people)])
    view = history([start, end])
    assert figures.large_kingdoms_grew(view) == (40.0,)
    assert figures.large_kingdoms_lost_half(view) == (20.0,)


def test_unions_that_break_up() -> None:
    view = history([century(100, unions=(3, 1)), century(200, unions=(2, 2)), century(300)])
    assert figures.unions_break_up(view) == (37.5,)
    assert math.isnan(figures.unions_break_up(history([century(100)]))[0])


def test_rule_changes_faith_among_towns_under_a_faith() -> None:
    start = century(100, [(p, 6000, False, False, k) for p, k in enumerate((0, 1, 2, -1, 3))],
                    [(1e6, 0, 1, -1), (1e6, 1, 1, -1), (1e6, 2, 1, -1), (1e6, 3, 2, -1)])
    end = century(200, [(p, 11000, False, False, k) for p, k in enumerate((0, 1, 2, -1, 3))],
                  [(1e6, 0, 2, -1), (1e6, 1, 1, -1), (1e6, 2, 0, -1), (1e6, 3, 2, -1)])
    assert figures.rule_changes_faith(history([start, end])) == pytest.approx((100 / 3,))


def test_towns_near_a_frontier_of_faith() -> None:
    km = (0, 50, 250, 1000, 1950, 2000, 100, 980)
    faiths: list[Kingdom] = [(1e6, 0, 1, -1), (1e6, 1, 2, -1), (1e6, 2, 0, -1)]
    under = (0, 0, 1, 0, 0, 1, 2, 1)  # place 6 keeps the old ways
    start = century(100, [(p, 4000 if p == 7 else 11000, False, False, k)
                          for p, k in enumerate(under)], faiths)
    end = century(200, [(p, 11000, False, False, k) for p, k in enumerate(under)], faiths)
    assert figures.near_faith_frontier(history([start, end], km)) == pytest.approx((500 / 6,))


def test_counts_of_the_last_centuries() -> None:
    years = [century(100 * i, raids=i, provinces=(i, i // 2)) for i in range(1, 10)]
    years += [century(1000, kingdoms=alone(2), raids=10, provinces=(10, 5)),
              century(1100, kingdoms=alone(6), raids=11, provinces=(11, 5)),
              century(1200, kingdoms=alone(4), raids=12, provinces=(12, 6))]
    view = history(years)
    assert figures.kingdoms_late(view) == (4.0,)  # the last three ends of centuries
    assert figures.raids(view) == (7.5,)
    assert figures.provinces(view) == (7.5, 3.5)


def test_leagues_and_their_share_of_people() -> None:
    kingdoms: list[Kingdom] = [(4e6, 0, 0, 0), (3e6, 1, 0, 0), (2e6, 2, 0, 1), (1e6, 3, 0, -1),
                               (0.0, 4, 0, 2)]
    view = history([century(100, kingdoms=kingdoms, people=20e6)])
    assert figures.leagues(view) == (2.0, 45.0)
    count, share = figures.leagues(history([century(100, kingdoms=kingdoms, people=0.0)]))
    assert count == 2.0 and math.isnan(share)  # a world without people


def test_leagues_are_a_mean_of_the_last_three_centuries() -> None:
    one: list[Kingdom] = [(4e6, 0, 0, 0), (1e6, 1, 0, -1)]  # one league, 40 %
    two: list[Kingdom] = [(2e6, 0, 0, 0), (2e6, 1, 0, 1), (1e6, 2, 0, 2)]  # three, 50 %
    years = [century(100, kingdoms=alone(9), people=10e6),  # before the last three
             century(200, kingdoms=one, people=10e6),
             century(300, kingdoms=two, people=10e6),
             century(400, kingdoms=alone(2), people=10e6)]  # none, 0 %
    assert figures.leagues(history(years)) == pytest.approx((4 / 3, 30.0))


def test_distance_in_errors_of_the_references() -> None:
    figure = figures.Figure("x", figures.plundered, (1, 1), None,
                            ((1.0, 10.0), (2.0, 20.0), (3.0, 30.0)), (0.75, 3.0))
    assert figure.mean() == pytest.approx((2.0, 20.0))
    assert figure.error() == pytest.approx((0.75 * math.sqrt(4 / 3), 3.0 * math.sqrt(4 / 3)))
    assert figure.distance((4.0, 20.0)) == pytest.approx((2 / (0.75 * math.sqrt(4 / 3)), 0.0))
    assert math.isnan(figure.distance((math.nan, 20.0))[0])  # a value that cannot be measured


@pytest.mark.parametrize(("errors", "mark"), [
    (0.4, "  2.2 (+0.4)"), (-1.9, "  0.9 (-1.9)"), (3.1, "  3.8 (+3.1)"), (-5.0, "  -0.9 (-5.0)")])
def test_a_value_prints_its_distance_and_fails_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    errors: float, mark: str,
) -> None:
    error = 0.5 * figures.ERROR_FACTOR
    value = 2.0 + errors * error

    def measure(view: HistoryView) -> tuple[float, float]:
        return value, math.nan

    def read(folder: Path, planet: Path) -> HistoryView:
        return history([century(100)])

    figure = figures.Figure("Test figure", measure, (1, 1), None,
                            ((1.5, 1.0), (2.0, 1.0), (2.5, 1.0)), (0.5, 0.5))
    monkeypatch.setattr(figures, "FIGURES", (figure,))
    monkeypatch.setattr(figures, "read", read)
    out = tmp_path / "figures.json"
    assert figures.main([str(tmp_path / "h"), "--json", str(out)]) == 0
    printed = capsys.readouterr().out.splitlines()
    line = next(row for row in printed if row.startswith("Test"))
    assert line.rstrip().endswith(f"{mark}; n/a")
    assert len(printed) == 2  # the head and the figure: no verdict
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["figures"][0]["mean"] == [2.0, 1.0]
    assert report["figures"][0]["error"] == [pytest.approx(error)] * 2
    result = report["histories"]["h"]
    assert result.keys() == {"figures"}
    assert result["figures"]["measure"].keys() == {"values", "distance"}
    assert result["figures"]["measure"]["distance"] == [pytest.approx(errors), None]


def test_every_figure_has_three_references_and_spreads_of_its_width() -> None:
    assert len(figures.FIGURES) == 15
    for figure in figures.FIGURES:
        assert all(len(r) == len(figure.digits) for r in figure.reference)
        assert len(figure.spread) == len(figure.digits) and min(figure.spread) > 0
        assert figure.earth is None or len(figure.earth) == len(figure.digits)


def test_the_references_lie_within_their_own_errors() -> None:
    for figure in figures.FIGURES:
        for reference in figure.reference:
            assert max(map(abs, figure.distance(reference))) < 2


def _archive(path: Path, **arrays: NDArray[Any]) -> None:
    np.savez(path, allow_pickle=False, **cast(dict[str, Any], arrays))


def test_prototype_folder_reads_into_a_view(tmp_path: Path) -> None:
    planet = tmp_path / "planet"
    planet.mkdir()
    (planet / "manifest.json").write_text(json.dumps({"world_frame": {"radius_km": 6000.0}}))
    unit = np.zeros((10, 3))
    unit[:, 2] = 1.0
    unit[7] = (1.0, 0.0, 0.0)
    _archive(planet / "planet.npz", xyz=unit)
    folder = tmp_path / "towns-test"
    folder.mkdir()
    counts = {"raids": 2, "unions": {"unions": 1, "broke_up": 0}, "risings": [1, 1]}
    (folder / "log.json").write_text(json.dumps({"100": counts, "200": {**counts, "unions": None,
                                                                       "risings": None}}))
    for year, seats in ((100, [7, 3]), (200, [3, 7, 9])):
        n = len(seats)
        _archive(folder / f"towns-{year:04d}.npz", seats=np.array(seats),
                 size=np.full(n, 6000, dtype=np.float32), seat=np.array([1] + [0] * (n - 1),
                                                                       dtype=np.int8),
                 flags=np.array([1] + [0] * (n - 1), dtype=np.uint8),
                 plundered=np.array([False] * (n - 1) + [True]),
                 kingdom=np.array([0] * (n - 1) + [-1], dtype=np.int32))
        step: dict[str, NDArray[Any]] = {"power": np.array([5e6, 1e6]),
                                         "crown": np.array([0, 0]), "total": np.array(1e7)}
        if year == 100:
            step["league"] = np.array([3, -1], dtype=np.int32)
        _archive(folder / f"step-{year:04d}.npz", **step)
        _archive(folder / f"faith-{year:04d}.npz", creed=np.array([1, 2], dtype=np.int8))
    view = prototype_history.read(folder, planet)
    first, second = view.centuries
    assert view.radius_km == 6000.0
    assert first.town_place.tolist() == [1, 0]  # places in order of node: 3, 7, 9
    assert view.place_xyz_km[1].tolist() == [6000.0, 0.0, 0.0]
    assert first.town_capital.tolist() == [True, False]
    assert first.town_plundered.tolist() == [True, True]  # sacked; plundered
    assert first.town_kingdom.tolist() == [0, -1]
    assert first.kingdom_creed.tolist() == [1, 2]
    assert first.kingdom_league.tolist() == [3, -1]
    assert second.kingdom_league.tolist() == [-1, -1]
    assert (first.people, first.raids, first.unions_standing, first.provinces_freed) == (
        1e7, 2, 1, 1)
    assert (second.unions_standing, second.provinces_risen) == (0, 0)
    (folder / "faith-0200.npz").unlink()
    with pytest.raises(FileNotFoundError):
        prototype_history.read(folder, planet)


def _build_century(year: int, columns: dict[Column[Any], NDArray[Any]],
                   events: Sequence[Event] = ()) -> BuildCentury:
    return BuildCentury(Snapshot.of(year, columns), (), tuple(events), (), {})


def _event(kind: EventKind, number: int, *roles: str) -> Event:
    """An event of the century 100 whose participants are kingdoms ``number`` and up."""
    cell = cell_of(10.0, 20.0)
    who = [(generated(EntityKind.KINGDOM, 100, cell, number + n), role)
           for n, role in enumerate(roles)]
    return town_records.event(kind, 100, Place(10.0, 20.0, cell), who)


def test_a_history_build_reads_into_a_view(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ground = synthetic_ground(300)
    planet = write_planet(tmp_path / "planet", ground)
    planet_sha256 = json.loads((planet / "manifest.json").read_bytes())["build_sha256"]
    people = np.zeros(ground.size)
    people[:4] = (1e6, 2e6, 3e6, 4e6)
    first = _build_century(100, {
        towns.NODE: np.array([7, 3]), towns.SIZE: np.array([6000.0, 6000.0]),
        towns.SEAT: np.array([1, 0], np.int8), towns.FLAGS: np.array([towns.SACKED, 0], np.uint8),
        towns.PLUNDERED: np.array([False, True]), towns.KINGDOM_OF: np.array([0, -1], np.int32),
        relations.POWER: np.array([5e6, 1e6]), relations.CROWN: np.array([0, 0]),
        relations.LEAGUE: np.array([1, 1]), hpeople.PEOPLE: people,
        unions.UNION_PLACE: np.array([7]), unions.UNION_SINCE: np.array([100], np.int32),
        unions.UNION_KINGDOM: np.array([0]),
    }, [_event(EventKind.RAID, 0, "raider"), _event(EventKind.RAID, 10, "raider"),
        _event(EventKind.RAID_TURNED_BACK, 20, "raider"),
        _event(EventKind.UNION_BROKE, 30, "kingdom"),
        _event(EventKind.PROVINCE_ROSE, 40, "crown"),
        _event(EventKind.PROVINCE_ROSE, 50, "crown", "kingdom")])
    second = _build_century(200, {
        towns.NODE: np.array([3, 7, 9]), towns.SIZE: np.array([6000.0, 7000.0, 8000.0]),
        towns.SEAT: np.array([0, 2, 0], np.int8), towns.FLAGS: np.zeros(3, np.uint8),
        towns.PLUNDERED: np.zeros(3, bool), towns.KINGDOM_OF: np.array([1, 0, 0], np.int32),
        relations.POWER: np.array([5e6, 1e6]), relations.CROWN: np.array([0, 0]),
        relations.LEAGUE: np.array([-1, -1]), faith.CREED: np.array([1, 2], np.int16),
        hpeople.PEOPLE: people,
    })
    writer = BuildWriter(tmp_path / "made.history", planet_sha256=planet_sha256, seed=1,
                         resolved=encode_scenario(Scenario("../planet")), parent=None,
                         runtime={})
    writer.write_century(first)
    writer.write_century(second)
    build = writer.publish(lambda: None)

    view = product_history.read(build)
    assert view.radius_km == 6000.0
    np.testing.assert_allclose(view.place_xyz_km[1], 6000.0 * ground.mesh.xyz[7])  # unit vectors
    one, two = view.centuries
    assert (one.year, two.year) == (100, 200)
    assert one.town_place.tolist() == [1, 0] and two.town_place.tolist() == [0, 1, 2]
    assert one.town_capital.tolist() == [True, False]
    assert two.town_capital.tolist() == [False, True, False]
    assert one.town_plundered.tolist() == [True, True]  # sacked; plundered
    assert one.town_kingdom.tolist() == [0, -1] and two.town_kingdom.tolist() == [1, 0, 0]
    assert one.kingdom_people.tolist() == [5e6, 1e6] and one.kingdom_crown.tolist() == [0, 0]
    assert one.kingdom_creed.tolist() == [0, 0] and two.kingdom_creed.tolist() == [1, 2]
    assert one.kingdom_league.tolist() == [1, 1] and two.kingdom_league.tolist() == [-1, -1]
    assert one.people == 1e7
    assert (one.raids, one.unions_standing, one.unions_broken) == (3, 1, 1)
    assert (one.provinces_risen, one.provinces_freed) == (2, 1)
    assert (two.raids, two.unions_standing, two.provinces_risen) == (0, 0, 0)
    assert figures.read(build, tmp_path / "no planet").centuries[1].town_people.tolist() == [
        6000.0, 7000.0, 8000.0]
    capsys.readouterr()
    assert figures.main([str(build)]) == 0  # two centuries: most values cannot be measured
    assert "n/a" in capsys.readouterr().out

    other = BuildWriter(tmp_path / "other.history", planet_sha256="c" * 64, seed=1,
                        resolved=encode_scenario(Scenario("../planet")), parent=None,
                        runtime={})
    other.write_century(first)
    with pytest.raises(ValueError, match="not the planet build"):
        product_history.read(other.publish(lambda: None))
