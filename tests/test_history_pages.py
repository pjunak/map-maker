"""Notes and pages of a history build (LW-C2), on a small hand-written record."""

import re
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

import numpy as np
import pytest

from map_maker.cli import main
from map_maker.history.adapters.build_files import BuildWriter
from map_maker.history.adapters.pages import MARKER, PAGES, list_path, page_path
from map_maker.history.adapters.scenario_files import encode_scenario
from map_maker.history.application.pages import write_build_pages
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.names import NameRow
from map_maker.history.domain.record import (
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Participant,
    Place,
    Predicate,
    Value,
)
from map_maker.history.domain.scenario import PeopleEntry, Race, Scenario, TextRow
from map_maker.history.domain.state import Century, Snapshot
from map_maker.history.domain.text import (
    CHANGE,
    EFFECTS,
    ENTITY_SENTENCES,
    EVENT_SENTENCES,
    EVENT_TITLES,
    KIND_PLURALS,
    OBJECT_LABELS,
    PLANNED_EVENT_KINDS,
    PRESENT,
    PRESENT_ABOUT,
    RUNNING_TITLES,
    STATE_WORDS,
    SUBJECT_LABELS,
    Template,
    TextError,
    choose,
    date_words,
    parse_text,
    short_date,
)
from map_maker.history.pipeline.knowledge import KnowledgePlanet, landmasses
from map_maker.history.pipeline.names import Names
from map_maker.history.pipeline.pages import (
    MAX_CHANGES,
    MAX_EFFECTS,
    MAX_LISTED,
    MAX_TIMELINE,
    Book,
    CenturyRows,
    PageError,
    naming,
)
from map_maker.terrain.pipeline.planet_mesh import build_mesh

PEOPLE = Identity("people", "lowlanders")
LINK = re.compile(r"\]\(([^)]+)\)")


@cache
def small_planet() -> KnowledgePlanet:
    """A small planet of land: the pages read its radius and the knowledge formula its
    nodes (the fixtures' snapshots are empty, so their weights are none)."""
    mesh = build_mesh(2_000, 6_000_000.0, seed=3)
    land = np.ones(len(mesh.xyz), dtype=bool)
    return KnowledgePlanet(6000.0, mesh.xyz, land, landmasses(mesh.triangles, land))


def _at(year: int, day: int | None = None, precision: Precision | None = None) -> StandardDate:
    if day is not None:
        return StandardDate(year, day, Precision.DAY)
    return StandardDate(year, None, precision or Precision.CENTURY)


def _place(lon: float, lat: float, at: Identity | None = None, km: float | None = None) -> Place:
    return Place(lon, lat, cell_of(lon, lat), at, km)


@dataclass
class Record:
    """A record written by hand, century by century."""

    centuries: dict[int, tuple[list[Entity], list[Event], list[Fact]]] = field(
        default_factory=lambda: {})
    ids: dict[str, Identity] = field(default_factory=lambda: {})

    def _rows(self, year: int) -> tuple[list[Entity], list[Event], list[Fact]]:
        return self.centuries.setdefault((year + 99) // 100 * 100, ([], [], []))

    def thing(self, name: str, kind: EntityKind, year: int, lon: float, lat: float,
              **attrs: Value) -> Identity:
        identity = generated(kind, (year + 99) // 100 * 100, cell_of(lon, lat))
        self.ids[name] = identity
        self._rows(year)[0].append(Entity(identity, kind, _at(year), _place(lon, lat),
                                          Origin.GENERATED, 0.3, 0.0, attrs, ()))
        return identity

    def event(self, name: str, kind: EventKind, start: StandardDate, where: Place,
              who: tuple[tuple[str, str], ...], *, causes: tuple[str, ...] = (),
              effects: tuple[Effect, ...] = (), lasts: Duration | None = None,
              importance: float = 0.3) -> Identity:
        identity = generated("event", start.year, where.cell or cell_of(0, 0), len(self.ids))
        self.ids[name] = identity
        self._rows(start.year)[1].append(Event(
            identity, kind, start, lasts, where,
            tuple(Participant(self.ids[n], role) for n, role in who),
            tuple(self.ids[c] for c in causes), None, effects, Origin.GENERATED, importance, 0.0))
        return identity

    def fact(self, op: FactOp, s: str, p: Predicate, o: str | None, at: StandardDate,
             by: str, v: Value | None = None) -> None:
        self._rows(at.year)[2].append(Fact(
            op, self.ids[s], p, None if o is None else self.ids[o], v, at, self.ids[by],
            Origin.GENERATED, 0.0, 0.0))


def fixture_record() -> Record:
    """Two kingdoms, three houses, five towns; a client that rises, a court that moves
    twice, a conquest with a sack, a founding and an abandonment, a pestilence."""
    r = Record()
    k = EntityKind
    a, b = (58.0, 25.0), (60.0, 26.0)
    towns = {"t1": (58.1, 25.1, 20), "t2": (60.1, 26.1, 25), "t3": (58.6, 25.4, 140),
             "t4": (59.5, 25.9, 160), "t5": (60.5, 26.4, 250)}
    # The first century.
    r.thing("t1", k.TOWN, 20, *towns["t1"][:2])
    r.thing("t2", k.TOWN, 25, *towns["t2"][:2])
    r.thing("a", k.KINGDOM, 30, *a, began="founded")
    r.thing("b", k.KINGDOM, 45, *b, began="founded")
    r.thing("h1", k.HOUSE, 31, *a)
    r.thing("h3", k.HOUSE, 46, *b)
    r.event("f1", EventKind.FOUNDED, _at(20), _place(*towns["t1"][:2]), (("t1", "town"),),
            effects=(Effect(Lever.SITE, r.ids["t1"], {"found": True}),))
    r.event("f2", EventKind.FOUNDED, _at(25), _place(*towns["t2"][:2]), (("t2", "town"),),
            effects=(Effect(Lever.SITE, r.ids["t2"], {"found": True}),))
    r.event("kb_a", EventKind.KINGDOM_BEGAN, _at(30), _place(*a, at=r.ids["a"]),
            (("a", "kingdom"),))
    r.event("kb_b", EventKind.KINGDOM_BEGAN, _at(45), _place(*b, at=r.ids["b"]),
            (("b", "kingdom"),))
    r.event("hb1", EventKind.HOUSE_BEGAN, _at(31), _place(*a), (("h1", "house"), ("a", "kingdom")))
    r.event("hb3", EventKind.HOUSE_BEGAN, _at(46), _place(*b), (("h3", "house"), ("b", "kingdom")))
    for town, by, year in (("t1", "f1", 20), ("t2", "f2", 25)):
        r.fact(FactOp.SET, town, Predicate.STATE, None, _at(year), by, "standing")
    r.fact(FactOp.SET, "t1", Predicate.BELONGS_TO, "a", _at(30), "kb_a")
    r.fact(FactOp.SET, "t2", Predicate.BELONGS_TO, "b", _at(45), "kb_b")
    r.fact(FactOp.SET, "t1", Predicate.CAPITAL_OF, "a", _at(31), "hb1")
    r.fact(FactOp.SET, "t2", Predicate.CAPITAL_OF, "b", _at(46), "hb3")
    r.fact(FactOp.SET, "a", Predicate.RULED_BY, "h1", _at(31), "hb1")
    r.fact(FactOp.SET, "b", Predicate.RULED_BY, "h3", _at(46), "hb3")
    # The second: two towns, and the smaller kingdom becomes a client.
    r.thing("t3", k.TOWN, 140, *towns["t3"][:2])
    r.thing("t4", k.TOWN, 160, *towns["t4"][:2])
    r.event("f3", EventKind.FOUNDED, _at(140), _place(*towns["t3"][:2]), (("t3", "town"),))
    r.event("f4", EventKind.FOUNDED, _at(160), _place(*towns["t4"][:2]), (("t4", "town"),))
    r.event("bc", EventKind.BECAME_CLIENT, _at(180), _place(*b),
            (("b", "client"), ("a", "overlord")),
            effects=(Effect(Lever.RELATION, r.ids["b"], {"relation": "client",
                                                         "with": str(r.ids["a"])}),))
    r.fact(FactOp.SET, "t3", Predicate.STATE, None, _at(140), "f3", "standing")
    r.fact(FactOp.SET, "t3", Predicate.BELONGS_TO, "a", _at(140), "f3")
    r.fact(FactOp.SET, "t4", Predicate.STATE, None, _at(160), "f4", "standing")
    r.fact(FactOp.SET, "t4", Predicate.BELONGS_TO, "b", _at(160), "f4")
    r.fact(FactOp.SET, "b", Predicate.OVERLORD, "a", _at(180), "bc")
    # The third: a new house moves the court, a town is founded, the client rises.
    r.thing("h2", k.HOUSE, 231, *a)
    r.thing("t5", k.TOWN, 250, *towns["t5"][:2])
    r.event("hf1", EventKind.HOUSE_FELL, _at(230), _place(*a), (("h1", "house"), ("a", "kingdom")))
    r.event("hb2", EventKind.HOUSE_BEGAN, _at(231), _place(*a), (("h2", "house"), ("a", "kingdom")),
            causes=("hf1",))
    r.event("cm1", EventKind.COURT_MOVED, _at(232), _place(*towns["t3"][:2]),
            (("a", "kingdom"), ("t3", "to"), ("t1", "from")), causes=("hb2",))
    r.event("f5", EventKind.FOUNDED, _at(250), _place(*towns["t5"][:2]), (("t5", "town"),))
    r.event("cr", EventKind.CLIENT_ROSE, _at(280), _place(*b), (("b", "client"), ("a", "overlord")))
    r.event("lo", EventKind.LEFT_OVERLORD, _at(281), _place(*b),
            (("b", "client"), ("a", "former_overlord")), causes=("cr",),
            effects=(Effect(Lever.RELATION, r.ids["b"], {"relation": "neutral",
                                                         "with": str(r.ids["a"])}),))
    r.fact(FactOp.SET, "a", Predicate.RULED_BY, "h2", _at(231), "hb2")
    r.fact(FactOp.END, "t1", Predicate.CAPITAL_OF, "a", _at(232), "cm1")
    r.fact(FactOp.SET, "t3", Predicate.CAPITAL_OF, "a", _at(232), "cm1")
    r.fact(FactOp.SET, "t5", Predicate.STATE, None, _at(250), "f5", "standing")
    r.fact(FactOp.SET, "t5", Predicate.BELONGS_TO, "b", _at(250), "f5")
    r.fact(FactOp.END, "b", Predicate.OVERLORD, "a", _at(281), "lo")
    # The fourth: a conquest takes the smaller kingdom's capital, sacks it, and its court
    # moves away.
    r.event("cq", EventKind.CONQUEST, _at(340, 100), _place(*towns["t2"][:2], at=r.ids["t2"]),
            (("a", "attacker"), ("b", "defender"), ("t2", "target")),
            effects=(Effect(Lever.RULE, r.ids["t2"], {"to": str(r.ids["a"])}),),
            lasts=Duration(40, DurationUnit.DAYS), importance=0.6)
    r.event("sk", EventKind.SACK, _at(340, 128), _place(*towns["t2"][:2], at=r.ids["t2"]),
            (("a", "attacker"), ("t2", "target")), causes=("cq",),
            effects=(Effect(Lever.TOWN_DAMAGE, r.ids["t2"], {"share": 0.4, "lasting": True}),),
            lasts=Duration(3, DurationUnit.DAYS), importance=0.6)
    r.event("cm2", EventKind.COURT_MOVED, _at(340, 150), _place(*towns["t5"][:2]),
            (("b", "kingdom"), ("t5", "to"), ("t2", "from")), causes=("cq",))
    r.fact(FactOp.SET, "t2", Predicate.BELONGS_TO, "a", _at(340, 140), "cq")
    r.fact(FactOp.END, "t2", Predicate.CAPITAL_OF, "b", _at(340, 150), "cm2")
    r.fact(FactOp.SET, "t5", Predicate.CAPITAL_OF, "b", _at(340, 150), "cm2")
    # The fifth: a town is abandoned and a pestilence sweeps the east.
    r.event("ab", EventKind.ABANDONED, _at(450), _place(*towns["t4"][:2]), (("t4", "town"),),
            effects=(Effect(Lever.SITE, r.ids["t4"], {"abandon": True}),))
    r.event("pe", EventKind.PESTILENCE, _at(470, precision=Precision.YEAR),
            _place(*b, km=300.0), (), lasts=Duration(2, DurationUnit.YEARS),
            effects=(Effect(Lever.PEOPLE, _place(*b, km=300.0), {"share": 0.15}),),
            importance=0.1)
    r.fact(FactOp.SET, "t4", Predicate.STATE, None, _at(450), "ab", "deserted")
    return r


SACK_TEXT = "{%s} burned {%s} for three days {date:start}."
OWNER_B = "{%s} is remembered for the tolls it took on the river."


def fixture_scenario(record: Record, *, text: tuple[TextRow, ...] | None = None) -> Scenario:
    ids = record.ids
    if text is None:
        text = (TextRow(ids["sk"], SACK_TEXT % (ids["a"], ids["t2"])),
                TextRow(ids["b"], OWNER_B % ids["b"]))
    return Scenario(
        planet="../planet",
        races=(Race(Identity("race", "humans"),
                    peoples=(PeopleEntry(PEOPLE, sounds=Identity("sounds", "river")),)),),
        names=(NameRow(ids["t2"], "Silverford"),),
        text=text,
    )


def write_fixture(folder: Path, scenario: Scenario | None = None,
                  record: Record | None = None) -> tuple[Path, Record]:
    record = record or fixture_record()
    scenario = scenario or fixture_scenario(record)
    writer = BuildWriter(folder, planet_sha256="0" * 64, seed=scenario.seed,
                         resolved=encode_scenario(scenario), parent=None,
                         runtime={"test": "pages"})
    for year in sorted(record.centuries):
        entities, events, facts = record.centuries[year]
        writer.write_century(Century(Snapshot.empty(year), tuple(entities), tuple(events),
                                     tuple(facts), {"history.test": "fixture@1"}))
    return writer.publish(lambda: None), record


def _pages(build: Path) -> dict[str, bytes]:
    root = build / PAGES
    return {path.relative_to(root).as_posix(): path.read_bytes()
            for path in sorted(root.rglob("*.md"))}


def _body(text: str) -> str:
    """A page without its front matter."""
    assert text.startswith("---\n")
    return text.split("\n---\n", 1)[1]


def _unlinked(text: str) -> str:
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)


def _page(build: Path, identity: Identity) -> str:
    return (build / PAGES / page_path(identity)).read_text(encoding="utf-8")


def _heading(build: Path, identity: Identity) -> str:
    found = re.search(r"^# (.+)$", _page(build, identity), re.MULTILINE)
    assert found is not None
    return found[1]


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Record]:
    build, record = write_fixture(tmp_path_factory.mktemp("pages") / "fixture.history")
    write_build_pages(build, planet=small_planet())
    return build, record


def test_every_row_has_a_page_and_every_link_resolves(built: tuple[Path, Record]) -> None:
    build, record = built
    files = _pages(build)
    rows = [row.id for entities, events, _ in record.centuries.values()
            for row in (*entities, *events)]
    assert len(rows) == 30
    assert all(page_path(identity) in files for identity in rows)
    links = 0
    for name, data in files.items():
        for target in LINK.findall(data.decode("utf-8")):
            links += 1
            found = (build / PAGES / name).parent.joinpath(target).resolve()
            assert found.is_file(), (name, target)
    assert links > 300


def test_every_token_resolves(built: tuple[Path, Record]) -> None:
    build, _ = built
    for name, data in _pages(build).items():
        body = _body(data.decode("utf-8"))
        assert "{" not in body and "}" not in body, name
        assert "None" not in body, name


def test_a_town_page_lists_its_founding_courts_plunders_and_state(
        built: tuple[Path, Record]) -> None:
    build, record = built
    ids = record.ids
    page = _page(build, ids["t2"])
    assert 'name: "Silverford"' in page
    assert "\n# Silverford\n" in page
    for event in ("f2", "hb3", "cq", "sk", "cm2"):
        assert f"](../{page_path(ids[event])})" in page, event
    timeline = page.split("## Timeline", 1)[1]
    assert timeline.index(page_path(ids["f2"])) < timeline.index(page_path(ids["sk"]))
    told = _unlinked(timeline)
    assert "**Silverford** became the capital of" in told  # through the facts events set
    assert "**Silverford** ceased to be the capital of" in told
    a_name = re.search(r"^# (.+)$", _page(build, ids["a"]), re.MULTILINE)
    assert a_name is not None
    assert "| State | standing (since about 25) |" in page
    assert f"| Belongs to | [{a_name[1]}](../{page_path(ids['a'])}) (since 340, day 140) |" in page
    assert "| Capital of |" not in page  # its court moved away
    effects = _unlinked(_page(build, ids["sk"])).split("## Effects", 1)[1]
    assert ("Silverford lost 40% of its size." in effects
            or "40% of Silverford was laid waste." in effects)
    court = _page(build, ids["t3"])
    assert f"| Capital of | [{a_name[1]}](../{page_path(ids['a'])}) (since about 232) |" in court
    deserted = _page(build, ids["t4"])
    assert "| State | deserted (since about 450) |" in deserted
    assert "ended: {year: 450, precision: century}" in deserted


def stronghold_record() -> Record:
    """A kingdom builds a stronghold on a pass, which later falls into ruin; a town."""
    r = Record()
    r.thing("t", EntityKind.TOWN, 20, 58.1, 25.1)
    r.thing("a", EntityKind.KINGDOM, 30, 58.0, 25.0, began="founded")
    r.thing("s1", EntityKind.STRONGHOLD, 150, 58.8, 25.6, sub_kind="divide")
    r.event("ft", EventKind.FOUNDED, _at(20), _place(58.1, 25.1), (("t", "town"),),
            effects=(Effect(Lever.SITE, r.ids["t"], {"found": True}),))
    r.event("kb", EventKind.KINGDOM_BEGAN, _at(30), _place(58.0, 25.0, at=r.ids["a"]),
            (("a", "kingdom"),))
    r.event("fs", EventKind.FOUNDED, _at(150), _place(58.8, 25.6),
            (("s1", "stronghold"), ("a", "kingdom")),
            effects=(Effect(Lever.SITE, r.ids["s1"], {"found": True}),))
    r.fact(FactOp.SET, "s1", Predicate.STATE, None, _at(150), "fs", "standing")
    r.event("as", EventKind.ABANDONED, _at(260), _place(58.8, 25.6), (("s1", "stronghold"),),
            effects=(Effect(Lever.SITE, r.ids["s1"], {"abandon": True}),))
    r.fact(FactOp.SET, "s1", Predicate.STATE, None, _at(260), "as", "ruin")
    return r


def test_a_stronghold_is_built_and_falls_into_ruin_in_its_own_words(tmp_path: Path) -> None:
    record = stronghold_record()
    scenario = Scenario(planet="../planet", races=(Race(Identity("race", "humans"), peoples=(
        PeopleEntry(PEOPLE, sounds=Identity("sounds", "river")),)),))
    build, _ = write_fixture(tmp_path / "strongholds.history", scenario, record)
    write_build_pages(build, planet=small_planet())
    ids = record.ids
    kingdom, stronghold = _heading(build, ids["a"]), _heading(build, ids["s1"])
    founding = _unlinked(_page(build, ids["fs"]))
    assert f"\n# Building of {stronghold} by {kingdom}\n" in founding
    assert (f"{kingdom} built {stronghold} to hold a pass in the 2nd century, about 150."
            in founding or f"{kingdom} fortified a pass with {stronghold} in the 2nd century, "
            "about 150." in founding)
    assert " town " not in _body(founding)
    ruin = _unlinked(_page(build, ids["as"]))
    assert f"\n# Ruin of {stronghold}\n" in ruin
    assert f"{stronghold}, built to hold a pass, was left to fall into ruin" in ruin or (
        f"With no war on its way, {stronghold} no longer held a pass" in ruin)
    assert f"{stronghold} was left to ruin." in ruin  # the effect
    page = _unlinked(_page(build, ids["s1"]))
    assert f"**{stronghold}** was manned." in page and f"**{stronghold}** fell into ruin." in page
    assert "| State | in ruins (since about 260) |" in page
    # A town's founding keeps its words.
    assert "\n# Founding of " in _page(build, ids["ft"])


def war_record() -> Record:
    """Rows of wars with the roles their rules write: a conquest and a yield
    (``marches.py``: attacker, defender), a sack and unrest (``plunder.py``: town,
    attacker; town, kingdom), raids (``raids.py``: attacker, defender, stronghold)."""
    r = Record()
    k = EntityKind
    r.thing("t", k.TOWN, 10, 58.1, 25.1)
    r.thing("a", k.KINGDOM, 20, 58.0, 25.0, began="founded")
    r.thing("b", k.KINGDOM, 25, 60.0, 26.0, began="founded")
    r.thing("s", k.STRONGHOLD, 30, 59.0, 25.5, sub_kind="river")
    town = _place(58.1, 25.1)
    for name, kind, year, where, who in (
        ("ft", EventKind.FOUNDED, 10, town, (("t", "town"),)),
        ("ka", EventKind.KINGDOM_BEGAN, 20, _place(58.0, 25.0), (("a", "kingdom"),)),
        ("kb", EventKind.KINGDOM_BEGAN, 25, _place(60.0, 26.0), (("b", "kingdom"),)),
        ("fs", EventKind.FOUNDED, 30, _place(59.0, 25.5), (("s", "stronghold"), ("b", "kingdom"))),
        ("cq", EventKind.CONQUEST, 60, _place(60.0, 26.0), (("a", "attacker"), ("b", "defender"))),
        ("yd", EventKind.YIELDED, 65, _place(60.0, 26.0), (("a", "attacker"), ("b", "defender"))),
        ("rd", EventKind.RAID, 40, _place(59.0, 25.5),
         (("a", "attacker"), ("b", "defender"), ("s", "stronghold"))),
        ("rt", EventKind.RAID_TURNED_BACK, 45, _place(59.1, 25.5),
         (("a", "attacker"), ("b", "defender"), ("s", "stronghold"))),
        ("un", EventKind.UNREST, 80, town, (("t", "town"), ("b", "kingdom"))),
    ):
        r.event(name, kind, _at(year), where, who)
    r.event("sk", EventKind.SACK, _at(61), town, (("t", "town"), ("a", "attacker")),
            causes=("cq",),
            effects=(Effect(Lever.TOWN_DAMAGE, r.ids["t"], {"share": 0.4, "lasting": True}),))
    return r


def test_wars_read_the_roles_their_rules_write(tmp_path: Path) -> None:
    record = war_record()
    scenario = Scenario(planet="../planet", races=(Race(Identity("race", "humans"), peoples=(
        PeopleEntry(PEOPLE, sounds=Identity("sounds", "river")),)),))
    build, _ = write_fixture(tmp_path / "wars.history", scenario, record)
    write_build_pages(build, planet=small_planet())
    ids = record.ids
    town, a, b = (_heading(build, ids[n]) for n in ("t", "a", "b"))
    sack = _unlinked(_body(_page(build, ids["sk"])))
    assert f"\n# Sack of {town}\n" in sack
    told = sack.split(f"# Sack of {town}\n", 1)[1].split("\n|", 1)[0]
    assert any(f"{s} in the 1st century, about 61." in told for s in (
        f"{a} sacked {town}", f"{town} was sacked by {a}", f"The army of {a} plundered {town}"))
    assert "A town" not in sack and "A sack" not in sack
    own = _unlinked(_page(build, ids["t"])).split("## Timeline", 1)[1]
    assert f"**{town}**" in own.split("Sack of", 1)[1].split("\n", 1)[0]
    unrest = _unlinked(_body(_page(build, ids["un"])))
    assert f"\n# Unrest in {town}\n" in unrest
    assert (f"Unrest broke out in {town}, shaking the rule of {b}," in unrest
            or f"{town} was troubled by unrest against {b}" in unrest)
    assert f"\n# Raid on {b}\n" in _unlinked(_page(build, ids["rd"]))
    assert f"{a} raided {b} in the 1st century, about 40." in _unlinked(_page(build, ids["rd"]))
    turned = _unlinked(_page(build, ids["rt"]))
    assert f"\n# Raid on {b} turned back\n" in turned
    assert f"{b} turned back a raid of {a}" in turned
    assert f"\n# Conquest of {b} by {a}\n" in _unlinked(_page(build, ids["cq"]))
    assert f"\n# Yielding of {b} to {a}\n" in _unlinked(_page(build, ids["yd"]))


WARDED = "raid, sack, conquest, unrest, pestilence, drought, cold_spell, flood"


def spared_record() -> Record:
    """A ward on a town (LW-E2) and what it turned away: a raid, the sack and conqueror's
    sack of one war, a pestilence; and a spared row that names no harm."""
    r = Record()
    k = EntityKind
    r.thing("t", k.TOWN, 10, 58.1, 25.1)
    r.thing("a", k.KINGDOM, 20, 58.0, 25.0, began="founded")
    r.thing("b", k.KINGDOM, 25, 60.0, 26.0, began="founded")
    town = _place(58.1, 25.1)
    for name, kind, year, where, who in (
        ("ft", EventKind.FOUNDED, 10, town, (("t", "town"),)),
        ("ka", EventKind.KINGDOM_BEGAN, 20, _place(58.0, 25.0), (("a", "kingdom"),)),
        ("kb", EventKind.KINGDOM_BEGAN, 25, _place(60.0, 26.0), (("b", "kingdom"),)),
        ("rd", EventKind.RAID, 40, _place(59.0, 25.5), (("a", "attacker"), ("b", "defender"))),
        ("cq", EventKind.CONQUEST, 60, _place(60.0, 26.0), (("a", "attacker"), ("b", "defender"))),
        ("ps", EventKind.PESTILENCE, 70, _place(57.0, 24.0), ()),
    ):
        r.event(name, kind, _at(year), where, who)
    r.event("wd", EventKind.CUSTOM, _at(30, precision=Precision.YEAR), _place(58.1, 25.1),
            (), effects=(Effect(Lever.PROTECT, r.ids["t"], {"harms": WARDED}),))
    for name, year, who, causes, harms in (
        ("s1", 40, (("t", "target"), ("a", "attacker")), ("rd", "wd"), ("raid",)),
        ("s2", 61, (("t", "target"), ("a", "attacker")), ("cq", "wd"), ("sack", "conquest")),
        ("s3", 71, (("t", "target"),), ("ps", "wd"), ("pestilence",)),
        ("s0", 80, (("t", "target"),), ("wd",), ()),
    ):
        r.event(name, EventKind.SPARED, _at(year), town, who, causes=causes, effects=tuple(
            Effect(Lever.PROTECT, r.ids["t"], {"harms": h}) for h in harms))
    return r


def test_a_spared_event_names_what_its_ward_turned_away(tmp_path: Path) -> None:
    record = spared_record()
    scenario = Scenario(planet="../planet", races=(Race(Identity("race", "humans"), peoples=(
        PeopleEntry(PEOPLE, sounds=Identity("sounds", "river")),)),))
    build, _ = write_fixture(tmp_path / "spared.history", scenario, record)
    write_build_pages(build, planet=small_planet())
    ids = record.ids
    town, a = _heading(build, ids["t"]), _heading(build, ids["a"])

    def told(name: str) -> str:
        page = _unlinked(_body(_page(build, ids[name])))
        return page.split(f"# Sparing of {town}\n", 1)[1].split("\n|", 1)[0].strip()

    assert told("s1") in (f"{town} was spared a raid from {a} in the 1st century, about 40.",
                          f"A raid from {a} passed {town} by in the 1st century, about 40.")
    assert told("s2") in (
        f"{town} was spared a sack and a conqueror's sack from {a} in the 1st century, about 61.",
        f"A sack and a conqueror's sack from {a} passed {town} by in the 1st century, about 61.")
    assert told("s3") in (f"{town} was spared a pestilence in the 1st century, about 71.",
                          f"A pestilence passed {town} by in the 1st century, about 71.")
    assert told("s0") in (f"{town} was spared in the 1st century, about 80.",
                          f"Harm passed {town} by in the 1st century, about 80.")
    assert f"- {town} was warded against raids." in _unlinked(_page(build, ids["s1"]))
    assert f"- {town} was warded against sacks." in _unlinked(_page(build, ids["s2"]))
    assert (f"- {town} was warded against raids, sacks, conquerors' sacks, unrest, "
            "pestilences, droughts, cold spells and floods.") in _unlinked(_page(build, ids["wd"]))
    timeline = _unlinked(_page(build, ids["t"])).split("## Timeline", 1)[1]
    assert "a pestilence" in timeline.lower() and "a raid from" in timeline.lower()


def test_owner_text_replaces_the_generated_text_of_its_row(built: tuple[Path, Record]) -> None:
    build, record = built
    ids = record.ids
    a_name = re.search(r"^# (.+)$", _page(build, ids["a"]), re.MULTILINE)
    assert a_name is not None
    sack = _body(_page(build, ids["sk"]))
    owner = (f"[{a_name[1]}](../{page_path(ids['a'])}) burned "
             f"[Silverford](../{page_path(ids['t2'])}) for three days on day 128 of 340.")
    assert sack.split("\n\n")[2] == owner
    assert "sacked" not in sack and "plundered" not in sack
    on_town = owner.replace(f"[Silverford](../{page_path(ids['t2'])})", "**Silverford**")
    assert f"{page_path(ids['sk'])}): {on_town}" in _page(build, ids["t2"])
    kingdom = _body(_page(build, ids["b"])).split("\n\n")[2]
    assert kingdom.endswith(" is remembered for the tolls it took on the river.")
    assert kingdom.startswith("**") and " arose" not in kingdom


def test_pages_of_the_same_build_are_byte_identical_on_a_second_run(
        built: tuple[Path, Record]) -> None:
    build, _ = built
    first = _pages(build)
    write_build_pages(build, planet=small_planet())
    assert _pages(build) == first
    assert not (build / f"{PAGES}.pending").exists() and not (build / f"{PAGES}.old").exists()


def test_front_matter_and_indexes(built: tuple[Path, Record]) -> None:
    build, record = built
    ids = record.ids
    sack = _page(build, ids["sk"])
    assert sack.startswith(f"---\nid: \"{ids['sk']}\"\nkind: \"sack\"\n"
                           "title: \"Sack of Silverford\"\n"
                           "start: {year: 340, day: 128, precision: day}\n"
                           "end: {year: 340, day: 131, precision: day}\ncentury: 400\n---\n")
    files = _pages(build)
    for index in ("index.md", "_kind/town.md", "_kind/kingdom.md", "_kind/house.md",
                  "_kind/event.md", "_event/sack.md", "_event/founded.md", "_century/0100.md",
                  "_century/0500.md"):
        assert index in files, index
    towns = files["_kind/town.md"].decode("utf-8")
    assert towns.count("\n- ") == 5 and "[Silverford](../town/" in towns
    century = files["_century/0400.md"].decode("utf-8")
    assert century.index("Conquest of Silverford") < century.index("Sack of Silverford")
    pestilence = _unlinked(_page(build, ids["pe"]))
    assert "\n# Pestilence near Silverford\n" in pestilence
    assert ("A pestilence swept the land within 300 km of 60.00° E, 26.00° N, near "
            "Silverford in 470, lasting 2 years.") in pestilence
    kingdom = _unlinked(_page(build, ids["a"]))
    assert "It holds 3 towns." in kingdom
    court = _heading(build, ids["t3"])
    assert f"Its court sits at {court}." in kingdom or f"Its capital is {court}." in kingdom


def test_timelines_keep_events_above_the_bound(tmp_path: Path) -> None:
    build, record = write_fixture(tmp_path / "fixture.history")
    # The formula's importance: on the fixture's empty snapshots only the conquest and
    # the sack weigh anything (0.05).
    write_build_pages(build, planet=small_planet(), least_importance=0.01)
    timeline = _page(build, record.ids["t2"]).split("## Timeline", 1)[1]
    assert timeline.count("\n- ") == 2
    assert page_path(record.ids["sk"]) in timeline and page_path(record.ids["f2"]) not in timeline


def great_record() -> Record:
    """A great kingdom: 40 towns founded on its land (each founding touches it only
    through the fact it set), five of them sacked by it, raids it led, its house."""
    r = Record()
    k = EntityKind
    r.thing("g", k.KINGDOM, 10, 40.0, 10.0, began="founded")
    r.event("kb", EventKind.KINGDOM_BEGAN, _at(10), _place(40.0, 10.0, at=r.ids["g"]),
            (("g", "kingdom"),), importance=0.0)
    r.thing("hg", k.HOUSE, 11, 40.0, 10.0)
    r.event("hb", EventKind.HOUSE_BEGAN, _at(11), _place(40.0, 10.0),
            (("hg", "house"), ("g", "kingdom")), importance=0.5)
    r.fact(FactOp.SET, "g", Predicate.RULED_BY, "hg", _at(11), "hb")
    for n in range(40):
        town, lon, lat, year = f"t{n}", 40.0 + 0.4 * n, 10.0 + 0.2 * n, 20 + 10 * n
        r.thing(town, k.TOWN, year, lon, lat)
        r.event(f"f{n}", EventKind.FOUNDED, _at(year), _place(lon, lat), ((town, "town"),),
                effects=(Effect(Lever.SITE, r.ids[town], {"found": True}),))
        r.fact(FactOp.SET, town, Predicate.STATE, None, _at(year), f"f{n}", "standing")
        r.fact(FactOp.SET, town, Predicate.BELONGS_TO, "g", _at(year), f"f{n}")
    for n in range(35, 40):  # the last towns founded are sacked: the most history
        r.event(f"s{n}", EventKind.SACK, _at(415 + n, 40), _place(40.0 + 0.4 * n, 10.0 + 0.2 * n),
                ((f"t{n}", "town"), ("g", "attacker")), importance=0.3)
    for n in range(10):
        r.event(f"r{n}", EventKind.RAID, _at(500 + n, 10), _place(45.0, 12.0),
                (("g", "attacker"),), importance=0.2)
    return r


@pytest.fixture(scope="module")
def great(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Record]:
    record = great_record()
    scenario = Scenario(planet="../planet", races=(Race(Identity("race", "humans"), peoples=(
        PeopleEntry(PEOPLE, sounds=Identity("sounds", "river")),)),))
    build, _ = write_fixture(tmp_path_factory.mktemp("great") / "great.history", scenario,
                             record)
    write_build_pages(build, planet=small_planet())
    return build, record


def test_a_box_names_the_greatest_and_lists_the_rest(great: tuple[Path, Record]) -> None:
    build, record = great
    ids = record.ids
    page = _page(build, ids["g"])
    (holds,) = [line for line in page.splitlines() if line.startswith("| Holds |")]
    listed = LINK.findall(holds)
    assert len(listed) == MAX_LISTED + 1  # the greatest, and the list of all
    assert listed[-1] == f"../{list_path(ids['g'], 'belongs_to')}"
    assert f"and [{40 - MAX_LISTED} more]" in holds
    for n in range(35, 40):  # the sacked towns have the most events
        assert f"../{page_path(ids[f't{n}'])}" in listed
    assert "It holds 40 towns." in _unlinked(page)
    every = (build / PAGES / list_path(ids["g"], "belongs_to")).read_text(encoding="utf-8")
    assert every.startswith(f'---\nkind: "list"\nof: "{ids["g"]}"\nlist: "belongs_to"\n---\n')
    lines = [line for line in every.splitlines() if line.startswith("- [")]
    assert len(lines) == 40
    names = [line.split("](", 1)[0][3:] for line in lines]
    assert names == sorted(names, key=str.casefold)
    for target in LINK.findall(every):
        assert (build / PAGES / list_path(ids["g"], "belongs_to")).parent.joinpath(
            target).resolve().is_file(), target


def test_a_timeline_keeps_the_most_important_and_counts_the_rest(
        great: tuple[Path, Record]) -> None:
    build, record = great
    ids = record.ids
    timeline = _page(build, ids["g"]).split("## Timeline", 1)[1]
    shown = re.findall(r"^- .*?\]\(\.\./(event/[^)]+)\)", timeline, re.MULTILINE)
    assert len(shown) == MAX_TIMELINE
    # 17 events of its own (its beginning, its house, 5 sacks and 10 raids) come first,
    # whatever their importance; then the foundings on its land by identity.
    for name in ("kb", "hb", *(f"s{n}" for n in range(35, 40)), *(f"r{n}" for n in range(10))):
        assert page_path(ids[name]) in shown, name
    foundings = sorted((ids[f"f{n}"] for n in range(40)), key=str)
    assert {page_path(i) for i in foundings[:MAX_TIMELINE - 17]} <= set(shown)
    assert not {page_path(i) for i in foundings[MAX_TIMELINE - 17:]} & set(shown)
    left = foundings[MAX_TIMELINE - 17:]
    by_century: dict[int, int] = {}
    for identity in left:
        n = next(n for n in range(40) if ids[f"f{n}"] == identity)
        century = (20 + 10 * n + 99) // 100 * 100
        by_century[century] = by_century.get(century, 0) + 1
    counted = ", ".join(f"Years {c - 99} to {c} ({by_century[c]})" for c in sorted(by_century))
    every = list_path(ids["g"], "timeline")
    assert f"\nAnd [{len(left)} more events](../{every}), by century: {counted}.\n" in timeline
    dates = [line.split(" · ", 1)[0] for line in timeline.splitlines() if line.startswith("- ")]
    assert len(dates) == MAX_TIMELINE  # in the order of their dates
    # The list page holds the whole timeline by date, under its centuries.
    whole = (build / PAGES / every).read_text(encoding="utf-8")
    assert whole.startswith(f'---\nkind: "list"\nof: "{ids["g"]}"\nlist: "timeline"\n---\n')
    listed = re.findall(r"^- .*?\]\(\.\./\.\./(event/[^)]+)\)", whole, re.MULTILINE)
    assert len(listed) == MAX_TIMELINE + len(left) and set(shown) < set(listed)
    headings = re.findall(r"^## Years \d+ to (\d+)$", whole, re.MULTILINE)
    assert headings == sorted(headings, key=int) and len(headings) == len(set(headings))
    for target in LINK.findall(whole):
        assert (build / PAGES / every).parent.joinpath(target).resolve().is_file(), target
    # A town's short timeline is whole.
    assert "more events" not in _page(build, ids["t0"])


def test_a_timeline_keeps_the_beginning_and_end_of_a_thing(tmp_path: Path) -> None:
    """A kingdom that led 60 raids keeps its beginning and its end, though they weigh
    nothing in the record, and the raids by identity."""
    r = Record()
    r.thing("k", EntityKind.KINGDOM, 10, 40.0, 10.0, began="founded")
    r.event("kb", EventKind.KINGDOM_BEGAN, _at(10), _place(40.0, 10.0, at=r.ids["k"]),
            (("k", "kingdom"),), importance=0.0)
    for n in range(60):
        r.event(f"r{n}", EventKind.RAID, _at(20 + n, 10), _place(41.0, 11.0),
                (("k", "attacker"),), importance=0.2)
    r.event("ke", EventKind.KINGDOM_ENDED, _at(150), _place(40.0, 10.0), (("k", "kingdom"),),
            importance=0.0)
    scenario = Scenario(planet="../planet", races=(Race(Identity("race", "humans"), peoples=(
        PeopleEntry(PEOPLE, sounds=Identity("sounds", "river")),)),))
    build, _ = write_fixture(tmp_path / "raids.history", scenario, r)
    write_build_pages(build, planet=small_planet())
    timeline = _page(build, r.ids["k"]).split("## Timeline", 1)[1]
    raids = sorted((r.ids[f"r{n}"] for n in range(60)), key=str)
    for identity in (r.ids["kb"], r.ids["ke"], *raids[:MAX_TIMELINE - 2]):
        assert page_path(identity) in timeline
    assert not any(page_path(identity) in timeline for identity in raids[MAX_TIMELINE - 2:])
    assert f"\nAnd [12 more events](../{list_path(r.ids['k'], 'timeline')}), by century: " \
           "Years 1 to 100 (12).\n" in timeline


def test_an_event_tells_its_greatest_effects_and_lists_them_all(tmp_path: Path) -> None:
    """A pestilence that struck 60 towns tells the place and the greatest towns and lists
    every effect; a conquest of 8 towns tells 5 of them on the conqueror's timeline."""
    r = Record()
    r.thing("a", EntityKind.KINGDOM, 5, 30.0, 5.0, began="founded")
    r.thing("b", EntityKind.KINGDOM, 6, 31.0, 6.0, began="founded")
    for n in range(60):
        lon, lat = 30.0 + 0.1 * (n % 10), 5.0 + 0.1 * (n // 10)
        r.thing(f"t{n}", EntityKind.TOWN, 10 + n, lon, lat)
        r.event(f"f{n}", EventKind.FOUNDED, _at(10 + n), _place(lon, lat), ((f"t{n}", "town"),))
        r.fact(FactOp.SET, f"t{n}", Predicate.BELONGS_TO, "b", _at(10 + n), f"f{n}")
    r.event("sk", EventKind.SACK, _at(75, 10), _place(30.9, 5.5), (("t59", "town"),
                                                                     ("a", "attacker")))
    area = _place(30.5, 5.3, km=300.0)
    r.event("pe", EventKind.PESTILENCE, _at(80, precision=Precision.YEAR), area, (),
            effects=(Effect(Lever.PEOPLE, area, {"share": 0.2}), *(
                Effect(Lever.PEOPLE, r.ids[f"t{n}"], {"share": 0.1}) for n in range(60))))
    r.event("cq", EventKind.CONQUEST, _at(90), _place(31.0, 6.0),
            (("a", "attacker"), ("b", "defender")), importance=0.6)
    for n in range(8):
        r.fact(FactOp.SET, f"t{n}", Predicate.BELONGS_TO, "a", _at(90), "cq")
    scenario = Scenario(planet="../planet", races=(Race(Identity("race", "humans"), peoples=(
        PeopleEntry(PEOPLE, sounds=Identity("sounds", "river")),)),))
    build, _ = write_fixture(tmp_path / "plague.history", scenario, r)
    write_build_pages(build, planet=small_planet())
    ids = r.ids
    effects = _page(build, ids["pe"]).split("## Effects", 1)[1]
    lines = [line for line in effects.splitlines() if line.startswith("- ")]
    assert len(lines) == MAX_EFFECTS
    assert "20%" in lines[0] and not any("20%" in line for line in lines[1:])  # the place first
    assert f"](../{page_path(ids['t59'])})" in effects  # the sacked town has the most events
    assert f"\nAnd [{61 - MAX_EFFECTS} more effects](../{list_path(ids['pe'], 'effects')}).\n" \
        in effects
    every = (build / PAGES / list_path(ids["pe"], "effects")).read_text(encoding="utf-8")
    assert sum(line.startswith("- ") for line in every.splitlines()) == 61
    assert every.startswith(f'---\nkind: "list"\nof: "{ids["pe"]}"\nlist: "effects"\n---\n')
    conquest = next(line for line in _page(build, ids["a"]).splitlines()
                    if page_path(ids["cq"]) in line)
    assert conquest.count("passed to **") + conquest.count("came under **") == MAX_CHANGES
    assert conquest.endswith(f" ({8 - MAX_CHANGES} more changes)")
    assert "more changes" not in _page(build, ids["t0"])


def _said(page: bytes) -> str:
    """A page without its links."""
    return re.sub(r"\[((?:[^\]\\]|\\.)+)\]\([^)]+\)", r"\1", page.decode("utf-8"))


def test_a_part_reads_as_in_the_whole_run(great: tuple[Path, Record], tmp_path: Path) -> None:
    """But for the links to pages it does not write."""
    build, record = great
    ids = record.ids
    whole = _pages(build)
    part = tmp_path / "part"
    written = write_build_pages(build, planet=small_planet(), output=part,
                                only=[str(ids["g"]), "sack"])
    found = {p.relative_to(part).as_posix(): p.read_bytes() for p in part.rglob("*.md")}
    expected = {page_path(ids["g"]), list_path(ids["g"], "belongs_to"),
                list_path(ids["g"], "timeline"), *(page_path(ids[f"s{n}"]) for n in range(35, 40))}
    assert set(found) == expected and written.files == len(expected)
    assert all(_said(found[name]) == _said(whole[name]) for name in found)
    for name, page in found.items():
        for target in (links := LINK.findall(page.decode("utf-8"))):
            assert (part / name).parent.joinpath(target).resolve().is_file(), (name, target)
        assert set(links) <= set(LINK.findall(whole[name].decode("utf-8")))
    near = tmp_path / "near"
    write_build_pages(build, planet=small_planet(), output=near, only=["town"],
                      near=f"{ids['t0']},50")
    found = {p.relative_to(near).as_posix(): p.read_bytes()
             for p in near.rglob("*.md")}
    assert set(found) == {page_path(ids["t0"]), page_path(ids["t1"])}  # 46 km apart
    assert all(_said(found[name]) == _said(whole[name]) for name in found)
    around = tmp_path / "around"
    write_build_pages(build, planet=small_planet(), output=around, near="40.0,10.0,1")
    assert {p.relative_to(around).as_posix() for p in around.rglob("*.md")} == {
        *(page_path(ids[n]) for n in ("g", "kb", "hg", "hb", "t0", "f0")),
        list_path(ids["g"], "belongs_to"), list_path(ids["g"], "timeline")}  # its lists too
    with pytest.raises(ValueError, match="neither an identity nor a kind"):
        write_build_pages(build, planet=small_planet(), output=tmp_path / "x", only=["towns"])
    with pytest.raises(ValueError, match="not a row of the build"):
        write_build_pages(build, planet=small_planet(), output=tmp_path / "x",
                          only=["town-000000000000"])


def test_pages_are_written_again_only_where_they_changed(tmp_path: Path) -> None:
    build, record = write_fixture(tmp_path / "fixture.history")
    first = write_build_pages(build, planet=small_planet())
    pages = _pages(build)
    assert first.files == len(pages) and first.unchanged == first.removed == 0
    again = write_build_pages(build, planet=small_planet())
    assert (again.files, again.unchanged, again.removed) == (1, len(pages) - 1, 0)  # index.md
    town = build / PAGES / page_path(record.ids["t2"])
    town.write_text("an old page", encoding="utf-8")
    stale = build / PAGES / "town" / "gone.md"
    stale.write_text("a town no longer in the record", encoding="utf-8")
    third = write_build_pages(build, planet=small_planet())
    assert (third.files, third.removed) == (2, 1)
    assert _pages(build) == pages
    part = write_build_pages(build, planet=small_planet(), only=[str(record.ids["t2"])])
    assert (part.files, part.unchanged) == (0, 1)


def test_pages_never_replace_what_is_not_theirs(tmp_path: Path) -> None:
    """A folder that holds files but no marker is refused before anything changes; a
    folder of pages (marked) is written as the build's own; the build is no folder of
    pages."""
    build, record = write_fixture(tmp_path / "fixture.history")
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "my-notes.md").write_text("The owner's notes.", encoding="utf-8")
    for only in ((), [str(record.ids["t2"])]):
        with pytest.raises(ValueError, match="is not a folder of pages"):
            write_build_pages(build, planet=small_planet(), output=notes, only=only)
        assert [p.name for p in notes.iterdir()] == ["my-notes.md"]
    for inside in (build, build / "centuries", build / PAGES / "town"):
        with pytest.raises(ValueError, match="belongs to the build"):
            write_build_pages(build, planet=small_planet(), output=inside)
    assert not (build / PAGES).exists()
    pages = tmp_path / "pages"
    first = write_build_pages(build, planet=small_planet(), output=pages)
    assert (pages / MARKER).is_file() and first.unchanged == 0
    (pages / "town" / "gone.md").write_text("a town no longer in the record", encoding="utf-8")
    again = write_build_pages(build, planet=small_planet(), output=pages)
    assert (again.files, again.unchanged, again.removed) == (1, first.files - 1, 1)
    empty = tmp_path / "empty"
    empty.mkdir()
    assert write_build_pages(build, planet=small_planet(), output=empty,
                             only=[str(record.ids["t2"])]).files == 1
    assert sorted(p.name for p in empty.rglob("*") if p.is_file()) == [
        MARKER, f"{record.ids['t2'].key}.md"]
    # The build's own pages/ is the pages', marker or not.
    own = build / PAGES
    own.mkdir()
    (own / "old-page.md").write_text("left by an earlier run", encoding="utf-8")
    write_build_pages(build, planet=small_planet())
    assert (own / MARKER).is_file() and not (own / "old-page.md").exists()


def test_a_box_follows_the_people_of_the_formula(tmp_path: Path,
                                                monkeypatch: pytest.MonkeyPatch) -> None:
    """The greatest towns of a kingdom are those of the most people in the snapshot of
    the page's date (the knowledge formula's importance), not the most eventful, and the
    timeline's bound compares the same value."""
    from history_knowledge_world import TOWNS, make_world, write_planet, write_world

    from map_maker.history.pipeline import pages

    world = make_world()
    build = write_world(world, tmp_path / "world.history",
                        write_planet(world, tmp_path / "planet"))
    monkeypatch.setattr(pages, "MAX_LISTED", 2)
    write_build_pages(build, planet=world.planet)
    holds = next(line for line in _page(build, world.ids["a"]).splitlines()
                 if line.startswith("| Holds |"))
    mine = [t for t, row in TOWNS.items() if row[4] == "a"]
    greatest = sorted(mine, key=lambda t: -TOWNS[t][3])[:2]  # people at 200
    assert {f"../{page_path(world.ids[t])}" for t in greatest} | {
        f"../{list_path(world.ids['a'], 'belongs_to')}"} == set(LINK.findall(holds))
    write_build_pages(build, planet=world.planet, least_importance=0.99)
    assert "## Timeline" not in _page(build, world.ids["n1"])


def test_the_nearest_town_is_found_among_the_near_ones() -> None:
    """The town an unnamed place is told by is that of a search over every town: the
    nearest begun by the year within the distance, the first by year and identity of
    two as near (towns on one spot)."""
    rng = np.random.default_rng(5)
    towns: list[Entity] = []
    for n in range(400):
        lon, lat = (float(rng.uniform(40, 44)), float(rng.uniform(10, 13))) if n % 50 \
            else (42.0, 11.5)
        towns.append(Entity(generated(EntityKind.TOWN, 100, cell_of(lon, lat), n),
                            EntityKind.TOWN, _at(int(rng.integers(1, 100))), _place(lon, lat),
                            Origin.GENERATED, 0.3, 0.0, {}, ()))
    book = Book([CenturyRows(100, tuple(towns), (), ())], Names({}, (), 1, 6000.0),
                named=(), texts={}, seed=1, days_per_year=360, radius_km=6000.0)
    order = sorted(towns, key=lambda e: (e.born.year, str(e.id)))

    def unit(lon: float, lat: float) -> np.ndarray:
        phi, lam = np.radians(lat), np.radians(lon)
        return np.array([np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)])

    xyz = np.array([unit(e.where.lon or 0.0, e.where.lat or 0.0) for e in order])
    found = 0
    for k in range(300):
        lon, lat = (float(rng.uniform(39.5, 44.5)), float(rng.uniform(9.5, 13.5))) if k % 10 \
            else (42.0, 11.5)
        year = int(rng.integers(1, 101))
        skip = order[int(rng.integers(len(order)))].id if rng.random() < 0.3 else None
        dots = xyz @ unit(lon, lat)
        dots[[e.born.year > year or e.id == skip for e in order]] = -2.0
        best = int(np.argmax(dots))
        expected = None if dots[best] < -1 or np.arccos(min(1.0, dots[best])) > 100 / 6000 \
            else order[best].id
        at = StandardDate(year, None, Precision.YEAR)
        assert book._near(_place(lon, lat), at, skip) == expected  # pyright: ignore[reportPrivateUsage]
        found += expected is not None
    assert 100 < found < 300


def test_an_ended_thing_is_ranked_at_its_greatest() -> None:
    """A kingdom that ended weighs, among others, what it weighed at its greatest: its
    land of a million before it shrank and fell outranks a living kingdom of ten
    thousand, though as it is at the date (its land when it ended) it weighs less."""
    from map_maker.history.domain.knowledge import knowledge_settings
    from map_maker.history.pipeline.knowledge import Knowledge, Weights
    from map_maker.history.pipeline.knowledge import Record as Rows

    r = Record()
    r.thing("old", EntityKind.KINGDOM, 10, 40.0, 10.0, began="founded")
    r.thing("new", EntityKind.KINGDOM, 150, 42.0, 11.0, began="founded")
    r.event("end", EventKind.KINGDOM_ENDED, _at(200), _place(40.0, 10.0), (("old", "kingdom"),))
    old, new = r.ids["old"], r.ids["new"]
    rows = Rows.of((year, *found) for year, found in sorted(r.centuries.items()))
    weights = Weights((100, 200), (old, new), np.array([[1e6, 1e3], [np.nan, 1e4]]),
                      np.zeros((2, 2), dtype=bool), (), (), np.zeros(0, dtype=np.int16),
                      np.zeros(0), np.zeros(0, dtype=np.int64))
    scenario = Scenario(planet="../planet", races=(Race(Identity("race", "humans"), peoples=(
        PeopleEntry(PEOPLE, sounds=Identity("sounds", "river")),)),))
    knowledge = Knowledge(rows, scenario, weights, Snapshot.empty, small_planet(),
                          knowledge_settings({}))
    found = knowledge.importance(StandardDate(200, None, Precision.YEAR))
    assert old in found.ended and new not in found.ended
    assert found.now[old] < found.now[new] < found.ranked(old) == found.best[old]
    assert found.ranked(new) == found.now[new]


def test_long_indexes_are_split_under_a_head_page(great: tuple[Path, Record], tmp_path: Path,
                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    """An index longer than the limit is a head page that links parts no longer than it:
    things by first letter, events of a kind by century, a century by kind; the parts
    hold what the whole page held, and a second run leaves them as they are."""
    from map_maker.history.adapters import pages

    build, record = great
    whole = _pages(build)
    monkeypatch.setattr(pages, "PAGE_LIMIT", 1_200)
    monkeypatch.setattr(pages, "PAGE_HEAD", 300)
    split = tmp_path / "split"
    write_build_pages(build, planet=small_planet(), output=split)
    found = {p.relative_to(split).as_posix(): p.read_text(encoding="utf-8")
             for p in split.rglob("*.md")}
    century = max((n for n in whole if n.startswith("_century/")), key=lambda n: len(whole[n]))
    for index in ("_kind/town.md", "_event/founded.md", century):
        assert len(whole[index]) > 1_200 and len(found[index].encode("utf-8")) <= 1_200, index
        parts = {name: text for name, text in found.items()
                 if name.startswith(index[:-3] + "/")}
        assert len(parts) > 1 and all(len(t.encode("utf-8")) <= 1_200 for t in parts.values())
        head = LINK.findall(found[index])
        assert {f"{index[:-3]}/{target.rsplit('/', 1)[-1]}" for target in head
                if not target.startswith("..")} == set(parts)

        def rows(text: str) -> set[str]:
            return {t.rsplit("/", 2)[-2] + "/" + t.rsplit("/", 1)[-1] for t in LINK.findall(text)
                    if "/_" not in t and not t.endswith("index.md")}

        single = rows(whole[index].decode("utf-8"))
        assert set().union(*(rows(text) for text in parts.values())) == single
    town = next(name for name in found if name.startswith("_kind/town/"))
    assert found[town].startswith('---\nkind: "index"\nof: "town"\npart: "')
    for name in found:
        for target in LINK.findall(found[name]):
            assert (split / name).parent.joinpath(target).resolve().is_file(), (name, target)
    again = write_build_pages(build, planet=small_planet(), output=split)
    assert again.files == 1 and again.removed == 0  # index.md alone
    assert record.ids["g"].key in "".join(found)  # the kingdom's page is among them


def test_a_renaming_gives_the_name_from_its_date_on(tmp_path: Path) -> None:
    """A ``named`` fact names a thing from its year on, on pages and in search, after the
    owner's rows (Silverford keeps the owner's name) and until the renaming ends."""
    from map_maker.history.application.find import find
    from map_maker.history.domain.names import NAMES_STAGE
    from map_maker.terrain.domain.seeds import stage_seed

    record = fixture_record()
    ids = record.ids
    record.event("rn", EventKind.CUSTOM, _at(300), _place(58.6, 25.4), (("t3", "town"),))
    for town, name, year in (("t3", "Newmere", 300), ("t2", "Oldford", 300),
                             ("t1", "Brief Ford", 310)):
        record.fact(FactOp.SET, town, Predicate.NAMED, None, _at(year), "rn", name)
    record.fact(FactOp.END, "t1", Predicate.NAMED, None, _at(420), "rn", "Brief Ford")
    build, _ = write_fixture(tmp_path / "renamed.history", record=record)
    scenario = fixture_scenario(record)
    before = naming(scenario, (e for c in record.centuries.values() for e in c[0]), (),
                    stage_seed(scenario.seed, NAMES_STAGE), 6000.0)
    write_build_pages(build, planet=small_planet())
    assert _heading(build, ids["t3"]) == "Newmere"
    assert _heading(build, ids["t2"]) == "Silverford"  # the owner's row comes first
    first_name = before.lookup(ids["t1"], None, 500)
    assert _heading(build, ids["t1"]) == first_name  # its renaming ended in 420
    assert "Newmere" in _heading(build, ids["rn"]) or "Newmere" in _page(build, ids["rn"])
    old = before.lookup(ids["t3"], None, 500)
    for words in ("Newmere", old):
        hits = find(build, words, kind="town", radius_km=6000.0).rows
        assert [hit.id for hit in hits] == [ids["t3"]], words
        assert hits[0].name == "Newmere"


def test_pages_and_search_read_rows_ends_and_titles_alike(built: tuple[Path, Record]) -> None:
    """The pages and the index read a century's rows by one reader, and tell an event's
    end and title by one function each: every event's title in the index is its page's
    heading, and its end its page's."""
    import sqlite3
    from contextlib import closing

    from map_maker.history.adapters.build_files import read_build, read_century, read_rows
    from map_maker.history.application.find import find

    build, record = built
    found = read_build(build)
    for century in found.centuries:
        entities, events, facts = read_rows(found, century.year)
        whole = read_century(found, century.year)
        assert (entities, events, facts) == (whole.entities, whole.events, whole.facts)
        assert read_rows(found, century.year, events=False) == (entities, (), facts)
    index = find(build, "silverford", radius_km=6000.0).index
    with closing(sqlite3.connect(index)) as db:
        titles = dict(db.execute("SELECT id, name FROM text"))
        ends = {i: (y, d, p) for i, y, d, p in db.execute(
            'SELECT id, "end", end_day, end_precision FROM event')}
    events = [e for c in record.centuries.values() for e in c[1]]
    assert len(events) > 10
    for event in events:
        page = _page(build, event.id)
        assert _heading(build, event.id) == titles[str(event.id)].replace("*", "\\*"), event.id
        end = re.search(r"^end: \{year: (\d+)(?:, day: (\d+))?, precision: (\w+)\}$", page,
                        re.MULTILINE)
        shown = None if end is None else (int(end[1]), None if end[2] is None else int(end[2]),
                                          end[3])
        assert (None if ends[str(event.id)][0] is None else ends[str(event.id)]) == shown


def test_a_token_that_does_not_resolve_stops_the_pages(tmp_path: Path) -> None:
    record = fixture_record()
    nowhere = Identity("town", "nowhere")
    scenario = fixture_scenario(record, text=(TextRow(record.ids["sk"], f"{{{nowhere}}} fell."),))
    build, _ = write_fixture(tmp_path / "a.history", scenario)
    with pytest.raises(PageError, match=f"{record.ids['sk']}: {nowhere} has no name"):
        write_build_pages(build, planet=small_planet())
    assert not (build / PAGES / "index.md").exists()  # unfinished pages have no index
    scenario = fixture_scenario(record, text=(TextRow(record.ids["b"], "{date:start}"),))
    build, _ = write_fixture(tmp_path / "b.history", scenario)
    with pytest.raises(PageError, match="names no date of this row"):
        write_build_pages(build, planet=small_planet())


def test_text_for_no_row_is_reported(tmp_path: Path) -> None:
    record = fixture_record()
    elsewhere = Identity("town", "elsewhere")
    build, _ = write_fixture(tmp_path / "a.history",
                             fixture_scenario(record, text=(TextRow(elsewhere, "Gone."),)))
    assert write_build_pages(build, planet=small_planet()).unused_texts == (elsewhere,)


def test_the_command_reports_what_it_cannot_do(tmp_path: Path,
                                               capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["history", "pages", str(tmp_path)]) == 1
    assert "Pages not written" in capsys.readouterr().err
    build, _ = write_fixture(tmp_path / "a.history")
    assert main(["history", "pages", str(build)]) == 1  # no planet build to read the radius
    assert "Pages not written" in capsys.readouterr().err


def test_the_command_writes_a_part(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from history_knowledge_world import make_world, write_planet, write_world

    world = make_world()
    build = write_world(world, tmp_path / "world.history",
                        write_planet(world, tmp_path / "planet"))
    part = tmp_path / "part"
    args = ["history", "pages", str(build), "--output", str(part)]
    assert main([*args, "--only", "town", "--near", f"{world.ids['h']},50"]) == 0
    assert capsys.readouterr().out == (f"Pages written: {part} (1 files written, 0 unchanged, "
                                       "0 removed)\n")
    assert [p.relative_to(part).as_posix() for p in part.rglob("*.md")] == [
        page_path(world.ids["h"])]
    home = part / page_path(world.ids["h"])
    assert not LINK.findall(home.read_text(encoding="utf-8"))  # there is no other page
    assert main([*args, "--near", f"{world.ids['h']},50"]) == 0  # its founding, an order
    assert "(3 files written, 0 unchanged, 0 removed)" in capsys.readouterr().out
    links = LINK.findall(home.read_text(encoding="utf-8"))
    assert links and all((home.parent / target).is_file() for target in links)
    for wrong, problem in ((["--only", "towns"], "neither an identity nor a kind"),
                           (["--near", "10,30"], "lon,lat,km"),
                           (["--near", f"{world.ids['h']},far"], "number of km")):
        assert main([*args, *wrong]) == 1
        assert problem in capsys.readouterr().err
    assert not (part / "index.md").exists()


# Templates and words


def test_every_kind_has_templates_and_every_set_ends_in_a_tier_that_always_fits() -> None:
    events = {kind.value for kind in EventKind} | set(PLANNED_EVENT_KINDS)
    assert set(EVENT_SENTENCES) == events == set(EVENT_TITLES)
    assert set(ENTITY_SENTENCES) == {kind.value for kind in EntityKind} == set(KIND_PLURALS)
    for kind, tiers in EVENT_SENTENCES.items():
        assert tiers[-1] and all(t.needs == {"date:start"} for t in tiers[-1]), kind
    for kind, tiers in (*EVENT_TITLES.items(), *RUNNING_TITLES.items()):
        assert all(not t.needs for t in tiers[-1]), kind
    for kind, tiers in ENTITY_SENTENCES.items():
        assert all(t.needs <= {"self", "date:born"} for t in tiers[-1]), kind
    for predicate in Predicate:
        assert predicate in SUBJECT_LABELS
        assert predicate in PRESENT
        assert f"{predicate}/set" in CHANGE and f"{predicate}/end" in CHANGE
        assert (predicate in OBJECT_LABELS) == (predicate in PRESENT_ABOUT)
        assert predicate in OBJECT_LABELS or predicate in (Predicate.STATE, Predicate.NAMED)
    assert all(f"state/{value}" in PRESENT for value in STATE_WORDS)
    assert all(lever in EFFECTS for lever in Lever)


def test_variants_are_drawn_by_hash_from_the_first_tier_that_fits() -> None:
    tiers = EVENT_SENTENCES[EventKind.SACK]
    full = {"attacker": (Identity("kingdom", "a"),), "target": (Identity("town", "b"),),
            "date:start": "{date:start}"}
    drawn = {choose(tiers, full, generated("event", 1, cell_of(n, 0)), 0, 7).text
             for n in range(60)}
    assert drawn == {template.text for template in tiers[0] if template.needs <= set(full)}
    assert len(drawn) == 3
    alone = {"target": (Identity("town", "b"),), "date:start": "{date:start}"}
    chosen = choose(tiers, alone, Identity("event", "x"), 0, 7)
    assert chosen.text == "{target} was sacked {date:start}."
    once = choose(tiers, full, Identity("event", "x"), 0, 7)
    assert choose(tiers, full, Identity("event", "x"), 0, 7) == once
    assert once.fill(full).count("{") == 3


def test_tokens_and_templates_refuse_what_does_not_resolve() -> None:
    assert parse_text("{town-ab:plain} fell {date:start}.")[1] == " fell "
    for bad in ("{town}", "{town-ab:bold}", "{date:soon}", "a } b", "{date}"):
        with pytest.raises(TextError):
            parse_text(bad)
    with pytest.raises(TextError):
        Template("{target:loud} fell.")
    with pytest.raises(TextError):
        Template("{target} fell").fill({})
    joined = Template("{member} met.").fill(
        {"member": (Identity("kingdom", "a"), Identity("kingdom", "b"), Identity("kingdom", "c"))})
    assert joined == "{kingdom-a}, {kingdom-b} and {kingdom-c} met."


def test_dates_in_words_show_their_precision() -> None:
    assert date_words(_at(1340)) == "in the 14th century, about 1340"
    assert date_words(_at(1400)) == "in the 14th century, about 1400"
    assert date_words(_at(2101)) == "in the 22nd century"  # the whole of it
    assert date_words(_at(2102)) == "in the 22nd century, about 2102"
    assert short_date(_at(2101)) == "22nd century"
    assert date_words(_at(1113)) == "in the 12th century, about 1113"
    assert date_words(_at(1343, precision=Precision.DECADE)) == "in the 1340s, about 1343"
    assert date_words(_at(1340, precision=Precision.YEAR)) == "in 1340"
    assert date_words(_at(1340, 187)) == "on day 187 of 1340"
    assert short_date(_at(1340, 187)) == "1340, day 187"
    assert short_date(_at(1340)) == "about 1340"


def test_no_event_of_a_real_history_is_told_without_its_names() -> None:
    """Every event the real step writes on the synthetic world (100 to 1500, its faiths
    resolved as a build resolves them) is titled and told by a template that reads one of
    the roles its row names: the rules' roles and the templates agree."""
    from history_ground import synthetic_ground

    from map_maker.history.application.build import resolved_scenario
    from map_maker.history.domain.names import NAMES_STAGE
    from map_maker.history.domain.state import Snapshot
    from map_maker.history.domain.text import EVENT_SENTENCES, EVENT_TITLES, PAGES_STAGE, choose
    from map_maker.history.pipeline import pages, step
    from map_maker.history.pipeline.world import World
    from map_maker.terrain.domain.seeds import stage_seed

    ground = synthetic_ground()
    scenario = resolved_scenario(Scenario("synthetic"))
    world = World.of(ground, scenario)
    snapshot = Snapshot.empty(0)
    centuries: list[pages.CenturyRows] = []
    for year in range(100, 1600, 100):
        work = step.century(snapshot, world, scenario, year)
        assert work.snapshot is not None
        snapshot, century = work.snapshot, work.century()
        centuries.append(pages.CenturyRows(year, century.entities, century.events,
                                           century.facts))
    radius = ground.mesh.radius_m / 1000
    names = pages.naming(scenario, (e for c in centuries for e in c.entities),
                         (f for c in centuries for f in c.facts),
                         stage_seed(scenario.seed, NAMES_STAGE), radius)
    book = pages.Book(centuries, names, named=(), texts={},
                      seed=stage_seed(scenario.seed, PAGES_STAGE),
                      days_per_year=scenario.calendar.days_per_year, radius_km=radius)
    kinds: set[EventKind] = set()
    unnamed: list[str] = []
    for century in centuries:
        for event in century.events:
            kinds.add(event.kind)
            roles = {p.role for p in event.who}
            if not roles:
                continue
            values = book._event_values(event)  # pyright: ignore[reportPrivateUsage]
            for table, number in ((EVENT_TITLES, 4000), (EVENT_SENTENCES, 0)):
                template = choose(table[event.kind], values, event.id, number, book._seed)  # pyright: ignore[reportPrivateUsage]
                if not set(template.needs) & (roles | {"all"}):
                    unnamed.append(f"{event.kind} {sorted(roles)}: {template.text}")
    assert unnamed == []
    assert {EventKind.SACK, EventKind.PROVINCE_ROSE, EventKind.ABSORBED, EventKind.UNION,
            EventKind.COURT_CONVERTED, EventKind.RAID, EventKind.LEAGUE_FORMED} <= kinds
