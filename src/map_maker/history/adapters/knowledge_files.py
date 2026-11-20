# pyright: reportUnknownMemberType=false
"""What knowledge reads beside a history build: the planet's nodes and land, and the
cache of weights ``knowledge.npz`` (LW-G1).

``knowledge.npz`` lies in the build folder, as ``index.sqlite`` does. It is a cache: the
manifest does not name it, it records the build and planet it was made from, and it is
written again when it is missing, of another version or made from another build. It is
written to a pending name and moved into place when complete.
"""

import os
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.adapters.build_files import HistoryBuild
from map_maker.history.domain.ids import Identity
from map_maker.history.pipeline.knowledge import KnowledgePlanet, Weights, landmasses
from map_maker.terrain.adapters.archives import ArchiveError, decode_archive, encode_archive
from map_maker.terrain.adapters.planet_load import verified_build

CACHE = "knowledge.npz"
PENDING = "knowledge.npz.pending"
CACHE_VERSION = 2  # raise whenever what the cache holds changes


def read_planet(path: Path, planet_sha256: str | None = None) -> KnowledgePlanet:
    """The radius, nodes, land and landmasses of the planet build at ``path``; refused
    when its hash is not ``planet_sha256``."""
    folder, manifest = verified_build(path, ("planet.npz",))
    if planet_sha256 is not None and manifest["build_sha256"] != planet_sha256:
        raise ValueError(f"The planet build at {path} is not the one this history was built on.")
    with np.load(folder / "planet.npz", allow_pickle=False) as data:
        xyz = np.asarray(data["xyz"], dtype=np.float64)
        triangles = np.asarray(data["triangles"], dtype=np.int64)
        land = np.asarray(data["land"], dtype=bool)
    xyz = xyz / np.linalg.norm(xyz, axis=1, keepdims=True)
    return KnowledgePlanet(float(manifest["world_frame"]["radius_km"]), xyz, land,
                           landmasses(triangles, land))


def _ids(values: tuple[Identity | None, ...]) -> NDArray[np.str_]:
    return np.array(["" if v is None else str(v) for v in values], dtype=np.str_)


def write_cache(build: HistoryBuild, weights: Weights) -> Path:
    """Write ``knowledge.npz`` into the build folder in the place of any there before."""
    target, pending = build.path / CACHE, build.path / PENDING
    pending.unlink(missing_ok=True)
    years = len(weights.years)
    tables: dict[str, dict[str, NDArray[Any]]] = {
        "meta": {"build": np.array([build.build_sha256]),
                 "planet": np.array([build.planet_sha256]),
                 "version": np.array([CACHE_VERSION], dtype=np.int64)},
        "snapshot": {"year": np.array(weights.years, dtype=np.int64)},
        "entity": {"id": _ids(weights.ids),
                   "weight": weights.weight.reshape(len(weights.ids), years),
                   "clients": weights.clients.reshape(len(weights.ids), years)},
        "row": {"id": _ids(weights.row_ids), "kingdom": _ids(weights.row_kingdom),
                "creed": weights.row_creed, "weight": weights.row_weight,
                "node": weights.row_node},
    }
    with pending.open("xb") as stream:
        stream.write(encode_archive(tables))
    os.replace(pending, target)
    return target


def read_cache(build: HistoryBuild) -> Weights | None:
    """The cached weights of the build, or None when there is none made from it."""
    path = build.path / CACHE
    try:
        tables = decode_archive(path.read_bytes(), str(path))
        meta = tables["meta"]
        if (str(meta["build"][0]) != build.build_sha256
                or str(meta["planet"][0]) != build.planet_sha256
                or int(meta["version"][0]) != CACHE_VERSION):
            return None
        entity, row = tables["entity"], tables["row"]
        return Weights(
            tuple(int(y) for y in tables["snapshot"]["year"]),
            tuple(Identity.parse(str(i)) for i in entity["id"]),
            np.asarray(entity["weight"], dtype=np.float64),
            np.asarray(entity["clients"], dtype=bool),
            tuple(Identity.parse(str(i)) for i in row["id"]),
            tuple(None if not str(i) else Identity.parse(str(i)) for i in row["kingdom"]),
            np.asarray(row["creed"], dtype=np.int16),
            np.asarray(row["weight"], dtype=np.float64),
            np.asarray(row["node"], dtype=np.int64),
        )
    except (OSError, ArchiveError, KeyError, IndexError, ValueError):
        return None
