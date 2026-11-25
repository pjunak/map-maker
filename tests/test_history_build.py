"""History builds: the ground, the century loop, continuing and verifying (LW-A3); a
scenario built with the real step, and the command that builds one (LW-B9c)."""

import json
from hashlib import sha256
from math import asin, atan2, degrees
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from history_ground import synthetic_ground, write_planet
from jsonschema import Draft202012Validator
from numpy.typing import NDArray

from map_maker.cli import main
from map_maker.history.adapters.build_files import (
    CENTURY_FILES,
    MANIFEST,
    BuildFileError,
    HistoryBuild,
    Parent,
    read_build,
    read_century,
    read_resolved,
    read_snapshot,
    verify_build,
)
from map_maker.history.adapters.build_files import SCENARIO as RESOLVED
from map_maker.history.adapters.ground import read_ground
from map_maker.history.adapters.record_files import encode_rows
from map_maker.history.adapters.scenario_files import (
    encode_scenario,
    read_scenario,
    rebased,
    scenario_from_bytes,
)
from map_maker.history.application.build import (
    Step,
    build_history,
    continue_from,
    continue_history,
    resolved_scenario,
    run,
)
from map_maker.history.application.pages import write_build_pages
from map_maker.history.application.scenario import new_scenario
from map_maker.history.domain import chance
from map_maker.history.domain.ground import Climate, Ground, GroundMesh, Water
from map_maker.history.domain.ids import cell_of, generated
from map_maker.history.domain.placement import place
from map_maker.history.domain.record import (
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Origin,
    Participant,
    Place,
    Predicate,
)
from map_maker.history.domain.scenario import SCHEMA as SCENARIO_SCHEMA
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import (
    KINGDOM,
    PLACE,
    ROAD,
    TOWN,
    Century,
    Column,
    Snapshot,
)
from map_maker.history.pipeline import faith
from map_maker.history.pipeline import step as steps
from map_maker.history.pipeline.world import World
from map_maker.terrain.adapters.build_identity import canonical_json, file_sha256
from map_maker.terrain.pipeline.control import CancellationToken, GenerationCancelled
from map_maker.terrain.pipeline.planet_mesh import build_mesh

ROOT = Path(__file__).resolve().parents[1]
SCHEMA: dict[str, Any] = json.loads(
    (ROOT / "schemas/history/build-v2.schema.json").read_text(encoding="utf-8")
)
RADIUS_M = 6_000_000.0
SEED = 20261119
SCENARIO = b'{"schema": "toy"}\n'

# A toy step: a few arrays of every kind of table, changed by hash draws.
GROWTH = chance.salt("test.history.toy.growth")
HEARTS = chance.salt("test.history.toy.hearts")
PEOPLE = Column(PLACE, "people", np.dtype(np.float32))
FEWEST = Column(PLACE, "fewest", np.dtype(np.float32))
RULED = Column(PLACE, "kingdom", np.dtype(np.int32))
HEART = Column(KINGDOM, "heart", np.dtype(np.int64))
RELATION = Column(KINGDOM, "relation", np.dtype(np.int8), ndim=2)
TOWN_NODE = Column(TOWN, "node", np.dtype(np.int64))
TOWN_FOUNDED = Column(TOWN, "founded", np.dtype(np.int32))
TOWN_SIZE = Column(TOWN, "size", np.dtype(np.float64))
LINK_START = Column(ROAD, "start", np.dtype(np.int64))
PATH_NODE = Column("road_path", "node", np.dtype(np.int64))
UNION_LAND = Column("union", "land", np.dtype(np.bool_), ndim=2)


def small_ground(nodes: int = 300, planet: str = "a" * 64) -> Ground:
    mesh = build_mesh(nodes, RADIUS_M, seed=3)
    z = mesh.xyz[:, 2]
    f32 = np.float32

    def field(values: NDArray[Any]) -> NDArray[np.float32]:
        return values.astype(f32)

    return Ground(
        planet_sha256=planet,
        mesh=GroundMesh(RADIUS_M, mesh.xyz, mesh.triangles, mesh.ptr, mesh.nbr, mesh.length_m,
                        mesh.area_m2),
        land=z > -0.2,
        elevation_m=field(1000 * (z + 0.2)),
        coast_distance_m=field(np.abs(z + 0.2) * RADIUS_M),
        water=Water(np.full(nodes, -1, np.int32), np.where(z > 0.9, 0, -1).astype(np.int32),
                    np.array([True]), field(np.maximum(z, 0) * 50)),
        climate=Climate(field(25 - 30 * z**2), field(30 - 25 * z**2), field(800 + 400 * z),
                        field(500 + 200 * z), field(900 - 300 * z**2),
                        np.where(z > 0.8, 5, 2).astype(np.int8), field(np.where(z > 0.95, 100, 0))),
        basin_depth_m=None,
        flood_basalt=None,
    )


def position(ground: Ground, node: int) -> Place:
    x, y, z = (float(v) for v in ground.mesh.xyz[node])
    lon, lat = degrees(atan2(y, x)), degrees(asin(max(-1.0, min(1.0, z))))
    return Place(lon, lat, cell_of(lon, lat))


def grow(people: NDArray[np.float64], ground: Ground, year: int) -> NDArray[np.float64]:
    """People after a century, worked out in float64; the snapshot keeps them as float32."""
    draws = np.array([chance.uniform(n, year, GROWTH, SEED) for n in range(ground.size)])
    return people * (0.8 + 0.5 * draws)


def toy_step(previous: Snapshot, ground: Ground, scenario: bytes, year: int) -> Century:
    assert scenario.startswith(b"{")
    land = ground.land
    if previous.has(PEOPLE):
        assert not previous[PEOPLE].flags.writeable
        people, fewest = previous[PEOPLE].astype(np.float64), previous[FEWEST]
    else:
        people = np.where(land, 10.0, 0.0)
        fewest = people.astype(np.float32)
    people_now = grow(people, ground, year).astype(np.float32)

    count = 1 + (year // 100) % 4
    order = sorted(np.flatnonzero(land).tolist(),
                   key=lambda n: chance.uniform(n, year, HEARTS, SEED))
    hearts = np.array(sorted(order[:count]), dtype=np.int64)
    nearest = np.argmax(ground.mesh.xyz @ ground.mesh.xyz[hearts].T, axis=1)
    ruled = np.where(land, nearest, -1).astype(np.int32)

    before = dict(zip(
        previous[TOWN_NODE].tolist() if previous.has(TOWN_NODE) else [],
        previous[TOWN_FOUNDED].tolist() if previous.has(TOWN_FOUNDED) else [], strict=True,
    ))
    nodes = np.flatnonzero(people_now > 12.0)
    founded: list[int] = []
    entities: list[Entity] = []
    events: list[Event] = []
    facts: list[Fact] = []
    for node in nodes.tolist():
        if node in before:
            founded.append(before[node])
            continue
        where = position(ground, node)
        assert where.cell is not None
        founding = generated("event", year, where.cell)
        date = place(founding, year, SEED)
        town = generated("town", date.year, where.cell)
        flood = generated("event", year, where.cell, 1)
        flooded = place(flood, year, SEED, causes=(date,))
        founded.append(date.year)
        entities.append(Entity(town, EntityKind.TOWN, date, where, Origin.GENERATED, 0.1, 0.0,
                               {"site": "ford"}, ()))
        events.append(Event(founding, EventKind.FOUNDED, date, None, Place(at=town),
                            (Participant(town, "town"),), (), None, (), Origin.GENERATED,
                            0.1, 0.0))
        events.append(Event(flood, EventKind.FLOOD, flooded, None, Place(at=town),
                            (Participant(town, "target"),), (founding,), None, (),
                            Origin.GENERATED, 0.2, 0.0))
        facts.append(Fact(FactOp.SET, town, Predicate.STATE, None, "standing", date, founding,
                          Origin.GENERATED, 0.0, 0.0))

    starts = np.arange(0, 3 * max(len(nodes) - 1, 0), 3, dtype=np.int64)
    path = np.repeat(nodes[:-1], 3) if len(nodes) > 1 else np.zeros(0, np.int64)
    unions = (year // 200) % 3
    snapshot = Snapshot.of(year, {
        PEOPLE: people_now,
        FEWEST: np.minimum(fewest, people_now),
        RULED: ruled,
        HEART: hearts,
        RELATION: ((hearts[:, None] + hearts[None, :]) % 3).astype(np.int8),
        TOWN_NODE: nodes.astype(np.int64),
        TOWN_FOUNDED: np.array(founded, dtype=np.int32),
        TOWN_SIZE: people_now[nodes].astype(np.float64) * 100,
        LINK_START: starts,
        PATH_NODE: path.astype(np.int64),
        UNION_LAND: np.stack([ruled == k for k in range(unions)]) if unions
        else np.zeros((0, ground.size), bool),
    })
    return Century(snapshot, tuple(entities), tuple(events), tuple(facts), {"test.toy": "toy@1"})


def hashes(build: HistoryBuild) -> dict[str, str]:
    files = {f"{c.year}/{name}": f.sha256 for c in build.centuries for name, f in c.files.items()}
    return files | {"scenario": build.scenario.sha256}


def disk_hashes(path: Path) -> dict[str, str]:
    return {
        file.relative_to(path).as_posix(): file_sha256(file)
        for file in sorted(path.rglob("*")) if file.is_file() and file.name != MANIFEST
    }


@pytest.fixture(scope="module")
def ground() -> Ground:
    return small_ground()


@pytest.fixture(scope="module")
def whole(ground: Ground, tmp_path_factory: pytest.TempPathFactory) -> Path:
    destination = tmp_path_factory.mktemp("builds") / "whole.history"
    return run(ground, SCENARIO, toy_step, 100, 1000, resolved=SCENARIO, seed=SEED,
               destination=destination)


# The gate


def test_a_continued_build_has_the_hashes_of_one_run_whole(
    ground: Ground, whole: Path, tmp_path: Path
) -> None:
    short = run(ground, SCENARIO, toy_step, 100, 400, resolved=SCENARIO, seed=SEED,
                destination=tmp_path / "short.history")
    continued = continue_from(short, 400, ground, SCENARIO, toy_step, 1000, resolved=SCENARIO,
                              seed=SEED, destination=tmp_path / "continued.history")
    whole_build, short_build = read_build(whole), read_build(short)
    continued_build = read_build(continued)
    assert [c.year for c in continued_build.centuries] == list(range(100, 1001, 100))
    assert hashes(continued_build) == hashes(whole_build)
    assert disk_hashes(continued) == disk_hashes(whole)
    assert continued_build.parent == Parent(short_build.build_sha256, 400)
    assert whole_build.parent is None
    verify_build(continued_build)
    # The step's rows and arrays really change from century to century.
    assert len({c.files["state.npz"].sha256 for c in whole_build.centuries}) == 10
    assert len({c.files["roads.npz"].sha256 for c in whole_build.centuries}) > 1
    assert sum(len(read_century(whole_build, c.year).events) for c in whole_build.centuries) > 0


def test_the_gate_catches_state_passed_on_in_other_types(ground: Ground, tmp_path: Path) -> None:
    """A step handed last century's people in float64, as computed, instead of the
    float32 the snapshot stores, makes a continued build differ from a whole one."""

    def unstored() -> Step[bytes]:
        computed: dict[int, NDArray[np.float64]] = {}

        def step(previous: Snapshot, ground: Ground, scenario: bytes, year: int) -> Century:
            people = computed.get(previous.year)
            if people is None:
                people = (previous[PEOPLE].astype(np.float64) if previous.has(PEOPLE)
                          else np.where(ground.land, 10.0, 0.0))
            computed[year] = grow(people, ground, year)
            snapshot = Snapshot.of(year, {PEOPLE: computed[year].astype(np.float32)})
            return Century(snapshot, (), (), (), {"test.toy": "toy@1"})

        return step

    def state_hashes(path: Path) -> list[str]:
        return [c.files["state.npz"].sha256 for c in read_build(path).centuries]

    whole = run(ground, SCENARIO, unstored(), 100, 600, resolved=SCENARIO, seed=SEED,
                destination=tmp_path / "whole.history")
    short = run(ground, SCENARIO, unstored(), 100, 300, resolved=SCENARIO, seed=SEED,
                destination=tmp_path / "short.history")
    continued = continue_from(short, 300, ground, SCENARIO, unstored(), 600, resolved=SCENARIO,
                              seed=SEED, destination=tmp_path / "continued.history")
    taken, stepped = state_hashes(continued)[:3], state_hashes(continued)[3:]
    assert taken == state_hashes(whole)[:3]
    assert all(a != b for a, b in zip(stepped, state_hashes(whole)[3:], strict=True))


def test_continuing_from_inside_a_longer_build_changes_nothing(
    ground: Ground, whole: Path, tmp_path: Path
) -> None:
    continued = continue_from(whole, 600, ground, SCENARIO, toy_step, 1000, resolved=SCENARIO,
                              seed=SEED, destination=tmp_path / "again.history")
    assert hashes(read_build(continued)) == hashes(read_build(whole))


def test_a_changed_scenario_keeps_the_centuries_taken_from_the_parent(
    ground: Ground, whole: Path, tmp_path: Path
) -> None:
    edited = SCENARIO + b"\n"
    continued = read_build(continue_from(
        whole, 500, ground, edited, toy_step, 700, resolved=edited, seed=SEED,
        destination=tmp_path / "edited.history",
    ))
    parent = hashes(read_build(whole))
    child = hashes(continued)
    assert child["scenario"] != parent["scenario"]
    assert read_resolved(continued) == edited
    taken = [key for key in child if key != "scenario" and int(key.split("/")[0]) <= 500]
    assert len(taken) == 5 * len(CENTURY_FILES) and all(
        child[key] == parent[key] for key in taken)
    assert [c.year for c in continued.centuries] == [100, 200, 300, 400, 500, 600, 700]


def test_a_cancelled_run_has_no_manifest(ground: Ground, tmp_path: Path) -> None:
    token = CancellationToken()

    def step(previous: Snapshot, ground: Ground, scenario: bytes, year: int) -> Century:
        if year == 300:
            token.cancel()
        return toy_step(previous, ground, scenario, year)

    destination = tmp_path / "cancelled.history"
    with pytest.raises(GenerationCancelled):
        run(ground, SCENARIO, step, 100, 1000, resolved=SCENARIO, seed=SEED,
            destination=destination, cancellation=token)
    assert not (destination / MANIFEST).exists()
    assert sorted(p.name for p in (destination / "centuries").iterdir()) == ["0100", "0200", "0300"]
    with pytest.raises(BuildFileError, match="no manifest"):
        read_build(destination)


def test_a_failed_step_leaves_no_build(ground: Ground, tmp_path: Path) -> None:
    def step(previous: Snapshot, ground: Ground, scenario: bytes, year: int) -> Century:
        if year == 200:
            raise RuntimeError("rule failed")
        return toy_step(previous, ground, scenario, year)

    destination = tmp_path / "failed.history"
    with pytest.raises(RuntimeError, match="rule failed"):
        run(ground, SCENARIO, step, 100, 300, resolved=SCENARIO, seed=SEED,
            destination=destination)
    assert not (destination / MANIFEST).exists()


def test_a_changed_file_fails_verification(ground: Ground, tmp_path: Path) -> None:
    path = run(ground, SCENARIO, toy_step, 100, 300, resolved=SCENARIO, seed=SEED,
               destination=tmp_path / "changed.history")
    build = read_build(path)
    verify_build(build)
    events = path / "centuries/0200/events.jsonl"
    events.write_bytes(events.read_bytes().replace(b'"importance":0.2', b'"importance":0.3', 1))
    with pytest.raises(BuildFileError, match="missing or changed"):
        verify_build(build)
    with pytest.raises(BuildFileError, match="missing or changed"):
        read_century(build, 200)
    read_century(build, 300)
    state = path / "centuries/0300/state.npz"
    data = state.read_bytes()
    state.write_bytes(data[:100] + bytes([data[100] ^ 1]) + data[101:])
    with pytest.raises(BuildFileError, match="missing or changed"):
        read_snapshot(build, 300)
    with pytest.raises(BuildFileError, match="missing or changed"):
        continue_from(path, 300, ground, SCENARIO, toy_step, 400, resolved=SCENARIO, seed=SEED,
                      destination=tmp_path / "from-changed.history")
    (path / "centuries/0100/facts.jsonl").unlink()
    with pytest.raises(BuildFileError, match="cannot be read"):
        read_century(build, 100)


def test_a_changed_manifest_is_not_a_build(whole: Path, tmp_path: Path) -> None:
    manifest = json.loads((whole / MANIFEST).read_bytes())
    Draft202012Validator(SCHEMA).validate(manifest)  # pyright: ignore[reportUnknownMemberType]
    manifest["seed"] = SEED + 1
    copy = tmp_path / "copy"
    copy.mkdir()
    (copy / MANIFEST).write_bytes(canonical_json(manifest))
    with pytest.raises(BuildFileError, match="build hash"):
        read_build(copy)


def test_the_manifest_records_the_build(ground: Ground, whole: Path) -> None:
    build = read_build(whole)
    manifest = json.loads((whole / MANIFEST).read_bytes())
    assert manifest["planet_sha256"] == ground.planet_sha256
    assert manifest["scenario_sha256"] == sha256(SCENARIO).hexdigest()
    assert manifest["seed"] == SEED
    assert {c.year: dict(c.algorithms) for c in build.centuries} == {
        year: {"test.toy": "toy@1"} for year in range(100, 1001, 100)
    }
    first = read_century(build, 100)
    assert first.snapshot.year == 100 and set(first.snapshot.tables) == {
        "kingdom", "place", "road", "road_path", "town", "union",
    }
    assert first.snapshot.table("union")["land"].shape == (0, ground.size)
    assert read_snapshot(build, 200)[UNION_LAND].shape == (1, ground.size)


def test_the_step_reads_the_snapshot_as_stored(ground: Ground, whole: Path) -> None:
    build = read_build(whole)
    for year in (300, 700):
        stored = read_century(build, year)
        again = toy_step(read_snapshot(build, year - 100), ground, SCENARIO, year)
        assert encode_rows(again.entities) == encode_rows(stored.entities)
        assert encode_rows(again.events) == encode_rows(stored.events)
        assert encode_rows(again.facts) == encode_rows(stored.facts)
        for name, table in again.snapshot.tables.items():
            for column, array in table.columns.items():
                np.testing.assert_array_equal(array, stored.snapshot.tables[name][column])


def test_events_are_placed_in_their_century_after_their_causes(whole: Path) -> None:
    build = read_build(whole)
    for record in build.centuries:
        century = read_century(build, record.year)
        dates = {event.id: event.start for event in century.events}
        for event in century.events:
            assert record.year - 99 <= event.start.year <= record.year
            for cause in event.caused_by:
                assert event.start.year >= dates[cause].year


def test_builds_refuse_what_they_cannot_hold(ground: Ground, whole: Path, tmp_path: Path) -> None:
    with pytest.raises(FileExistsError):
        run(ground, SCENARIO, toy_step, 100, 200, resolved=SCENARIO, seed=SEED,
            destination=whole)
    with pytest.raises(ValueError, match="multiple of 100"):
        run(ground, SCENARIO, toy_step, 150, 200, resolved=SCENARIO, seed=SEED,
            destination=tmp_path / "odd")
    other = small_ground(planet="b" * 64)
    with pytest.raises(ValueError, match="another planet build"):
        continue_from(whole, 400, other, SCENARIO, toy_step, 500, resolved=SCENARIO, seed=SEED,
                      destination=tmp_path / "other")
    with pytest.raises(BuildFileError, match="no century 1100"):
        continue_from(whole, 1100, ground, SCENARIO, toy_step, 1200, resolved=SCENARIO,
                      seed=SEED, destination=tmp_path / "late")

    def wrong_places(previous: Snapshot, ground: Ground, scenario: bytes, year: int) -> Century:
        return Century(Snapshot.of(year, {PEOPLE: np.zeros(5, np.float32)}), (), (), (), {})

    with pytest.raises(ValueError, match="5 rows for 300 mesh nodes"):
        run(ground, SCENARIO, wrong_places, 100, 100, resolved=SCENARIO, seed=SEED,
            destination=tmp_path / "wrong")


# The ground


def test_the_ground_is_read_and_verified_from_a_planet_build(
    ground: Ground, tmp_path: Path
) -> None:
    folder = write_planet(tmp_path / "planet", ground)
    read = read_ground(folder)
    manifest = json.loads((folder / "manifest.json").read_bytes())
    assert read.planet_sha256 == manifest["build_sha256"]
    assert read.size == ground.size and read.mesh.radius_m == RADIUS_M
    np.testing.assert_array_equal(read.mesh.ptr, ground.mesh.ptr)
    np.testing.assert_array_equal(read.mesh.nbr, ground.mesh.nbr)
    np.testing.assert_allclose(read.mesh.area_m2, ground.mesh.area_m2)
    np.testing.assert_array_equal(read.climate.koppen, ground.climate.koppen)
    np.testing.assert_array_equal(read.water.discharge_m3_s, ground.water.discharge_m3_s)
    assert read.elevation_m.dtype == np.float32 and read.water.receiver.dtype == np.int32
    assert read.basin_depth_m is None and read.flood_basalt is None
    assert not read.land.flags.writeable

    data = (folder / "planet.npz").read_bytes()
    (folder / "planet.npz").write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
    with pytest.raises(ValueError, match="missing or changed"):
        read_ground(folder)


def test_a_planet_without_climate_gives_no_ground(ground: Ground, tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no climate"):
        read_ground(write_planet(tmp_path / "dry", ground, climate=False))


def test_the_ground_checks_its_fields(ground: Ground) -> None:
    mesh, water, climate = ground.mesh, ground.water, ground.climate
    wide: Any = ground.elevation_m.astype(np.float64)
    with pytest.raises(ValueError, match="dtype"):
        Ground(ground.planet_sha256, mesh, ground.land, wide, ground.coast_distance_m, water,
               climate, None, None)
    with pytest.raises(ValueError, match="shape"):
        Ground(ground.planet_sha256, mesh, ground.land[:-1], ground.elevation_m,
               ground.coast_distance_m, water, climate, None, None)
    with pytest.raises(ValueError, match="one of 1 lakes"):
        Ground(ground.planet_sha256, mesh, ground.land, ground.elevation_m,
               ground.coast_distance_m, Water(water.receiver, water.lake + 1,
                                              water.lake_endorheic, water.discharge_m3_s),
               climate, None, None)
    with pytest.raises(ValueError, match="SHA-256"):
        Ground("planet", mesh, ground.land, ground.elevation_m, ground.coast_distance_m, water,
               climate, None, None)


# A scenario built with the real step (LW-B9c)

SPAN = {"first": 100, "last": 300}


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A folder with the planet build ``planet`` of the synthetic world, its scenario
    ``synthetic.scenario.json`` (100 to 300) and the build ``built.history`` of it."""
    folder = tmp_path_factory.mktemp("scenario")
    write_planet(folder / "planet", synthetic_ground())
    scenario_file(folder / "synthetic.scenario.json", "planet")
    build_history(folder / "synthetic.scenario.json", folder / "built.history")
    return folder


def test_a_scenario_from_history_new_builds_and_gets_pages(tmp_path: Path) -> None:
    """A scenario that names only its planet has the default people, so its build is
    named and gets pages without edits."""
    planet = write_planet(tmp_path / "planet", synthetic_ground())
    path = new_scenario(planet, tmp_path / "new.scenario.json")
    assert json.loads(path.read_bytes()).keys() == {"schema", "planet"}
    built = build_history(path, tmp_path / "new.history", until=200)
    written = write_build_pages(built)
    towns = sorted((written.folder / "town").glob("*.md"))
    assert written.files > 0 and towns
    assert "| Belongs to |" in "".join(t.read_text(encoding="utf-8") for t in towns)


def scenario_file(path: Path, planet: str, **entries: object) -> Path:
    document = {"schema": SCENARIO_SCHEMA, "planet": planet, "span": SPAN} | entries
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


REFUSED: list[tuple[dict[str, object], str]] = [
    ({"overrides": [{"set": {"WAR_RAID": 0.6},
                     "scope": {"circle": {"lon": 70, "lat": 10, "km": 900}}}]},
     "for the whole world only"),
    ({"overrides": [{"set": {"aggression": 2.0}, "scope": "world"}]}, "LW-H1"),
    ({"overrides": [{"set": {"FAITH": False}, "scope": "world"}]}, "reads once"),
    ({"events": [{"id": "event-the-long-rains", "kind": "flood", "cause": {"kind": "natural"},
                  "start": {"year": 230}, "where": {"lon": 57.0, "lat": 23.0}}]},
     r"event-the-long-rains \(events\[0\]\).*kind flood.*LW-E3"),
    ({"entities": [{"id": "town-silverford", "kind": "town", "born": {"year": 150},
                    "where": {"lon": 1.0, "lat": 2.0}}]},
     r"town-silverford \(entities\[0\]\).*not placed"),
    ({"facts": [{"s": "town-silverford", "p": "state", "v": "standing",
                 "at": {"year": 200}}]}, r"facts\[0\].*not applied"),
    ({"races": [{"id": "race-humans", "peoples": [{"id": "people-a"}, {"id": "people-b"}]}]},
     "2 peoples.*LW-H2"),
    ({"races": [{"id": "race-humans", "traits": {"economy": 1.2},
                 "peoples": [{"id": "people-a"}]}]}, "economy.*LW-H1"),
    ({"races": [{"id": "race-humans",
                 "peoples": [{"id": "people-a", "traits": {"zeal": 0.5}}]}]}, "zeal.*LW-H1"),
    ({"races": [{"id": "race-humans", "habitat": {"strict": True},
                 "peoples": [{"id": "people-a"}]}]}, "habitat.*LW-H1"),
    ({"races": [{"id": "race-humans",
                 "peoples": [{"id": "people-a", "homelands": [{"lon": 1, "lat": 2}]}]}]},
     "homelands.*LW-H2"),
    ({"span": SPAN | {"population": 4e8}}, "LW-B11"),
    ({"span": SPAN | {"age": 300}}, "LW-B11"),
]


@pytest.mark.parametrize(("entries", "match"), REFUSED)
def test_a_build_refuses_what_the_step_does_not_do(
    made: Path, tmp_path: Path, entries: dict[str, object], match: str
) -> None:
    path = scenario_file(tmp_path / "refused.scenario.json", (made / "planet").as_posix(),
                         **entries)
    with pytest.raises(ValueError, match=match):
        build_history(path, tmp_path / "refused.history")
    assert not (tmp_path / "refused.history").exists()


def test_a_build_refuses_a_last_century_outside_the_span(made: Path, tmp_path: Path) -> None:
    path = made / "synthetic.scenario.json"
    with pytest.raises(ValueError, match="multiple of 100"):
        build_history(path, tmp_path / "odd.history", until=250)
    with pytest.raises(ValueError, match="from 100 to 300, not 400"):
        build_history(path, tmp_path / "late.history", until=400)
    with pytest.raises(FileExistsError):
        build_history(path, made / "built.history")
    assert not (tmp_path / "odd.history").exists() and not (tmp_path / "late.history").exists()


def test_the_resolved_scenario_is_written_into_the_build(made: Path) -> None:
    build = read_build(made / "built.history")
    assert [c.year for c in build.centuries] == [100, 200, 300]
    data = read_resolved(build)
    authored = read_scenario(made / "synthetic.scenario.json")
    expected = rebased(resolved_scenario(authored), made / "synthetic.scenario.json",
                       build.path / RESOLVED)
    assert data == encode_scenario(expected)
    resolved = scenario_from_bytes(data)
    assert encode_scenario(resolved) == data  # what is read back is what was written
    assert resolved.planet == "../planet"
    # The planned faiths and the tables of trades are written out in full.
    rules = authored.settings.faith
    assert not authored.faiths
    assert len(resolved.faiths) == rules.faith_count + rules.faith_schisms
    document = json.loads(data)
    assert document["trades"]["classes"] and document["notables"]["per_thousand"]
    assert build.centuries[-1].algorithms[steps.STAGE] == steps.ALGORITHM
    # Every century records the rule that planned the faiths it reads.
    assert all(c.algorithms[faith.PLAN_STAGE] == faith.PLAN_ALGORITHM for c in build.centuries)
    snapshot = read_snapshot(build, 300)
    assert snapshot.table("kingdom").rows > 0 and snapshot.table("town").rows > 0


def test_a_build_from_the_resolved_file_is_the_same(made: Path) -> None:
    again = made / "again.history"
    build_history(made / "built.history" / RESOLVED, again)
    assert disk_hashes(again) == disk_hashes(made / "built.history")
    assert read_build(again).build_sha256 == read_build(made / "built.history").build_sha256


def test_a_continued_build_equals_one_that_ran_through(
    made: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(faith, "PLAN_ALGORITHM", "faiths@0")  # the parent's plan of faiths
    short = build_history(made / "synthetic.scenario.json", made / "short.history", until=200)
    monkeypatch.undo()
    continued = continue_history(short, 200, made / "continued.history")
    assert disk_hashes(continued) == disk_hashes(made / "built.history")
    made_by = read_build(continued)
    assert made_by.parent == Parent(read_build(short).build_sha256, 200)
    # Its new centuries ran on the parent's faiths and record the parent's plan.
    assert [c.algorithms[faith.PLAN_STAGE] for c in made_by.centuries] == ["faiths@0"] * 3
    with pytest.raises(BuildFileError, match="no century 300"):
        continue_history(short, 300, made / "late.history")
    assert not (made / "late.history").exists()


def test_a_cancelled_build_has_no_manifest(made: Path, tmp_path: Path) -> None:
    token = CancellationToken()

    def progress(fraction: float, message: str) -> None:
        if message == "Century 200":
            token.cancel()  # the step of 200 stops between its stages

    destination = tmp_path / "cancelled.history"
    with pytest.raises(GenerationCancelled):
        build_history(made / "synthetic.scenario.json", destination, cancellation=token,
                      progress=progress)
    assert not (destination / MANIFEST).exists()
    assert sorted(p.name for p in (destination / "centuries").iterdir()) == ["0100"]
    early = CancellationToken()
    early.cancel()
    with pytest.raises(GenerationCancelled):
        build_history(made / "synthetic.scenario.json", tmp_path / "early.history",
                      cancellation=early)
    assert not (tmp_path / "early.history").exists()


def test_the_command_builds_reports_and_fails_plainly(
    made: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    scenario = str(made / "synthetic.scenario.json")
    output = tmp_path / "command.history"
    assert main(["history", "build", scenario, "--output", str(output), "--until", "100"]) == 0
    out, err = capsys.readouterr()
    assert out == f"History build complete: {output.absolute()}\n"
    assert err.splitlines() == ["  0% Reading the planet build", "  0% Making the world",
                                "  0% Century 100", "100% Writing the manifest"]
    assert [c.year for c in read_build(output).centuries] == [100]
    assert main(["history", "build", scenario, "--output", str(output)]) == 1
    assert capsys.readouterr().err.startswith(
        "History build failed: History destination already exists")
    assert main(["history", "build", scenario, "--output", str(tmp_path / "odd.history"),
                 "--until", "150"]) == 1
    assert "multiple of 100" in capsys.readouterr().err


def test_ctrl_c_ends_the_command_and_says_the_folder_is_no_build(
    made: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = str(made / "synthetic.scenario.json")
    real = steps.Step.__call__

    def interrupted(self: steps.Step, previous: Snapshot, ground: Ground,
                    scenario: Scenario, year: int) -> Century:
        if year == 200:
            raise KeyboardInterrupt
        return real(self, previous, ground, scenario, year)

    monkeypatch.setattr(steps.Step, "__call__", interrupted)
    output = tmp_path / "stopped.history"
    assert main(["history", "build", scenario, "--output", str(output)]) == 130
    assert capsys.readouterr().err.splitlines()[-1] == (
        f"History build stopped: {output} has no manifest, so it is not a build and may be "
        "deleted.")
    assert output.is_dir() and not (output / MANIFEST).exists()

    def stopped(ground: Ground, scenario: Scenario) -> World:
        raise KeyboardInterrupt

    monkeypatch.setattr(World, "of", stopped)
    early = tmp_path / "early.history"
    assert main(["history", "build", scenario, "--output", str(early)]) == 130
    assert capsys.readouterr().err.splitlines()[-1] == (
        "History build stopped before it wrote anything.")
    assert not early.exists()
