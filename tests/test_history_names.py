"""Names: sound sets, the formula, lookup by identity and patterns (LW-C1, ADR-0165)."""

import json
from collections import Counter
from math import sqrt
from pathlib import Path

import pytest

from map_maker.cli import main
from map_maker.history.adapters.scenario_files import ScenarioFileError, scenario_from_bytes
from map_maker.history.domain.ids import Cell, Identity, generated
from map_maker.history.domain.names import (
    NAMES_STAGE,
    NameRow,
    Pattern,
    SoundSet,
    check_patterns,
)
from map_maker.history.domain.record import Origin
from map_maker.history.domain.scenario import SCHEMA
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.sounds import DEFAULT_SOUND_SETS, generated_sound_set
from map_maker.history.pipeline.names import Named, Names, generate, sample
from map_maker.terrain.domain.seeds import stage_seed

SEED = stage_seed(20261118, NAMES_STAGE)
RADIUS_KM = 6000.0
RIVER, STONE = DEFAULT_SOUND_SETS[0], DEFAULT_SOUND_SETS[1]
LOW, HILL = Identity.parse("people-lowlanders"), Identity.parse("people-hill-folk")
TOWN = generated("town", 412, Cell(12, 2, 609, 3353))
OTHER_TOWN = generated("town", 500, Cell(12, 2, 610, 3353))
HOUSE = generated("house", 700, Cell(12, 2, 609, 3353))
HERE = Point(58.38, 24.98)


def ids(kind: str, count: int) -> list[Identity]:
    return [generated(kind, 0, Cell(0, 0, 0, 0), n) for n in range(count)]


def book(named: list[Named], overrides: tuple[NameRow, ...] = (),
         history: tuple[NameRow, ...] = (), **sounds: SoundSet) -> Names:
    peoples = {LOW: RIVER, HILL: STONE} | {Identity("people", k.replace("_", "-")): s
                                          for k, s in sounds.items()}
    return Names(peoples, named, SEED, RADIUS_KM, overrides=overrides, history=history)


# The gate: a name is the same on every call.


def test_a_name_is_the_same_on_every_call() -> None:
    first = [generate(identity, RIVER, "town", SEED) for identity in ids("town", 50)]
    assert [generate(identity, RIVER, "town", SEED) for identity in ids("town", 50)] == first
    assert len(set(first)) > 45  # identities give different names
    assert generate(TOWN, RIVER, "town", SEED, attempt=1) != generate(TOWN, RIVER, "town", SEED)
    assert generate(TOWN, RIVER, "town", SEED + 1) != generate(TOWN, RIVER, "town", SEED)
    names = book([Named(TOWN, LOW, 412, HERE)])
    assert names.lookup(TOWN, None, 900) == names.lookup(TOWN, None, 900)
    assert book([Named(TOWN, LOW, 412, HERE)]).lookup(TOWN, HILL, 2000) == names.lookup(
        TOWN, None, 900)
    assert names.lookup(TOWN, None, 900) == generate(TOWN, RIVER, "town", SEED)


def test_the_kind_or_a_finer_key_chooses_the_endings() -> None:
    houses = {generate(identity, RIVER, "house", SEED) for identity in ids("house", 40)}
    assert all(name.startswith("House ") for name in houses)
    lakes = SoundSet(Identity.parse("sounds-lakes"), ("b", "d"), ("a", "o"), ("n",),
                     ("OV", "OVC"), (1, 2), {"lake": ("Lake {name}",)})
    assert generate(TOWN, lakes, "lake", SEED).startswith("Lake ")
    assert not generate(TOWN, lakes, "town", SEED).startswith("Lake ")  # bare stem
    named = book([Named(TOWN, Identity.parse("people-lake-folk"), 412, HERE, endings="lake")],
                 lake_folk=lakes)
    assert named.lookup(TOWN, None, 900).startswith("Lake ")


# The gate: an override wins.


def test_an_override_wins() -> None:
    overrides = (NameRow(TOWN, "Silverford"),
                 NameRow(TOWN, "Argentum", by=HILL, start=1300, until=1700))
    history = (NameRow(TOWN, "Old Ford", by=LOW, origin=Origin.GENERATED),)
    names = book([Named(TOWN, LOW, 412, HERE)], overrides, history)
    assert names.lookup(TOWN, None, 900) == "Silverford"
    assert names.lookup(TOWN, LOW, 900) == "Silverford"
    assert names.lookup(TOWN, HILL, 1500) == "Argentum"
    assert names.lookup(TOWN, HILL, 1700) == "Silverford"  # until is exclusive


def test_names_inside_history_come_before_the_formula() -> None:
    formula = generate(TOWN, RIVER, "town", SEED)
    history = (NameRow(TOWN, "Redwall", by=LOW, start=1340, origin=Origin.GENERATED),
               NameRow(TOWN, "Kragdun", by=HILL, origin=Origin.GENERATED))
    names = book([Named(TOWN, LOW, 412, HERE)], history=history)
    assert names.lookup(TOWN, None, 1339) == formula
    assert names.lookup(TOWN, None, 1340) == "Redwall"
    assert names.lookup(TOWN, HILL, 1000) == "Kragdun"  # the reader's people's own name
    assert names.lookup(TOWN, Identity.parse("people-sea"), 1000) == formula  # the namer's


# The gate: a pattern follows a rename of what it refers to.


def test_a_pattern_follows_a_rename_of_what_it_refers_to() -> None:
    history = (NameRow(HOUSE, f"House of {{{TOWN}}}", by=LOW, origin=Origin.GENERATED),)
    named = [Named(TOWN, LOW, 412, HERE), Named(HOUSE, LOW, 700, HERE)]
    before = book(named, history=history)
    assert before.lookup(HOUSE, None, 900) == f"House of {generate(TOWN, RIVER, 'town', SEED)}"
    renamed = book(named, (NameRow(TOWN, "Silverford"),), history)
    assert renamed.lookup(HOUSE, None, 900) == "House of Silverford"
    dated = book(named, (NameRow(TOWN, "Ashby", start=1200),), history)
    assert dated.lookup(HOUSE, LOW, 1250) == "House of Ashby"
    own = book(named, (NameRow(HOUSE, "The Grey Lords"), NameRow(TOWN, "Silverford")), history)
    assert own.lookup(HOUSE, None, 900) == "The Grey Lords"  # overridden itself


def test_a_persons_family_name_follows_a_rename_of_the_family() -> None:
    person, family = ids("person", 1)[0], ids("family", 1)[0]
    named = [Named(person, LOW, 900, family=family), Named(family, LOW, 850)]
    given = generate(person, RIVER, "person", SEED)
    assert book(named).lookup(person, None, 950) == (
        f"{given} {generate(family, RIVER, 'family', SEED)}")
    assert book(named, (NameRow(family, "Smith"),)).lookup(person, None, 950) == f"{given} Smith"
    with pytest.raises(ValueError, match="Only a person has a family"):
        Named(TOWN, LOW, 900, family=family)


# The gate: no cycle in patterns.


def test_a_name_cannot_refer_to_itself_or_close_a_circle() -> None:
    with pytest.raises(ValueError, match="refers to itself"):
        NameRow(TOWN, f"New {{{TOWN}}}")
    circle = (NameRow(TOWN, f"{{{HOUSE}}} Hall"), NameRow(HOUSE, f"House of {{{OTHER_TOWN}}}"),
              NameRow(OTHER_TOWN, f"Little {{{TOWN}}}", by=HILL, start=2000))
    with pytest.raises(ValueError, match=r"circle: \S+ -> \S+ -> \S+ -> "):
        check_patterns(circle)
    check_patterns(circle[:2])  # a chain is fine
    with pytest.raises(ValueError, match="circle"):
        book([], overrides=circle[:2], history=circle[2:])
    document = {"schema": SCHEMA, "planet": "p",
                "names": [{"id": str(row.id), "name": row.name} for row in circle]}
    with pytest.raises(ScenarioFileError, match="names: Names refer to each other in a circle"):
        scenario_from_bytes(json.dumps(document).encode())


@pytest.mark.parametrize("text", ["{town}", "a {", "b }", "{}", "{Town-X}"])
def test_a_pattern_refers_only_by_identity(text: str) -> None:
    with pytest.raises(ValueError):
        Pattern.parse(text)


# The gate: names of one kind and people do not repeat within the distance.

TINY = SoundSet(Identity.parse("sounds-tiny"), ("b", "d"), ("a",), ("n",), ("OV", "OVC"), (2, 2))


def test_names_of_one_kind_and_people_do_not_repeat_within_the_distance() -> None:
    towns = ids("town", 12)
    near = [Named(town, LOW, 100 + n, Point(10.0 + 0.5 * n, 0.0)) for n, town in enumerate(towns)]
    names = book(near, tiny_folk=TINY)
    tiny = [Named(town, Identity.parse("people-tiny-folk"), 100, Point(10.0 + n, 0.0))
            for n, town in enumerate(towns)]
    small = book(tiny, tiny_folk=TINY)
    drawn = [small.lookup(town, None, 3000) for town in towns]
    assert len(set(drawn)) == len(drawn)  # 12 within 1,500 km, from a set of 16 names
    unchecked = [generate(town, TINY, "town", SEED) for town in towns]
    assert len(set(unchecked)) < len(unchecked)  # the formula alone would repeat
    far = [Named(town, Identity.parse("people-tiny-folk"), 100, Point(-170.0 + 30.0 * n, 0.0))
           for n, town in enumerate(towns)]
    assert [book(far, tiny_folk=TINY).lookup(t, None, 3000) for t in towns] == unchecked
    assert len({names.lookup(town, None, 3000) for town in towns}) == len(towns)


def test_a_later_thing_never_renames_an_older_one() -> None:
    towns = ids("town", 10)
    folk = Identity.parse("people-tiny-folk")
    older = [Named(town, folk, 100 + n, Point(0.0, 0.0)) for n, town in enumerate(towns[:6])]
    before = book(older, tiny_folk=TINY)
    after = book([*older, *(Named(t, folk, 900, Point(0.0, 0.0)) for t in towns[6:])],
                 tiny_folk=TINY)
    assert [after.lookup(t, None, 3000) for t in towns[:6]] == [
        before.lookup(t, None, 3000) for t in towns[:6]]
    assert len({after.lookup(t, None, 3000) for t in towns}) == 10


def test_another_people_or_kind_may_share_a_name() -> None:
    folk, kin = Identity.parse("people-tiny-folk"), Identity.parse("people-tiny-kin")
    towns, sites = ids("town", 10), ids("site", 10)
    named = [*(Named(t, folk, 100, Point(0.0, 0.0)) for t in towns),
             *(Named(t, kin, 100, Point(0.0, 0.0)) for t in sites)]
    names = book(named, tiny_folk=TINY, tiny_kin=TINY)
    shown = [names.lookup(t, None, 3000) for t in (*towns, *sites)]
    assert len(set(shown[:10])) == 10 and len(set(shown[10:])) == 10
    assert set(shown[:10]) & set(shown[10:])


def test_a_set_too_small_for_its_things_is_refused() -> None:
    one = SoundSet(Identity.parse("sounds-one"), ("b",), ("a",), (), ("OV",), (2, 2))
    folk = Identity.parse("people-one-folk")
    names = book([Named(t, folk, 100, HERE) for t in ids("town", 2)], one_folk=one)
    with pytest.raises(ValueError, match="needs more sounds"):
        names.lookup(ids("town", 2)[1], None, 3000)


def test_a_thing_nobody_named_has_no_formula_name() -> None:
    with pytest.raises(LookupError, match="no people that named it"):
        book([]).lookup(TOWN, None, 900)
    assert book([], (NameRow(TOWN, "Silverford"),)).lookup(TOWN, None, 900) == "Silverford"


# Sound sets: six defaults that read differently, and a drawn set for a people.


def bigrams(names: tuple[str, ...]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for name in names:
        word = name.lower().replace(" ", "")
        counts.update(word[i:i + 2] for i in range(len(word) - 1))
    return counts


def cosine(a: Counter[str], b: Counter[str]) -> float:
    dot = sum(a[key] * b[key] for key in a.keys() & b.keys())
    return dot / sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values()))


def test_the_six_default_sets_read_differently() -> None:
    assert len({sounds.id for sounds in DEFAULT_SOUND_SETS}) == 6
    profiles = [bigrams(sample(s, "town", 200, SEED) + sample(s, "person", 200, SEED))
                for s in DEFAULT_SOUND_SETS]
    alike = max(cosine(a, b) for n, a in enumerate(profiles) for b in profiles[n + 1:])
    assert alike < 0.6  # 0.54 at most (sun and ash)
    for sounds in DEFAULT_SOUND_SETS:
        for kind in ("town", "kingdom", "house", "family", "person"):
            assert kind in sounds.endings, (sounds.id, kind)


def test_a_sample_is_whole_and_without_repeats() -> None:
    for sounds in DEFAULT_SOUND_SETS:
        for kind in ("town", "kingdom", "house", "person"):
            names = sample(sounds, kind, 40, SEED)
            assert len(names) == 40 and len(set(names)) == 40
            assert all("{" not in name and name.split()[-1][0].isupper() for name in names)
            assert all(len(word) <= 20 for name in names for word in name.split())
    assert all(len(name.split()) == 2 for name in sample(RIVER, "person", 40, SEED))


def test_a_drawn_set_is_fixed_by_its_people_and_seed() -> None:
    identity = Identity.parse("sounds-people-lowlanders")
    first = generated_sound_set(identity, LOW, SEED)
    assert generated_sound_set(identity, LOW, SEED) == first
    assert generated_sound_set(identity, HILL, SEED) != first
    assert generated_sound_set(identity, LOW, SEED + 1) != first
    assert all(first.endings_of(kind) for kind in ("town", "kingdom", "house", "person"))
    names = sample(first, "town", 40, SEED)
    assert len(set(names)) == 40


# The scenario carries sound sets.


def scenario(**changes: object) -> bytes:
    return json.dumps({"schema": SCHEMA, "planet": "p", **changes}).encode()


RACES = [{"id": "race-humans", "peoples": [{"id": "people-lowlanders"},
                                           {"id": "people-hill-folk", "sounds": "sounds-stone"},
                                           {"id": "people-marsh", "sounds": "sounds-marsh"}]}]
MARSH = {"id": "sounds-marsh", "onsets": ["b", "m", "w"], "vowels": ["a", "e"],
         "codas": ["sh"], "patterns": ["OV", "OVC"], "length": [1, 2],
         "endings": {"town": ["{name}fen"]}}


def test_the_scenario_lists_the_defaults_its_own_sets_and_drawn_ones() -> None:
    stone = {**MARSH, "id": "sounds-stone"}
    resolved = scenario_from_bytes(scenario(races=RACES, sounds=[MARSH, stone]))
    keys = [sounds.id.key for sounds in resolved.sounds]
    assert keys == ["river", "stone", "sun", "leaf", "isle", "ash", "marsh",
                    "people-lowlanders"]
    assert resolved.sounds[1].onsets == ("b", "m", "w")  # in the default's place
    assert [str(p.sounds) for p in resolved.races[0].peoples] == [
        "sounds-people-lowlanders", "sounds-stone", "sounds-marsh"]
    drawn = generated_sound_set(resolved.sounds[-1].id, LOW, SEED)
    assert resolved.sounds[-1] == drawn


SCENARIO_ERRORS = [
    (dict(sounds=[MARSH, MARSH]), "sounds[1].id: sounds-marsh is also defined at sounds[0].id"),
    (dict(races=RACES), "races[0].peoples[2].sounds: sounds-marsh is not a sound set"),
    (dict(races=RACES[:1], sounds=[MARSH, {**MARSH, "id": "sounds-people-lowlanders"}]),
     "races[0].peoples[0].sounds: names no sound set, and sounds-people-lowlanders"),
    (dict(sounds=[{**MARSH, "patterns": ["CVC"]}]), "sounds[0]: A syllable shape is one of"),
    (dict(sounds=[{**MARSH, "length": [3, 1]}]), "sounds[0]: A stem's length"),
    (dict(sounds=[{**MARSH, "onsets": ["B"]}]), "sounds[0]: The onset 'B' must be lower-case"),
    (dict(sounds=[{**MARSH, "endings": {"town": ["fen"]}}]), "must hold {name} once"),
    (dict(sounds=[{**MARSH, "id": "people-marsh"}]), "people-marsh must be of kind 'sounds'"),
    (dict(sounds=[{**MARSH, "length": [1]}]), "sounds[0].length: expected two values"),
    (dict(races=[{"id": "race-x", "peoples": [{"id": "people-y", "sounds": "stone"}]}]),
     "races[0].peoples[0].sounds: Identity 'stone' must be 'kind-key'"),
]


@pytest.mark.parametrize(("changes", "message"), SCENARIO_ERRORS)
def test_a_sound_set_that_cannot_be_honoured_stops_with_its_path(
        changes: dict[str, object], message: str) -> None:
    with pytest.raises(ScenarioFileError) as error:
        scenario_from_bytes(scenario(**changes), "a.scenario.json")
    assert message in str(error.value), str(error.value)


# The command line.


def test_the_command_prints_samples_per_people_and_kind(
        tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "w.scenario.json"
    path.write_bytes(scenario(races=RACES, sounds=[MARSH]))
    assert main(["history", "names", str(path), "--sample", "5"]) == 0
    out = capsys.readouterr().out
    headers = [line for line in out.splitlines() if not line.startswith(" ")]
    assert headers == ["people-lowlanders: sounds-people-lowlanders",
                       "people-hill-folk: sounds-stone", "people-marsh: sounds-marsh",
                       *(f"sounds-{key} (no people)" for key in
                         ("river", "sun", "leaf", "isle", "ash"))]
    assert out.count("  towns: ") == 8 and out.count("  persons: ") == 8
    town_line = out.splitlines()[out.splitlines().index("people-marsh: sounds-marsh") + 1]
    assert town_line.count("fen") == 5
    assert main(["history", "names", str(path), "--sample", "0"]) == 1
    assert "A sample is 1 to 1000 names" in capsys.readouterr().err
