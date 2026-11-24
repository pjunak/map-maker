"""The natural features folder of a planet build (LW-I6, ``planet-features-v1.schema.json``).

``<build>.features/`` beside the planet build holds ``features.npz``, an archive of
tables (``adapters.archives``), and ``manifest.json``, written last through an atomic
rename, with the planet's ``build_sha256``, the algorithm identifier and the file's
hash. A folder without a manifest is not complete. The same planet build gives the
same bytes.

Tables of ``features.npz``:

* ``world`` (one row): ``radius_m``, ``spacing_m``, ``extent_level``, ``nodes``;
* ``feature`` (one row per feature, in identity order): family and sub-kind as indices
  into ``domain.features``' lists, anchor node, position and level-12 cell (face, i,
  j), counter, parent row, depth, label node and position, tip, size, area, measures,
  spine length, cap;
* ``offsets`` (one row per feature and one more): where each feature's ``spine`` points
  and ``extent`` ranges start;
* ``spine`` (``xyz``) and ``extent`` (``start``, ``end``: half-open cell ranges);
* ``member``: per mesh node and family the row of the deepest feature holding it.
"""

import json
import os
from hashlib import sha256
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.adapters.archives import decode_archive, encode_archive
from map_maker.terrain.adapters.build_identity import canonical_json
from map_maker.terrain.adapters.planet_load import verified_build
from map_maker.terrain.domain.features import (
    ALGORITHM,
    FAMILIES,
    SUB_KINDS,
    Feature,
    PlanetFeatures,
)
from map_maker.terrain.pipeline.planet_cover import LocalClimate
from map_maker.terrain.pipeline.planet_features import (
    FeatureFields,
    FeatureGraph,
    FeatureVolcanoes,
)

type Tables = dict[str, dict[str, NDArray[Any]]]

FEATURES_SCHEMA = "map-maker.planet-features"
FEATURES_VERSION = 1
FEATURES_FILE = "features.npz"
MANIFEST = "manifest.json"
FOLDER_SUFFIX = ".features"
MAX_MANIFEST_BYTES = 1024 * 1024

_FLOATS = ("size_km2", "area_km2", "summit_m", "prominence_m", "saddle_depth_m", "width_m",
           "centre_m", "depth_m", "spine_m")


def features_folder(build: Path) -> Path:
    """``<build>.features`` beside a planet build folder."""
    return build.parent / f"{build.name}{FOLDER_SUFFIX}"


def planet_identity(path: Path) -> tuple[Path, dict[str, Any]]:
    """A planet build's folder and manifest, its ``planet.npz`` checked."""
    return verified_build(path, ("planet.npz",))


def read_feature_inputs(
    folder: Path, manifest: dict[str, Any]
) -> tuple[FeatureGraph, FeatureFields]:
    """The mesh and the fields the finder reads, from a verified planet build."""
    radius_m = float(manifest["world_frame"]["radius_km"]) * 1000
    lapse = float(manifest["settings"]["climate"]["lapse_c_per_km"])

    def f64(data: Any, name: str) -> NDArray[np.float64] | None:
        return data[name].astype(np.float64) if name in data else None

    with np.load(folder / "planet.npz", allow_pickle=False) as data:
        graph = FeatureGraph.of_triangles(
            data["xyz"].astype(np.float64), data["triangles"].astype(np.int64), radius_m
        )
        climate = None
        if "temperature_c" in data:
            climate = LocalClimate(
                data["temperature_c"].astype(np.float64),
                data["warm_season_c"].astype(np.float64),
                data["precipitation_mm"].astype(np.float64),
                data["potential_evapotranspiration_mm"].astype(np.float64),
                f64(data, "precipitation_warm_half_mm"),
            )
        volcanoes = None
        if "volcano_xyz" in data:
            volcanoes = FeatureVolcanoes(
                data["volcano_xyz"].astype(np.float64).reshape(-1, 3),
                data["volcano_height_m"].astype(np.float64),
                data["volcano_summit_m"].astype(np.float64),
                data["volcano_radius_m"].astype(np.float64),
                data["volcano_kind"].astype(np.int64),
                data["volcano_emergent"].astype(bool),
                data["volcano_active"].astype(bool),
            )
        fields = FeatureFields(
            land=data["land"].astype(bool),
            elevation_m=data["elevation_m"].astype(np.float64),
            water_surface_m=data["water_surface_m"].astype(np.float64),
            lake=data["lake"].astype(np.int64),
            lake_closed=data["lake_endorheic"].astype(bool),
            coast_distance_m=data["coast_distance_m"].astype(np.float64),
            receiver=data["receiver"].astype(np.int64) if "receiver" in data else None,
            contributing_area_m2=f64(data, "contributing_area_m2"),
            basin_depth_m=f64(data, "basin_depth_m"),
            flood_basalt=f64(data, "flood_basalt"),
            ice_m=f64(data, "ice_m"),
            climate=climate,
            lapse_c_per_km=lapse,
            volcanoes=volcanoes,
        )
    return graph, fields


def feature_tables(features: PlanetFeatures) -> Tables:
    """The tables of ``features.npz``."""
    rows = features.features
    spines = [x.spine for x in rows]
    extents = [x.extent for x in rows]

    def offsets(parts: list[NDArray[Any]]) -> NDArray[np.int64]:
        return np.concatenate(([0], np.cumsum([len(p) for p in parts]))).astype(np.int64)

    def column(name: str, dtype: Any) -> NDArray[Any]:
        return np.array([getattr(x, name) for x in rows], dtype=dtype)

    feature: dict[str, NDArray[Any]] = {
        "family": np.array([FAMILIES.index(x.family) for x in rows], dtype=np.int8),
        "sub_kind": np.array([SUB_KINDS[x.family].index(x.sub_kind) for x in rows],
                             dtype=np.int8),
        "anchor": column("anchor", np.int64),
        "anchor_xyz": np.array([x.anchor_xyz for x in rows], dtype=np.float64).reshape(-1, 3),
        "cell": np.array([x.cell for x in rows], dtype=np.int32).reshape(-1, 3),
        "counter": column("counter", np.int32),
        "parent": column("parent", np.int32),
        "depth": column("depth", np.int16),
        "point": column("point", np.bool_),
        "label": column("label", np.int64),
        "label_xyz": np.array([x.label_xyz for x in rows], dtype=np.float64).reshape(-1, 3),
        "tip": column("tip", np.int64),
        "active": column("active", np.bool_),
        "cap": np.array([x.cap for x in rows], dtype=np.float64).reshape(-1, 4),
    }
    for name in _FLOATS:
        feature[name] = column(name, np.float64)
    return {
        "world": {
            "radius_m": np.array([features.radius_m]),
            "spacing_m": np.array([features.spacing_m]),
            "extent_level": np.array([features.extent_level], dtype=np.int32),
            "nodes": np.array([features.nodes], dtype=np.int64),
        },
        "feature": feature,
        "offsets": {"spine": offsets(spines), "extent": offsets(extents)},
        "spine": {"xyz": np.concatenate([np.zeros((0, 3)), *spines]).astype(np.float64)},
        "extent": {
            "start": np.concatenate([np.zeros(0, dtype=np.int64)] + [e[:, 0] for e in extents]),
            "end": np.concatenate([np.zeros(0, dtype=np.int64)] + [e[:, 1] for e in extents]),
        },
        "member": {family: features.members[family] for family in FAMILIES},
    }


def features_from_tables(tables: Tables, source: str) -> PlanetFeatures:
    """The features of the tables of ``features.npz``."""
    try:
        world, feature = tables["world"], tables["feature"]
        offsets, spine, extent = tables["offsets"], tables["spine"]["xyz"], tables["extent"]
        members = {family: tables["member"][family].astype(np.int32) for family in FAMILIES}
        rows: list[Feature] = []
        for k in range(len(feature["family"])):
            family = FAMILIES[int(feature["family"][k])]
            s0, s1 = int(offsets["spine"][k]), int(offsets["spine"][k + 1])
            e0, e1 = int(offsets["extent"][k]), int(offsets["extent"][k + 1])
            rows.append(Feature(
                family=family,
                sub_kind=SUB_KINDS[family][int(feature["sub_kind"][k])],
                anchor=int(feature["anchor"][k]),
                anchor_xyz=feature["anchor_xyz"][k].astype(np.float64),
                cell=(int(feature["cell"][k, 0]), int(feature["cell"][k, 1]),
                      int(feature["cell"][k, 2])),
                counter=int(feature["counter"][k]),
                parent=int(feature["parent"][k]),
                depth=int(feature["depth"][k]),
                point=bool(feature["point"][k]),
                label=int(feature["label"][k]),
                label_xyz=feature["label_xyz"][k].astype(np.float64),
                tip=int(feature["tip"][k]),
                active=bool(feature["active"][k]),
                spine=spine[s0:s1].astype(np.float64),
                extent=np.stack((extent["start"][e0:e1], extent["end"][e0:e1]),
                                axis=1).astype(np.int64),
                cap=feature["cap"][k].astype(np.float64),
                **{name: float(feature[name][k]) for name in _FLOATS},
            ))
        return PlanetFeatures(
            float(world["radius_m"][0]), float(world["spacing_m"][0]), int(world["nodes"][0]),
            int(world["extent_level"][0]), tuple(rows), members,
        )
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise ValueError(f"{source}: not the tables of planet features ({error}).") from None


def write_features(folder: Path, planet_sha256: str, features: PlanetFeatures) -> Path:
    """Write a new features folder; its manifest last, through an atomic rename."""
    data = encode_archive(feature_tables(features))
    counts = {family: sum(x.family == family for x in features.features) for family in FAMILIES}
    manifest = {
        "schema": FEATURES_SCHEMA,
        "version": FEATURES_VERSION,
        "algorithm": ALGORITHM,
        "planet_sha256": planet_sha256,
        "extent_level": features.extent_level,
        "counts": {family: n for family, n in counts.items() if n},
        "files": {FEATURES_FILE: {"sha256": sha256(data).hexdigest(), "bytes": len(data)}},
    }
    folder.mkdir()
    with (folder / FEATURES_FILE).open("xb") as stream:
        stream.write(data)
    staged = folder / f"{MANIFEST}.partial"
    with staged.open("xb") as stream:
        stream.write(canonical_json(manifest))
    os.replace(staged, folder / MANIFEST)
    return folder


def read_manifest(folder: Path) -> dict[str, Any]:
    """The manifest of a complete features folder."""
    path = folder / MANIFEST
    if not path.is_file():
        raise ValueError(f"{folder} is not a complete features folder (no manifest).")
    raw = path.read_bytes()
    if len(raw) > MAX_MANIFEST_BYTES:
        raise ValueError(f"{path} is too large.")
    manifest = json.loads(raw)
    if manifest.get("schema") != FEATURES_SCHEMA or manifest.get("version") != FEATURES_VERSION:
        raise ValueError(f"{folder} is not a planet features folder of this version.")
    return manifest


def read_features(folder: Path) -> tuple[dict[str, Any], PlanetFeatures]:
    """The manifest and features of a complete features folder, its file checked."""
    manifest = read_manifest(folder)
    record = manifest["files"][FEATURES_FILE]
    data = (folder / FEATURES_FILE).read_bytes()
    if sha256(data).hexdigest() != record["sha256"] or len(data) != record["bytes"]:
        raise ValueError(f"{folder / FEATURES_FILE} is missing or changed.")
    tables = decode_archive(data, str(folder / FEATURES_FILE))
    return manifest, features_from_tables(tables, str(folder / FEATURES_FILE))
