"""Portable, current-only geology recipes with retained world identity (ADR-0181)."""

import json
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from typing import cast

from map_maker.terrain.adapters.build_identity import canonical_json
from map_maker.terrain.adapters.document_files import document_file_hash, write_document
from map_maker.terrain.adapters.landform_inputs import landform_from_json
from map_maker.terrain.adapters.world_project import (
    world_project_document,
    world_project_from_bytes,
)
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.sea_floor import SEA_NUMBERS, SEA_SETTINGS, SeaProfile
from map_maker.terrain.domain.world import WorldProject
from map_maker.terrain.domain.world_geology import (
    GEOLOGICAL_SETTINGS,
    ContinentGeology,
    GeologyProfile,
    GeologyProvince,
    WorldGeologyRecipe,
)
from map_maker.terrain.domain.world_structures import (
    FORELANDS,
    DrawnLake,
    DrawnRange,
    DrawnRiver,
)

GEOLOGY_SCHEMA = "map-maker.world-geology"
GEOLOGY_VERSION = 3
GEOLOGY_EXTENSION = ".geology.json"
MAX_GEOLOGY_BYTES = 40 * 1024 * 1024
TIME_REFERENCE = "Ma-before-common-present"
_SEA_KEYS = tuple(key for key, *_ in SEA_NUMBERS)


def world_fingerprint(world: WorldProject) -> str:
    return sha256(canonical_json(world_project_document(world))).hexdigest()


def _points(vertices: tuple[Point2D, ...]) -> list[list[float]]:
    return [[float(x), float(y)] for x, y in vertices]


def _sea_document(value: SeaProfile) -> dict[str, object]:
    numbers: dict[str, object] = {}
    for key in _SEA_KEYS:
        number: float | None = getattr(value, key)
        numbers[key] = None if number is None else float(number)
    return {"setting": value.setting, **numbers}


def geology_document(recipe: WorldGeologyRecipe) -> dict[str, object]:
    def profile(value: GeologyProfile) -> dict[str, object]:
        return {
            "setting": value.setting,
            "landform": None if value.landform is None else {
                key: number if isinstance(number, str) else float(number)
                for key, number in asdict(value.landform).items()
            },
            "crust_age_ma": None if value.crust_age_ma is None else float(value.crust_age_ma),
            "rejuvenation_age_ma": None
            if value.rejuvenation_age_ma is None
            else float(value.rejuvenation_age_ma),
            "evolution_duration_ma": None
            if value.evolution_duration_ma is None
            else float(value.evolution_duration_ma),
        }

    return {
        "schema": GEOLOGY_SCHEMA,
        "version": GEOLOGY_VERSION,
        "time_reference": TIME_REFERENCE,
        "world_sha256": world_fingerprint(recipe.world),
        "world": world_project_document(recipe.world),
        "defaults": [
            {"continent_id": d.continent_id, "profile": profile(d.profile)}
            for d in sorted(recipe.defaults, key=lambda d: d.continent_id)
        ],
        "sea": _sea_document(recipe.sea),
        "provinces": [
            {
                "id": p.id,
                "name": p.name,
                "priority": p.priority,
                "vertices": _points(p.vertices),
                "profile": profile(p.profile),
                "sea": None if p.sea is None else _sea_document(p.sea),
            }
            for p in sorted(recipe.provinces, key=lambda p: p.id)
        ],
        "ranges": [
            {
                "id": r.id,
                "name": r.name,
                "vertices": _points(r.vertices),
                "crest_m": [None if c is None else float(c) for c in r.crest_m],
                "width_km": float(r.width_km),
                "foreland": r.foreland,
            }
            for r in sorted(recipe.ranges, key=lambda r: r.id)
        ],
        "rivers": [
            {"id": r.id, "name": r.name, "vertices": _points(r.vertices)}
            for r in sorted(recipe.rivers, key=lambda r: r.id)
        ],
        "lakes": [
            {
                "id": lake.id,
                "name": lake.name,
                "vertices": _points(lake.vertices),
                "always_full": lake.always_full,
            }
            for lake in sorted(recipe.lakes, key=lambda lake: lake.id)
        ],
    }


def _record(value: object, fields: set[str]) -> dict[str, object]:
    if not isinstance(value, dict) or set(cast(dict[str, object], value)) != fields:
        raise ValueError(f"Expected exactly these geology fields: {', '.join(sorted(fields))}.")
    return cast(dict[str, object], value)


def _fields(value: object) -> dict[str, object]:
    return cast(dict[str, object], value) if isinstance(value, dict) else {}


def _array(value: object) -> list[object]:
    if not isinstance(value, list):
        raise ValueError("Geology collections must be arrays.")
    return cast(list[object], value)


def _text(value: object) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 256:
        raise ValueError("Geology names and IDs need 1-256 non-blank characters.")
    return value


def _number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Geology ages, sizes, heights and coordinates must be numbers.")
    return float(value)


def _optional(value: object) -> float | None:
    return None if value is None else _number(value)


def _vertices(value: object) -> tuple[Point2D, ...]:
    vertices: list[Point2D] = []
    for item in _array(value):
        point = tuple(_number(n) for n in _array(item))
        if len(point) != 2:
            raise ValueError("Geology vertices need two coordinates.")
        vertices.append((point[0], point[1]))
    return tuple(vertices)


def _profile(value: object) -> GeologyProfile:
    fields = ("crust_age_ma", "rejuvenation_age_ma", "evolution_duration_ma")
    record = _record(value, {"setting", "landform", *fields})
    setting = record["setting"]
    if not isinstance(setting, str) or setting not in GEOLOGICAL_SETTINGS:
        raise ValueError("Unknown geological setting.")
    return GeologyProfile(
        setting, *(None if record[key] is None else _number(record[key]) for key in fields),
        landform=None if record["landform"] is None else landform_from_json(record["landform"]),
    )


def _sea(value: object) -> SeaProfile:
    record = _record(value, {"setting", *_SEA_KEYS})
    setting = record["setting"]
    if not isinstance(setting, str) or setting not in SEA_SETTINGS:
        raise ValueError("Unknown sea setting.")
    return SeaProfile(setting, *(_optional(record[key]) for key in _SEA_KEYS))


def _range(value: object) -> DrawnRange:
    record = _record(value, {"id", "name", "vertices", "crest_m", "width_km", "foreland"})
    foreland = record["foreland"]
    if not isinstance(foreland, str) or foreland not in FORELANDS:
        raise ValueError("A range's foreland side must be left, right or none.")
    return DrawnRange(
        _text(record["id"]), _text(record["name"]), _vertices(record["vertices"]),
        tuple(_optional(c) for c in _array(record["crest_m"])), _number(record["width_km"]),
        foreland,
    )


def _river(value: object) -> DrawnRiver:
    record = _record(value, {"id", "name", "vertices"})
    return DrawnRiver(_text(record["id"]), _text(record["name"]), _vertices(record["vertices"]))


def _lake(value: object) -> DrawnLake:
    record = _record(value, {"id", "name", "vertices", "always_full"})
    always_full = record["always_full"]
    if type(always_full) is not bool:
        raise ValueError("A lake's always_full must be true or false.")
    return DrawnLake(
        _text(record["id"]), _text(record["name"]), _vertices(record["vertices"]), always_full
    )


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate geology field: {key}.")
        result[key] = value
    return result


def geology_from_bytes(raw: bytes) -> WorldGeologyRecipe:
    if len(raw) > MAX_GEOLOGY_BYTES:
        raise ValueError("Geology recipe exceeds 40 MiB.")
    try:
        value: object = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
        fields = _fields(value)
        if "landmarks" in fields:
            raise ValueError(
                "This recipe holds landmarks, which are now wonders in their own document "
                "(.wonders.json, ADR-0097). Place them again in the Wonders step."
            )
        if fields.get("schema") == GEOLOGY_SCHEMA and fields.get("version") == 2:
            raise ValueError(
                "This geology recipe is version 2. Version 3 adds seas, ranges, rivers and "
                "lakes and drops the landform's feature size and direction; convert the file "
                "as 'Converting a version 2 recipe' in docs/world-geology.md describes."
            )
        if fields.get("version") == GEOLOGY_VERSION and fields.get("sea") is None:
            raise ValueError("The recipe needs an ocean default sea profile.")
        record = _record(value, {
            "schema", "version", "time_reference", "world_sha256", "world", "defaults",
            "sea", "provinces", "ranges", "rivers", "lakes",
        })
        if (
            record["schema"] != GEOLOGY_SCHEMA
            or type(record["version"]) is not int
            or record["version"] != GEOLOGY_VERSION
            or record["time_reference"] != TIME_REFERENCE
        ):
            raise ValueError("Unsupported geology format or time reference.")
        world = world_project_from_bytes(canonical_json(record["world"]))
        if world_fingerprint(world) != record["world_sha256"]:
            raise ValueError("Geology world fingerprint does not match the retained world.")
        defaults: list[ContinentGeology] = []
        for item in _array(record["defaults"]):
            default = _record(item, {"continent_id", "profile"})
            defaults.append(
                ContinentGeology(_text(default["continent_id"]), _profile(default["profile"]))
            )
        provinces: list[GeologyProvince] = []
        for item in _array(record["provinces"]):
            province = _record(item, {"id", "name", "priority", "vertices", "profile", "sea"})
            priority = province["priority"]
            if type(priority) is not int:
                raise ValueError("Province priority must be an integer.")
            provinces.append(
                GeologyProvince(
                    _text(province["id"]),
                    _text(province["name"]),
                    _vertices(province["vertices"]),
                    priority,
                    _profile(province["profile"]),
                    None if province["sea"] is None else _sea(province["sea"]),
                )
            )
        return WorldGeologyRecipe(
            world, tuple(defaults), tuple(provinces), _sea(record["sea"]),
            tuple(_range(item) for item in _array(record["ranges"])),
            tuple(_river(item) for item in _array(record["rivers"])),
            tuple(_lake(item) for item in _array(record["lakes"])),
        )
    except (UnicodeError, json.JSONDecodeError, OverflowError, RecursionError) as error:
        raise ValueError(f"Invalid geology recipe: {error}") from error


def read_geology(path: Path) -> tuple[WorldGeologyRecipe, str]:
    with path.open("rb") as stream:
        raw = stream.read(MAX_GEOLOGY_BYTES + 1)
    return geology_from_bytes(raw), sha256(raw).hexdigest()


def geology_file_hash(path: Path) -> str | None:
    return document_file_hash(path, MAX_GEOLOGY_BYTES, "geology")


def write_geology(recipe: WorldGeologyRecipe, path: Path, expected_hash: str | None) -> str:
    """Atomic replacement; reject an externally changed or unexpectedly existing file."""
    if not path.name.endswith(GEOLOGY_EXTENSION):
        raise ValueError(f"Save geology recipes with the {GEOLOGY_EXTENSION} extension.")
    data = canonical_json(geology_document(recipe))
    if len(data) > MAX_GEOLOGY_BYTES:
        raise ValueError("Geology recipe exceeds 40 MiB.")
    return write_document(path, data, expected_hash, MAX_GEOLOGY_BYTES, "geology")
