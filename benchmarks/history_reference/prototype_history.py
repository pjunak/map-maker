"""Read a history of the research prototype into a ``HistoryView``.

A prototype history is a folder ``out/t/towns-NAME`` of the prototype in
``artifacts/research-notes/living-world``. Per century it holds ``towns-YYYY.npz``
(the towns), ``step-YYYY.npz`` (the kingdoms and their relations) and
``faith-YYYY.npz`` (the creed of every court); ``log.json`` holds a row of counts per
century. Towns stand on nodes of the planet mesh. Their positions are read from the
node coordinates of the planet build's ``planet.npz`` (unit vectors) and the radius in
its ``manifest.json``; the mesh itself is not built.
"""

import json
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.history_view import Century, HistoryView

SACKED = 1  # bit of a town's ``flags``: a capital sacked in the century


def read(folder: Path, planet: Path) -> HistoryView:
    """The history in the prototype folder ``folder`` on the planet build ``planet``."""
    log_path = folder / "log.json"
    if not log_path.is_file():
        raise FileNotFoundError(f"{folder} holds no prototype history (no log.json)")
    log: dict[str, dict[str, Any]] = json.loads(log_path.read_text(encoding="utf-8"))
    years = sorted(int(year) for year in log)
    nodes_by_year: list[NDArray[np.int64]] = []
    rows: list[dict[str, Any]] = []
    for year in years:
        towns = _arrays(folder / f"towns-{year:04d}.npz", ("seats", "size", "seat", "flags",
                                                           "plundered", "kingdom"))
        step = _arrays(folder / f"step-{year:04d}.npz", ("power", "crown", "league", "total"))
        faith = _arrays(folder / f"faith-{year:04d}.npz", ("creed",))
        nodes_by_year.append(towns["seats"].astype(np.int64))
        rows.append({"towns": towns, "step": step, "faith": faith, "log": log[str(year)]})
    nodes = np.unique(np.concatenate(nodes_by_year))
    centuries = tuple(
        _century(year, np.searchsorted(nodes, seats), row)
        for year, seats, row in zip(years, nodes_by_year, rows, strict=True)
    )
    radius_km, xyz = _positions(planet, nodes)
    return HistoryView(radius_km=radius_km, place_xyz_km=radius_km * xyz, centuries=centuries)


def _arrays(path: Path, keys: tuple[str, ...]) -> dict[str, NDArray[Any]]:
    """The named arrays of one archive; ``league`` may be missing (no leagues then)."""
    if not path.is_file():
        raise FileNotFoundError(f"missing {path}")
    with np.load(path, allow_pickle=False) as archive:
        missing = [key for key in keys if key not in archive.files and key != "league"]
        if missing:
            raise KeyError(f"{path} lacks {', '.join(missing)}")
        return {key: archive[key] for key in keys if key in archive.files}


def _century(year: int, places: NDArray[np.int64], row: dict[str, Any]) -> Century:
    towns: dict[str, NDArray[Any]] = row["towns"]
    step: dict[str, NDArray[Any]] = row["step"]
    counts: dict[str, Any] = row["log"]
    kingdoms = len(step["power"])
    unions = counts.get("unions") or {"unions": 0, "broke_up": 0}  # None: no unions in the run
    risings = counts.get("risings") or [0, 0]
    league = step.get("league", np.full(kingdoms, -1))
    return Century(
        year=year,
        town_place=places.astype(np.int64),
        town_people=towns["size"].astype(np.float64),
        town_capital=towns["seat"] >= 1,
        town_plundered=towns["plundered"].astype(bool) | ((towns["flags"] & SACKED) > 0),
        town_kingdom=towns["kingdom"].astype(np.int64),
        kingdom_people=step["power"].astype(np.float64),
        kingdom_crown=step["crown"].astype(np.int64),
        kingdom_creed=row["faith"]["creed"].astype(np.int64),
        kingdom_league=league.astype(np.int64),
        people=float(step["total"]),
        raids=int(counts["raids"]),
        unions_standing=int(unions["unions"]),
        unions_broken=int(unions["broke_up"]),
        provinces_risen=int(risings[0]),
        provinces_freed=int(risings[1]),
    )


def _positions(planet: Path, nodes: NDArray[np.int64]) -> tuple[float, NDArray[np.float64]]:
    """The planet's radius in km and the unit vectors of ``nodes``."""
    manifest = json.loads((planet / "manifest.json").read_text(encoding="utf-8"))
    radius_km = float(manifest["world_frame"]["radius_km"])
    with np.load(planet / "planet.npz", allow_pickle=False) as archive:
        xyz = np.asarray(archive["xyz"], dtype=np.float64)
    if len(nodes) and nodes.max() >= len(xyz):
        raise ValueError(f"towns stand on nodes the planet in {planet} does not have")
    unit = xyz[nodes]
    return radius_km, unit / np.linalg.norm(unit, axis=1, keepdims=True)
