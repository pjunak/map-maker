"""Landform inputs of a geology recipe: strict, canonical and schema-valid."""

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, validate
from referencing import Registry, Resource

from map_maker.terrain.adapters.build_identity import canonical_json
from map_maker.terrain.adapters.world_geology import geology_document, geology_from_bytes
from map_maker.terrain.adapters.world_svg import parse_world_svg
from map_maker.terrain.application.world import propose_group_assignments
from map_maker.terrain.domain import LandformKind, landform_preset
from map_maker.terrain.domain.world import WorldFrame, WorldProject
from map_maker.terrain.domain.world_geology import (
    GeologyProfile,
    WorldGeologyRecipe,
    blank_geology,
)

ROOT = Path(__file__).parents[1]


def world(*, split: bool = False, seam: bool = False) -> WorldProject:
    body = (
        '<g id="A"><path d="M0 55 H20 V95 H0 Z"/></g>'
        '<g id="B"><path d="M340 55 H360 V95 H340 Z"/></g>'
        if seam else
        '<g id="A"><path d="M160 55 H180 V95 H160 Z"/></g>'
        '<g id="B"><path d="M180 55 H200 V95 H180 Z"/></g>'
        if split else '<g id="A"><path d="M160 55 H200 V95 H160 Z"/></g>'
    )
    source = parse_world_svg(
        '<svg viewBox="0 0 360 180">' + body + '</svg>', "landforms.svg",
    )
    owners, assignments = propose_group_assignments(source)
    return WorldProject("Landforms", source, WorldFrame((0, 0, 360, 180), 1000),
                        owners, assignments)


def recipe(source: WorldProject, kind: LandformKind = "plain") -> WorldGeologyRecipe:
    controls = landform_preset(kind)
    empty = blank_geology(source)
    return replace(empty, defaults=tuple(
        replace(d, profile=GeologyProfile("stable-interior", 1000. + i, landform=controls))
        for i, d in enumerate(empty.defaults)
    ))


@pytest.mark.parametrize("kind", ["plain", "plateau", "mountains"])
def test_landform_recipe_round_trips_and_matches_the_schema(kind: LandformKind) -> None:
    value = recipe(world(split=True), kind)
    document = geology_document(value)
    assert geology_from_bytes(canonical_json(document)) == value
    schemas = [
        json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "schemas").rglob("*.json")
    ]
    registry = Registry[Any]().with_resources(
        (d["$id"], Resource.from_contents(d)) for d in schemas
    )
    schema = next(d for d in schemas if d["$id"].endswith("geology-v3.schema.json"))
    validate(json.loads(json.dumps(document)), schema, cls=Draft202012Validator, registry=registry)


@pytest.mark.parametrize("field,bad", [
    ("relief_m", True), ("transition_km", 0), ("elevation_m", -1),
    ("transition_km", "10"), ("character", "desert"),
    # Removed in version 3: the planet never read them.
    ("feature_size_km", 150.0), ("orientation_deg", 0.0),
])
def test_landform_input_is_strict(field: str, bad: object) -> None:
    document = json.loads(canonical_json(geology_document(recipe(world()))))
    document["defaults"][0]["profile"]["landform"][field] = bad
    with pytest.raises(ValueError):
        geology_from_bytes(canonical_json(document))
