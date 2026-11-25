# pyright: reportUnknownMemberType=false
"""Geology recipe version 3: sea profiles, drawn ranges, rivers and lakes (ADR-0181)."""

import json
from dataclasses import replace
from math import pi
from pathlib import Path
from typing import Any, cast

import pytest
from geology_structures import (
    ASHPEAKS,
    BROOK,
    EXAMPLES,
    MIRRORMERE,
    SILVERRUN,
    example_recipe,
    full_recipe,
)
from jsonschema import Draft202012Validator, ValidationError
from referencing import Registry, Resource

from map_maker.terrain.adapters import world_geology as files
from map_maker.terrain.adapters.build_identity import canonical_json
from map_maker.terrain.domain.sea_floor import SeaProfile
from map_maker.terrain.domain.world_geology import (
    NOT_BUILT_YET,
    follow_world,
    refuse_unbuilt,
    unbuilt_parts,
)
from map_maker.terrain.domain.world_structures import DrawnRiver, river_outlets

ROOT = Path(__file__).parents[1]


def validator() -> Draft202012Validator:
    schemas = [
        json.loads((ROOT / "schemas/world" / name).read_text(encoding="utf-8"))
        for name in ("project-v1.schema.json", "geology-v3.schema.json")
    ]
    registry = Registry[Any]().with_resources(
        (schema["$id"], Resource.from_contents(schema)) for schema in schemas
    )
    Draft202012Validator.check_schema(schemas[1])
    return Draft202012Validator(schemas[1], registry=registry)


def document() -> dict[str, Any]:
    return cast(dict[str, Any], json.loads(canonical_json(files.geology_document(full_recipe()))))


# Sea profiles


def test_a_blank_sea_profile_is_automatic_and_any_setting_or_number_is_not() -> None:
    assert SeaProfile().automatic and SeaProfile().setting == "automatic"
    assert not SeaProfile("deep-basin").automatic
    assert not SeaProfile(transition_km=200).automatic


@pytest.mark.parametrize("field,value,message", [
    ("floor_depth_m", 19.9, "Floor depth must be blank or 20-7,000 m."),
    ("floor_depth_m", 7001, "Floor depth must be blank or 20-7,000 m."),
    ("shelf_width_km", -1, "Shelf width must be blank or 0-1,000 km."),
    ("slope_length_km", 9, "Slope length must be blank or 10-800 km."),
    ("relief_m", 2001, "Relief must be blank or 0-2,000 m."),
    ("transition_km", float("nan"), "Transition must be blank or 10-1,000 km."),
    ("relief_m", True, "Relief must be blank or 0-2,000 m."),
])
def test_sea_numbers_are_blank_or_in_range(field: str, value: object, message: str) -> None:
    with pytest.raises(ValueError) as error:
        SeaProfile(**{field: value})  # pyright: ignore[reportArgumentType]
    assert str(error.value) == message


def test_sea_settings_are_named_and_shelf_seas_stay_shallow() -> None:
    with pytest.raises(ValueError, match=r"^Unknown sea setting\.$"):
        SeaProfile(cast(Any, "lagoon"))
    assert SeaProfile("shelf-sea", 200).floor_depth_m == 200
    assert SeaProfile("marginal-basin", 7000, 0, 10, 0, 10).shelf_width_km == 0
    with pytest.raises(ValueError, match="shelf sea's floor must be 20-200 m deep"):
        SeaProfile("shelf-sea", 201)


# Drawn structures, alone


def test_range_crests_default_lower_at_the_ends() -> None:
    assert ASHPEAKS.crests_m == (3000.0, 4200.0, 2000.0)
    four = replace(ASHPEAKS, vertices=((0, 0), (1, 0), (2, 0), (3, 0)), crest_m=(None,) * 4)
    assert four.crests_m == (2000.0, 3000.0, 3000.0, 2000.0)


@pytest.mark.parametrize("change,message", [
    ({"id": "ridge-ash"}, "Range ID must start with range-"),
    ({"id": "range-"}, "Range ID must start with range-"),
    ({"name": " "}, "Range name needs 1-256 non-blank characters."),
    ({"vertices": ((150.0, 80.0),), "crest_m": (None,)},
     "Ashpeaks: a range needs 2-64 vertices at least 100 km apart."),
    ({"vertices": tuple((150.0 + i, 80.0) for i in range(65)), "crest_m": (None,) * 65},
     "Ashpeaks: a range needs 2-64 vertices at least 100 km apart."),
    ({"vertices": ((150.0, 80.0), (150.0, 80.0), (170.0, 85.0))},
     "Ashpeaks: a range needs 2-64 vertices at least 100 km apart."),
    ({"crest_m": (3000.0, None)},
     "Ashpeaks: give one crest height per vertex (blank for the default)."),
    ({"crest_m": (299.0, None, None)}, "Ashpeaks: crest heights must be blank or 300-9,000 m."),
    ({"crest_m": (9001.0, None, None)}, "Ashpeaks: crest heights must be blank or 300-9,000 m."),
    ({"width_km": 0.5}, "Ashpeaks: a range's width must be 1-800 km."),
    ({"width_km": 801.0}, "Ashpeaks: a range's width must be 1-800 km."),
    ({"foreland": "up"}, "Ashpeaks: the foreland side must be left, right or none."),
])
def test_range_fields_are_checked(change: dict[str, object], message: str) -> None:
    with pytest.raises(ValueError) as error:
        replace(ASHPEAKS, **change)  # pyright: ignore[reportArgumentType]
    assert str(error.value).startswith(message)


@pytest.mark.parametrize("change,message", [
    ({"id": "stream-x"}, "River ID must start with river-"),
    ({"vertices": ((150.0, 90.0),)}, "Silverrun: a river needs 2-256 points."),
    ({"vertices": tuple((150.0 + i / 10, 90.0) for i in range(257))},
     "Silverrun: a river needs 2-256 points."),
    ({"vertices": ((150.0, 90.0), (150.0, 90.0), (160.0, 95.0))},
     "Silverrun: neighbouring river points must differ."),
])
def test_river_fields_are_checked(change: dict[str, object], message: str) -> None:
    with pytest.raises(ValueError) as error:
        replace(SILVERRUN, **change)  # pyright: ignore[reportArgumentType]
    assert str(error.value).startswith(message)


@pytest.mark.parametrize("change,message", [
    ({"id": "pond-x"}, "Lake ID must start with lake-"),
    ({"vertices": ((175.0, 90.0), (178.0, 90.0))}, "Mirrormere: a lake needs 3-128 distinct"),
    ({"vertices": ((175.0, 90.0), (178.0, 90.0), (178.0, 93.0), (175.0, 90.0))},
     "Mirrormere: a lake needs 3-128 distinct points; do not repeat the first point."),
    ({"always_full": 1}, "Mirrormere: always full is yes or no."),
])
def test_lake_fields_are_checked(change: dict[str, object], message: str) -> None:
    with pytest.raises(ValueError) as error:
        replace(MIRRORMERE, **change)  # pyright: ignore[reportArgumentType]
    assert str(error.value).startswith(message)
    assert len(replace(MIRRORMERE, vertices=tuple((i, i * i) for i in range(128))).vertices) == 128


# Drawn structures in a recipe


def test_list_limits_and_unique_ids_and_names() -> None:
    recipe = example_recipe()
    many = tuple(replace(SILVERRUN, id=f"river-{i}", name=f"River {i}",
                         vertices=((20.0 + i, 30.0), (20.0 + i, 31.0))) for i in range(129))
    assert len(replace(recipe, rivers=many[:128]).rivers) == 128
    with pytest.raises(ValueError, match="at most 128 rivers"):
        replace(recipe, rivers=many)
    lakes = tuple(replace(MIRRORMERE, id=f"lake-{i}", name=f"Lake {i}") for i in range(65))
    with pytest.raises(ValueError, match="at most 64 lakes"):
        replace(recipe, lakes=lakes)
    ranges = tuple(replace(ASHPEAKS, id=f"range-{i}", name=f"Range {i}") for i in range(65))
    with pytest.raises(ValueError, match="at most 64 ranges"):
        replace(recipe, ranges=ranges)
    with pytest.raises(ValueError, match="Range IDs must be unique"):
        replace(recipe, ranges=(ASHPEAKS, replace(ASHPEAKS, name="Other")))
    with pytest.raises(ValueError, match="Lake names must be unique"):
        replace(recipe, lakes=(MIRRORMERE, replace(MIRRORMERE, id="lake-2", name="MIRRORMERE")))


@pytest.mark.parametrize("vertices,match", [
    (((5.0, 90.0), (15.0, 90.0)), "anchor/latitude is outside the world frame"),
    (((150.0, 9.0), (160.0, 20.0)), "anchor/latitude is outside the world frame"),
    (((360.0, 90.0), (170.0, 90.0)), "at most half the world"),
    (((360.0, 90.0), (500.0, 90.0), (700.0, 90.0), (740.0, 90.0)), "more than one world width"),
])
def test_structures_are_placed_like_provinces(
    vertices: tuple[tuple[float, float], ...], match: str
) -> None:
    with pytest.raises(ValueError, match=match):
        replace(example_recipe(), rivers=(replace(SILVERRUN, vertices=vertices),))
    # Unwrapped across the longitude seam is fine.
    seam = replace(SILVERRUN, vertices=((365.0, 90.0), (375.0, 92.0)))
    assert replace(example_recipe(), rivers=(seam,)).rivers == (seam,)


def test_range_vertices_lie_at_least_100_km_apart() -> None:
    # 6,500 km radius over 360 frame units: 0.8 units of latitude is about 91 km.
    close = replace(ASHPEAKS, vertices=((150.0, 80.0), (150.0, 80.8)), crest_m=(None, None))
    with pytest.raises(ValueError) as error:
        replace(example_recipe(), ranges=(close,))
    assert str(error.value) == "Ashpeaks: a range needs 2-64 vertices at least 100 km apart."
    apart = replace(close, vertices=((150.0, 80.0), (150.0, 81.0)))
    assert replace(example_recipe(), ranges=(apart,)).ranges == (apart,)


def test_a_river_may_end_on_another_but_never_in_a_loop() -> None:
    recipe = full_recipe()
    assert river_outlets(recipe.rivers, recipe.world.frame) == {
        "river-brook": "river-silverrun", "river-silverrun": None,
    }
    # Silverrun led on to end at Brook's source: each now ends on the other.
    back = replace(SILVERRUN, vertices=((150.0, 90.0), (160.0, 95.0), (170.0, 100.0),
                                        (165.0, 110.0)))
    with pytest.raises(ValueError) as error:
        replace(recipe, rivers=(BROOK, back))
    assert str(error.value) == (
        "Brook ends on Silverrun, which leads back to Brook; a river cannot flow into itself."
    )
    # A longer loop: A -> B -> C -> A.
    a = DrawnRiver("river-a", "A", ((100.0, 50.0), (104.0, 50.0), (108.0, 50.0)))
    b = DrawnRiver("river-b", "B", ((105.0, 60.0), (110.0, 60.0), (104.0, 50.0)))
    c = DrawnRiver("river-c", "C", ((100.0, 60.0), (105.0, 60.0)))
    loop = replace(a, vertices=(*a.vertices, (100.0, 60.0)))
    assert river_outlets((a, b, c), recipe.world.frame) == {
        "river-a": None, "river-b": "river-a", "river-c": "river-b",
    }
    with pytest.raises(ValueError, match="A ends on C, which leads back to A"):
        replace(recipe, rivers=(loop, b, c))


def test_mouths_join_within_a_kilometre_of_a_line() -> None:
    frame = example_recipe().world.frame
    unit_km = frame.radius_km * pi / frame.height  # km per frame unit north
    # 0.9 km south of Silverrun's middle point; 1.5 km south is 1.34 km from its line.
    near = DrawnRiver("river-n", "N", ((160.0, 120.0), (160.0, 95.0 + 0.9 / unit_km)))
    far = replace(near, vertices=((160.0, 120.0), (160.0, 95.0 + 1.5 / unit_km)))
    assert river_outlets((SILVERRUN, near), frame) == {
        "river-silverrun": None, "river-n": "river-silverrun",
    }
    assert river_outlets((SILVERRUN, far), frame) == {"river-silverrun": None, "river-n": None}


def test_following_an_edited_world_keeps_seas_and_structures() -> None:
    recipe = full_recipe()
    renamed = replace(recipe.world, name="Renamed shores")
    moved = follow_world(recipe, renamed)
    assert moved.world == renamed
    assert (moved.sea, moved.provinces, moved.ranges, moved.rivers, moved.lakes) == (
        recipe.sea, recipe.provinces, recipe.ranges, recipe.rivers, recipe.lakes
    )


# Reading and writing


def test_every_kind_round_trips_through_bytes_and_files(tmp_path: Path) -> None:
    recipe = full_recipe()
    raw = canonical_json(files.geology_document(recipe))
    assert files.geology_from_bytes(raw) == recipe
    path = tmp_path / "full.geology.json"
    digest = files.write_geology(recipe, path, None)
    read, read_digest = files.read_geology(path)
    assert read == recipe and read_digest == digest
    assert files.write_geology(read, path, digest) == digest
    assert path.read_bytes() == raw


def test_version_2_is_refused_with_the_conversion_named() -> None:
    old = document()
    old["version"] = 2
    named = r"is version 2\..*'Converting a version 2 recipe' in docs/world-geology\.md"
    with pytest.raises(ValueError, match=named):
        files.geology_from_bytes(canonical_json(old))


@pytest.mark.parametrize("sea", [None, "absent"])
def test_the_ocean_default_is_required(sea: str | None) -> None:
    value = document()
    if sea is None:
        value["sea"] = None
    else:
        del value["sea"]
    with pytest.raises(ValueError, match=r"^The recipe needs an ocean default sea profile\.$"):
        files.geology_from_bytes(canonical_json(value))


# Schema and domain agree


def test_schema_accepts_the_examples_and_a_recipe_with_every_kind() -> None:
    check = validator()
    for path in sorted(EXAMPLES.glob("*.geology.json")):
        check.validate(json.loads(path.read_text(encoding="utf-8")))
        files.read_geology(path)
    check.validate(document())


def _set(path: tuple[str | int, ...], value: object) -> dict[str, Any]:
    value_document = document()
    holder: Any = value_document
    for key in path[:-1]:
        holder = holder[key]
    if value is _DELETE:
        del holder[path[-1]]
    else:
        holder[path[-1]] = value
    return value_document


_DELETE = object()


@pytest.mark.parametrize("path,value", [
    (("version",), 2),
    (("sea", "setting"), "lagoon"),
    (("sea", "floor_depth_m"), 10),
    (("sea", "transition_km"), 1001),
    (("sea", "relief_m"), _DELETE),
    (("provinces", 0, "sea", "shelf_width_km"), -1),
    (("provinces", 0, "sea"), _DELETE),
    (("ranges", 0, "id"), "ridge-ashpeaks"),
    (("ranges", 0, "crest_m", 1), 9001),
    (("ranges", 0, "width_km"), 0),
    (("ranges", 0, "foreland"), "up"),
    (("ranges", 0, "vertices"), [[150.0, 80.0]]),
    (("rivers", 0, "vertices"), [[165.0, 110.0]]),
    (("rivers", 0, "name"), " "),
    (("lakes", 0, "vertices"), [[175.0, 90.0], [178.0, 90.0]]),
    (("lakes", 0, "vertices", 3), [175.0, 90.0]),
    (("lakes", 0, "always_full"), "yes"),
    (("lakes", 0, "extra"), 1),
    (("defaults", 0, "profile", "landform"),
     {"character": "plain", "elevation_m": 250.0, "relief_m": 100.0, "transition_km": 50.0,
      "orientation_deg": 0.0}),
])
def test_schema_and_reader_refuse_the_same_documents(
    path: tuple[str | int, ...], value: object
) -> None:
    bad = _set(path, value)
    with pytest.raises(ValidationError):
        validator().validate(bad)
    with pytest.raises(ValueError):
        files.geology_from_bytes(canonical_json(bad))


def test_what_the_schema_cannot_check_the_domain_does() -> None:
    # One crest height per vertex, spacing in kilometres and river loops.
    for path, value in (
        (("ranges", 0, "crest_m"), [3000.0, None]),
        (("ranges", 0, "vertices"), [[150.0, 80.0], [150.0, 80.5], [151.0, 85.0]]),
        (("rivers", 1, "vertices"), [[150.0, 90.0], [160.0, 95.0], [170.0, 100.0],
                                     [165.0, 110.0]]),
    ):
        bad = _set(path, value)
        validator().validate(bad)
        with pytest.raises(ValueError):
            files.geology_from_bytes(canonical_json(bad))


# What the planet cannot build yet


def test_only_automatic_seas_and_empty_lists_are_buildable() -> None:
    recipe = example_recipe()
    refuse_unbuilt(None)
    refuse_unbuilt(recipe)
    first = recipe.provinces[0]
    refuse_unbuilt(replace(recipe, provinces=(replace(first, sea=SeaProfile()),
                                              *recipe.provinces[1:])))
    assert unbuilt_parts(full_recipe()) == (
        "authored sea floors (2)", "drawn ranges (1)", "drawn rivers (2)", "drawn lakes (1)",
    )
    with pytest.raises(ValueError) as error:
        refuse_unbuilt(replace(recipe, lakes=(MIRRORMERE,), rivers=(BROOK, SILVERRUN)))
    assert str(error.value) == (
        "This version cannot yet build drawn rivers (2) or drawn lakes (1). Remove them from "
        "the geology recipe, or build with a version that supports them."
    )
    assert {"sea floors", "ranges", "rivers", "lakes"} == NOT_BUILT_YET


def test_a_kind_withdrawn_from_the_refusal_is_built(monkeypatch: pytest.MonkeyPatch) -> None:
    from map_maker.terrain.domain import world_geology

    monkeypatch.setattr(world_geology, "NOT_BUILT_YET", NOT_BUILT_YET - {"lakes"})
    assert unbuilt_parts(replace(example_recipe(), lakes=(MIRRORMERE,))) == ()
    assert unbuilt_parts(full_recipe())[-1] == "drawn rivers (2)"


def test_landforms_no_longer_carry_feature_size_or_direction() -> None:
    path = EXAMPLES / "landform-world.geology.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    landforms = [
        holder["profile"]["landform"]
        for holder in (*value["defaults"], *value["provinces"])
        if holder["profile"]["landform"] is not None
    ]
    assert len(landforms) == 5
    assert all(set(lf) == {"character", "elevation_m", "relief_m", "transition_km"}
               for lf in landforms)
    assert files.read_geology(path)[0].provinces[0].profile.landform is not None
