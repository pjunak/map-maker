# pyright: reportUnknownMemberType=false
"""The layers of a history build for a year, or of its player version, as map overlays
(LW-I3, LW-R7, ADR-0171).

A year is drawn from the snapshot of the century it falls in, the state at that
century's end: kingdoms, empires, leagues, faiths, land disposed to division, roads,
relations and the size of towns are those of the century's end. Rows dated up to the
year add what began or happened within the century: a town or stronghold shows from
the year its entity row was born, and the century's wars and raids are marked up to
the year. Names are looked up by identity for the year (ADR-0165); a thing whose name
the record cannot give has none.

What a build does not store is not drawn: the ways of armies and raids (their routes,
kinds and sides) never reach the snapshot, so wars and raids are marked where they
were decided, not along their way (``OverlaySet.missing`` says so).

The player version (``PlayerOverlays``) shows only what its export holds: the political
map at its date from ``present/state.npz`` (kingdoms and known towns by their size band),
the capitals its facts hold at the date, and names from ``names.jsonl``, all under the
export's opaque keys; its known land (``map/known.npz``) masks the map (ADR-0166).

A campaign (``CampaignOverlays``, LW-G0) has one date, its present, and shows the state its
facts hold on that very day (``pipeline/present.py``), with the wars and raids of the century
up to it. The relations of the kingdoms and the land disposed to division are not drawn: no
fact dates them.

Layers register in terrain's overlay registry (``map_overlays.OVERLAYS``, source
``history``); terrain draws them and knows nothing of history.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from hashlib import sha256
from math import ceil
from pathlib import Path
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.adapters.build_files import SCENARIO as RESOLVED
from map_maker.history.adapters.build_files import (
    HistoryBuild,
    read_build,
    read_century,
    read_resolved,
)
from map_maker.history.adapters.player_export import (
    ACCOUNTS,
    KNOWN,
    PRESENT,
    read_manifest,
)
from map_maker.history.adapters.player_export import (
    CENTURIES as PLAYER_CENTURIES,
)
from map_maker.history.adapters.player_export import (
    NAMES as PLAYER_NAMES,
)
from map_maker.history.adapters.scenario_files import scenario_from_bytes
from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import IDENTITY_LEVEL, Identity, cell_of, generated_of
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.record import Entity, EntityKind, Event, EventKind
from map_maker.history.domain.state import CENTURY_YEARS, Century, Snapshot, Table
from map_maker.history.domain.text import short_date
from map_maker.history.pipeline.names import Names
from map_maker.history.pipeline.pages import CenturyRows, naming
from map_maker.terrain.adapters.archives import ArchiveError, decode_archive
from map_maker.terrain.adapters.known_mask import KnownMask, decode_mask, known_level
from map_maker.terrain.adapters.map_overlays import (
    HISTORY,
    Labels,
    Lines,
    Overlay,
    OverlaySet,
    Points,
    Shape,
    great_circle,
    layers_of,
)
from map_maker.terrain.adapters.mesh_regions import (
    MeshEdges,
    area_overlay,
    distinct_colours,
    region_centres,
    region_neighbours,
)
from map_maker.terrain.domain.seeds import stage_seed

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type U8 = NDArray[np.uint8]

LAYERS = tuple(layer.id for layer in layers_of(HISTORY))
UNKNOWN = "unknown"  # the player layer that blanks land the party does not know
KINGDOMS, EMPIRES, LEAGUES, FAITHS, DIVIDED = "kingdoms", "empires", "leagues", "faiths", \
    "divided"
RELATIONS, ROADS, STRONGHOLDS, TOWNS, CAPITALS = "relations", "roads", "strongholds", "towns", \
    "capitals"
MARCHES, RAIDS, NAMES = "marches", "raids", "names"

# Muted colours for kingdoms; neighbours differ (``distinct_colours``).
PALETTE = np.array([
    (214, 150, 112), (150, 182, 104), (206, 176, 86), (124, 160, 206), (190, 126, 172),
    (102, 172, 160), (224, 196, 140), (160, 140, 204), (204, 118, 108), (136, 194, 146),
    (182, 160, 116), (118, 140, 176),
], dtype=np.uint8)
FAITH_PALETTE = np.array([
    (228, 26, 28), (55, 126, 184), (77, 175, 74), (152, 78, 163), (255, 127, 0),
    (166, 86, 40), (247, 129, 191), (0, 150, 136), (188, 189, 34), (23, 190, 207),
    (25, 25, 70), (90, 90, 160),
], dtype=np.uint8)
KINGDOM_ALPHA = 105  # over a theme; the political theme sets its own strength
FAITH_ALPHA = 120
BORDER = (58, 44, 34, 210)
BLOC_ALPHA = 200
EMPIRE_BAND_PX, BLOC_BAND_PX = 5.0, 2.0
LEAGUE = (20, 120, 120, 230)
DIVIDED_FILL = (130, 60, 160, 110)
ROAD_LAND = (122, 72, 36, 235)
ROAD_SEA = (48, 98, 168, 210)
ROAD_WIDTH_PX = {2: 1.0, 3: 2.0, 4: 3.0}
# Pixels per kilometre from which roads of a class show: on a 6,000 km planet the whole
# flat world is about 0.03 and a whole globe about 0.05.
ROAD_SCALE = {2: 0.12, 3: 0.04, 4: 0.0}
SEA_LANE = 1  # freight link kinds: 0 overland or river, 1 sea lane, 2 a port's landing
RIVAL, ALLY = 1, 2  # ``relations.Code``
RELATION_STYLE = {RIVAL: ((196, 40, 40, 220), 2.0), ALLY: ((40, 146, 60, 220), 2.0)}
CLIENT_STYLE = ((96, 96, 96, 200), 1.0)
TOWN_FILL, TOWN_OUTLINE = (56, 40, 30, 255), (250, 246, 236, 255)
TOWN_SPACING_PX = 14.0
CAPITAL_FILL = (200, 34, 34, 255)
STRONGHOLD_STYLE = {
    0: (Shape.SQUARE, (120, 120, 120, 255)), 1: (Shape.SQUARE, (40, 130, 140, 255)),
    2: (Shape.TRIANGLE, (142, 92, 40, 255)), 3: (Shape.DIAMOND, (40, 80, 170, 255)),
}
type EventStyle = tuple[Shape, tuple[int, int, int, int], float]
"""A marker's shape, fill and rank: a higher rank is drawn above a lower one. The map
opens no knowledge, so the rank is fixed per kind, not the importance of the event."""
WAR_STYLE: Mapping[EventKind, EventStyle] = {
    EventKind.CONQUEST: (Shape.STAR, (200, 30, 30, 255), 0.6),
    EventKind.WAR_OF_FAITH: (Shape.DIAMOND, (130, 60, 170, 255), 0.6),
    EventKind.YIELDED: (Shape.CIRCLE, (240, 140, 20, 255), 0.5),
    EventKind.PROVINCE_ROSE: (Shape.TRIANGLE, (30, 30, 30, 255), 0.4),
    EventKind.CLIENT_ROSE: (Shape.TRIANGLE, (30, 30, 30, 255), 0.4),
}
RAID_STYLE: Mapping[EventKind, EventStyle] = {
    EventKind.SACK: (Shape.DIAMOND, (130, 16, 16, 255), 0.3),
    EventKind.RAID: (Shape.TRIANGLE, (226, 60, 40, 255), 0.2),
    EventKind.RAID_TURNED_BACK: (Shape.TRIANGLE, (140, 140, 140, 255), 0.1),
}
LABEL_INK = (52, 36, 26, 255)
MISSING_WAYS = (
    "The ways of armies are not stored in a build: a build would need, per march of the "
    "century, its kind, the kingdom that marched and the one marched on, and the towns "
    "or mesh nodes of its way (the prototype's march_kind, march_by, march_on and "
    "march_towns). Wars are marked where they were decided."
)
MISSING_RAIDS = (
    "Raid routes are not stored in a build: a build would need, per raid, the raiding "
    "and the raided kingdom, whether a stronghold held, and the towns or mesh nodes of "
    "its way (the prototype's raid_by, raid_on, raid_held and raid_towns). Raids are "
    "marked at the towns they reached."
)
BAND_RADIUS_PX = (1.2, 1.7, 2.3, 3.0, 3.8, 4.6)  # a player town's symbol by size band
CAPITAL_PX = 5.5


def _node_lonlat(xyz: F64, nodes: NDArray[np.integer]) -> tuple[F64, F64]:
    points = xyz[np.asarray(nodes, dtype=np.int64)]
    return (np.degrees(np.arctan2(points[:, 1], points[:, 0])),
            np.degrees(np.arcsin(np.clip(points[:, 2], -1.0, 1.0))))


@dataclass(frozen=True, eq=False)
class OverlayPlanet:
    """What the overlays need of the planet shown: its mesh as edges, the area and land
    of every node, and its radius."""

    edges: MeshEdges
    area_m2: F64
    land: B
    radius_km: float

    @staticmethod
    def of(xyz: F64, triangles: NDArray[np.integer], area_m2: F64, land: B,
           radius_km: float) -> OverlayPlanet:
        return OverlayPlanet(MeshEdges.of(xyz, np.asarray(triangles, dtype=np.int64)),
                             np.asarray(area_m2, dtype=np.float64), np.asarray(land, bool),
                             float(radius_km))

    @property
    def xyz(self) -> F64:
        return self.edges.xyz


class HistoryOverlays:
    """The overlays of one history build on the planet it was built on
    (``map_overlays.OverlaySource``). Century rows are read when first needed and kept;
    one century's snapshot is held at a time."""

    source = HISTORY
    layer_ids = LAYERS

    def __init__(self, path: Path, planet: OverlayPlanet) -> None:
        self.build: HistoryBuild = read_build(path)
        self.planet = planet
        self.scenario = scenario_from_bytes(read_resolved(self.build),
                                            str(self.build.path / RESOLVED))
        self._seed = stage_seed(self.build.seed, NAMES_STAGE)
        self._entities: dict[int, tuple[Entity, ...]] = {}
        self._current: Century | None = None
        self._names: tuple[int, Names] | None = None
        self._check_planet()

    @property
    def name(self) -> str:
        return self.build.path.name

    @property
    def planet_sha256(self) -> str:
        return self.build.planet_sha256

    @property
    def years(self) -> tuple[int, int]:
        first, last = self.build.centuries[0].year, self.build.centuries[-1].year
        return first - CENTURY_YEARS + 1, last

    def caption(self, year: int) -> str:
        return (f"History {self.name}, year {year} (the state at the end of century "
                f"{self.century_of(year)}).")

    def century_of(self, year: int) -> int:
        """The century a year falls in (years 401 to 500 are century 500), within the
        build."""
        first, last = self.build.centuries[0].year, self.build.centuries[-1].year
        return min(last, max(first, ceil(year / CENTURY_YEARS) * CENTURY_YEARS))

    def _century(self, year: int) -> Century:
        current = self._current
        if current is None or current.snapshot.year != year:
            current = read_century(self.build, year)
            self._entities.setdefault(year, current.entities)
            self._current = current
        return current

    def _entities_until(self, century: int) -> list[Entity]:
        rows: list[Entity] = []
        for record in self.build.centuries:
            if record.year > century:
                break
            if record.year not in self._entities:
                self._entities[record.year] = read_century(self.build, record.year).entities
            rows.extend(self._entities[record.year])
        return rows

    def _names_until(self, century: int) -> tuple[Names, dict[Identity, Entity]]:
        entities = self._entities_until(century)
        if self._names is None or self._names[0] != century:
            self._names = (century, naming(self.scenario, entities, (), self._seed,
                                           self.planet.radius_km))
        return self._names[1], {e.id: e for e in entities}

    def _check_planet(self) -> None:
        """Refuse a planet this history was not built on: the same number of places, and
        the first century's towns at their mesh nodes."""
        first = self._century(self.build.centuries[0].year)
        place = first.snapshot.tables["place"]
        if place.rows != len(self.planet.land):
            raise ValueError(
                f"{self.build.path} was built on a planet of {place.rows:,} mesh nodes, not "
                f"the {len(self.planet.land):,} of the planet shown.")
        towns = first.snapshot.tables.get("town")
        if towns is None or not towns.rows:
            return
        rows = {e.id: e for e in first.entities if e.kind is EntityKind.TOWN}
        nodes = towns.columns["node"][:64]
        lon, lat = _node_lonlat(self.planet.xyz, nodes)
        for k, number in enumerate(towns.columns["identity"][:64].tolist()):
            entity = rows.get(generated_of(EntityKind.TOWN, int(number)))
            where = None if entity is None else entity.where
            if where is None or where.lon is None or where.lat is None:
                continue
            if abs((where.lon - lon[k] + 180) % 360 - 180) > 1e-5 or abs(
                    where.lat - lat[k]) > 1e-5:
                raise ValueError(f"{self.build.path} was built on another planet: its towns "
                                 "do not stand on the mesh nodes of the planet shown.")

    # The layers

    def overlays(self, year: int) -> OverlaySet:
        """Every history layer at ``year``, with what the build cannot feed."""
        century = self.century_of(year)
        rows = self._century(century)
        names, entities = self._names_until(century)
        return _State(self, rows.snapshot.tables, rows.events, names, entities,
                      year).drawn(self.layer_ids)


class CampaignOverlays(HistoryOverlays):
    """The overlays of a campaign at its present, on the planet its build was built on.
    ``rows`` are the campaign's up to the present, as its pages tell them, and ``state``
    gives the snapshot of that day; it is asked for once the planet is known to fit."""

    layer_ids = tuple(layer for layer in LAYERS if layer not in (DIVIDED, RELATIONS))

    def __init__(self, folder: Path, build: Path, planet: OverlayPlanet, *,
                 present: StandardDate, rows: Sequence[CenturyRows], names: Names,
                 state: Callable[[], Snapshot]) -> None:
        super().__init__(build, planet)
        self.folder = folder
        self.present = present
        self._state = _State(self, state().tables, rows[-1].events, names,
                             {e.id: e for century in rows for e in century.entities},
                             present.year)

    @property
    def name(self) -> str:
        return self.folder.name

    @property
    def years(self) -> tuple[int, int]:
        return self.present.year, self.present.year

    def caption(self, year: int) -> str:
        return (f"Campaign {self.name}, {short_date(self.present)}: who holds what on that day. "
                "People, faiths, roads and the sizes of towns are those of the century before "
                "the campaign began.")

    def overlays(self, year: int) -> OverlaySet:
        """Every layer at the present, whatever ``year`` is asked for."""
        return self._state.drawn(self.layer_ids)


def _lines(data: bytes) -> list[dict[str, Any]]:
    return [cast(dict[str, Any], json.loads(line))
            for line in data.decode("utf-8").splitlines() if line.strip()]


class PlayerOverlays:
    """The overlays of a player export on the planet its build was built on
    (``map_overlays.OverlaySource`` and ``KnownLand``): only what the export holds, at its
    date, under its opaque keys. Every file it reads is checked against the export's
    manifest first."""

    source = HISTORY
    layer_ids = (KINGDOMS, TOWNS, CAPITALS, NAMES, UNKNOWN)
    planet_sha256 = None  # an export does not name its planet, which the players may not have

    def __init__(self, path: Path, planet: OverlayPlanet) -> None:
        self.path = path
        self.planet = planet
        manifest = read_manifest(path)
        self._files = cast(dict[str, dict[str, Any]], manifest.get("files", {}))
        observer = cast(dict[str, Any], manifest.get("observer", {}))
        self.date = int(cast(dict[str, Any], observer.get("date", {}))["year"])
        people = observer.get("people")
        if not isinstance(people, str):
            raise ValueError(f"{path} does not name the people its names are read by; "
                             "export it again.")
        self.people = people
        try:
            present = decode_archive(self._read(PRESENT), str(path / PRESENT))
        except ArchiveError as error:
            raise ValueError(str(error)) from None
        self.place_kingdom = np.asarray(present["place"]["kingdom"], dtype=np.int64)
        self.kingdom_ids = [str(k) for k in present["kingdom"]["id"].tolist()]
        town = present.get("town", {})
        self.town_ids = [str(t) for t in town.get("id", np.zeros(0, np.str_)).tolist()]
        self.town_node = np.asarray(town.get("node", np.zeros(0)), dtype=np.int64)
        self.town_band = np.asarray(town.get("band", np.zeros(0)), dtype=np.int64)
        self.mask: KnownMask = decode_mask(self._read(KNOWN), str(path / KNOWN))
        self.names = self._observer_names()
        self.capitals = self._capitals()
        self._check_planet()

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def years(self) -> tuple[int, int]:
        return self.date, self.date

    def caption(self, year: int) -> str:
        return (f"Player version {self.name}: what the party knows in year {self.date}; "
                "land it does not know is blank.")

    def _read(self, relative: str) -> bytes:
        """A file of the export after checking it against the manifest."""
        record = self._files.get(relative)
        if record is None:
            raise ValueError(f"{self.path} is not a complete player export: no {relative}.")
        data = (self.path / relative).read_bytes()
        if sha256(data).hexdigest() != record.get("sha256"):
            raise ValueError(f"{self.path / relative} does not match the export's manifest.")
        return data

    def _rows(self, name: str) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for relative in sorted(r for r in self._files
                               if r.startswith(PLAYER_CENTURIES + "/") and r.endswith(name)):
            rows.extend(_lines(self._read(relative)))
        return rows

    def _observer_names(self) -> dict[str, str]:
        """The observer's name of every exported row: the row by the people the manifest
        names, not another people's name or a renaming."""
        names: dict[str, str] = {}
        for row in _lines(self._read(PLAYER_NAMES)):
            if row.get("by") == self.people and "from" not in row and "until" not in row:
                names.setdefault(str(row["id"]), str(row["name"]))
        if ACCOUNTS in self._files:  # by day: a thing known by them alone has its latest name
            names = {str(row["id"]): str(row["name"])
                     for row in _lines(self._read(ACCOUNTS))} | names
        return names

    def _capitals(self) -> dict[str, str]:
        """Town to kingdom, for the ``capital_of`` facts the export holds at its date."""
        held: dict[tuple[str, str], bool] = {}
        for row in self._rows("facts.jsonl"):
            if row.get("p") != "capital_of" or row.get("o") is None:
                continue
            if int(cast(dict[str, Any], row.get("at", {})).get("year", self.date + 1)) \
                    > self.date:
                continue
            held[(str(row["s"]), str(row["o"]))] = row.get("op") == "set"
        return {town: kingdom for (town, kingdom), on in held.items() if on}

    def _check_planet(self) -> None:
        """Refuse a planet the export's build was not built on: the same number of
        places, and its towns placed exactly at their mesh nodes."""
        nodes = len(self.planet.land)
        if len(self.place_kingdom) != nodes or (len(self.town_node) and (
                self.town_node.min() < 0 or self.town_node.max() >= nodes)):
            raise ValueError(f"{self.path} was made on a planet of {len(self.place_kingdom):,} "
                             f"mesh nodes, not the {nodes:,} of the planet shown.")
        at = dict(zip(self.town_ids, self.town_node.tolist(), strict=True))
        checked = 0
        for row in self._rows("entities.jsonl"):
            where = cast(dict[str, Any], row.get("where") or {})
            node = at.get(str(row.get("id")))
            cell = str(where.get("cell", ""))
            if node is None or "lon" not in where or not cell.startswith(f"{IDENTITY_LEVEL}/"):
                continue
            lon, lat = _node_lonlat(self.planet.xyz, np.array([node]))
            if abs((float(where["lon"]) - lon[0] + 180) % 360 - 180) > 1e-5 or abs(
                    float(where["lat"]) - lat[0]) > 1e-5:
                raise ValueError(f"{self.path} was made on another planet: its towns do not "
                                 "stand on the mesh nodes of the planet shown.")
            checked += 1
            if checked >= 64:
                break

    def known_levels(self, lon: F64, lat: F64) -> NDArray[np.int8]:
        return known_level(self.mask, lon, lat, self.planet.radius_km)

    def overlays(self, year: int) -> OverlaySet:
        """The export's layers at its date, whatever ``year`` is asked for."""
        planet = self.planet
        count = len(self.kingdom_ids)
        region = np.where(self.place_kingdom >= 0, self.place_kingdom, -1).astype(np.int32)
        pairs = region_neighbours(planet.edges, region)
        lon, lat, area = region_centres(planet.xyz, planet.area_m2, region, count)
        order = sorted(range(count), key=lambda k: (-area[k], self.kingdom_ids[k]))
        preferred = [int.from_bytes(sha256(k.encode()).digest()[:4], "big")
                     for k in self.kingdom_ids]
        colour = PALETTE[distinct_colours(count, pairs, order, preferred, len(PALETTE))]
        fill = np.concatenate((colour, np.full((count, 1), KINGDOM_ALPHA, np.uint8)), axis=1)
        land = planet.land
        texts = [self.names.get(k, "") for k in self.kingdom_ids]
        kingdoms = area_overlay(
            planet.edges, region, fill,
            outline=lambda own, other, across: ((other >= 0) & (own > other)) | (
                (other < 0) & land[across]),
            outline_colour=np.tile(np.array(BORDER, np.uint8), (count, 1)), outline_width=1.5,
            ids=self.kingdom_ids, names=texts)
        labels: list[Labels] = []
        named = [k for k in range(count) if texts[k] and area[k] > 0]
        if named:
            area_km2 = area[named] / 1e6
            labels.append(Labels.of(
                lon[named], lat[named], [texts[k].upper() for k in named],
                size=np.clip(8.0 + 2.0 * np.log10(np.maximum(area_km2, 1.0) / 1000.0), 10, 20),
                rank=0.85, span_km=np.sqrt(area_km2), colour=LABEL_INK, of_layer=KINGDOMS,
                ids=[self.kingdom_ids[k] for k in named]))

        band = np.clip(self.town_band, 0, len(BAND_RADIUS_PX) - 1)
        tlon, tlat = _node_lonlat(planet.xyz, self.town_node)
        radius = np.array(BAND_RADIUS_PX)[band]
        rank = (band + 1) / len(BAND_RADIUS_PX) * 0.9
        town_names = [self.names.get(t, "") for t in self.town_ids]
        towns = Points.of(tlon, tlat, radius=radius, fill=TOWN_FILL, outline=TOWN_OUTLINE,
                          rank=rank, spacing=TOWN_SPACING_PX, ids=self.town_ids,
                          names=town_names)
        shown = [k for k in range(len(town_names)) if town_names[k]]
        labels.append(Labels.of(tlon[shown], tlat[shown], [town_names[k] for k in shown],
                                size=9.0 + band[shown] / 2, rank=0.2 + 0.6 * rank[shown],
                                offset=radius[shown], colour=LABEL_INK, of_layer=TOWNS,
                                ids=[self.town_ids[k] for k in shown]))

        seats = [k for k, t in enumerate(self.town_ids) if t in self.capitals]
        capitals = Points.of(tlon[seats], tlat[seats], radius=CAPITAL_PX, fill=CAPITAL_FILL,
                             outline=TOWN_OUTLINE, shape=Shape.STAR, rank=0.95, keep=True,
                             ids=[self.town_ids[k] for k in seats],
                             names=[town_names[k] for k in seats])
        crowned = [k for k in seats if town_names[k]]
        labels.append(Labels.of(tlon[crowned], tlat[crowned], [town_names[k] for k in crowned],
                                size=13.0, rank=0.9, offset=CAPITAL_PX, colour=LABEL_INK,
                                of_layer=CAPITALS, ids=[self.town_ids[k] for k in crowned]))
        layers: dict[str, Overlay] = {KINGDOMS: kingdoms, TOWNS: towns, CAPITALS: capitals,
                                      NAMES: _joined(labels)}
        return OverlaySet(layers)


def _joined(groups: list[Labels]) -> Labels:
    if not groups:
        return Labels.of([], [], [], size=10.0, rank=0.0)
    return Labels(
        np.concatenate([g.lon for g in groups]), np.concatenate([g.lat for g in groups]),
        tuple(t for g in groups for t in g.text), np.concatenate([g.size for g in groups]),
        np.concatenate([g.rank for g in groups]), np.concatenate([g.span_km for g in groups]),
        np.concatenate([g.offset for g in groups]), np.concatenate([g.colour for g in groups]),
        np.concatenate([g.halo for g in groups]), tuple(o for g in groups for o in g.of_layer),
        tuple(i for g in groups for i in g.ids),
    )


type Made = tuple[str, Overlay, Labels | None]


class _State:
    """One year's tables and rows, and the layers made from them."""

    def __init__(self, source: HistoryOverlays, tables: Mapping[str, Table],
                 events: Iterable[Event], names: Names, entities: Mapping[Identity, Entity],
                 year: int) -> None:
        self.planet = source.planet
        self.scenario = source.scenario
        self.year = year
        self.events = events
        self.names = names
        self.entities = entities
        self.place = tables["place"].columns
        self.kingdom = tables["kingdom"].columns
        self.tables = tables
        self.land = source.planet.land
        count = len(self.kingdom["identity"])
        self.kingdom_ids = [generated_of(EntityKind.KINGDOM, int(n))
                            for n in self.kingdom["identity"].tolist()]
        self.kingdom_names = [self.name(i) for i in self.kingdom_ids]
        region = self.place["kingdom"].astype(np.int32)
        self.region = np.where(region >= 0, region, -1).astype(np.int32)
        pairs = region_neighbours(source.planet.edges, self.region)
        power = self.kingdom["power"]
        numbers = self.kingdom["identity"].astype(np.uint64)
        order = np.lexsort((numbers, -power)).tolist()
        preferred = (numbers % np.uint64(len(PALETTE))).astype(np.int64).tolist()
        self.colour = PALETTE[distinct_colours(count, pairs, order, preferred, len(PALETTE))]
        self.centre_lon, self.centre_lat, self.area_m2 = region_centres(
            self.planet.xyz, self.planet.area_m2, self.region, count)
        capital = self.kingdom["capital"].astype(np.int64)
        self.capital = np.where(capital >= 0, capital, self.kingdom["heart"].astype(np.int64))

    def drawn(self, fed: Collection[str]) -> OverlaySet:
        """The layers among ``fed`` and the labels of all of them."""
        layers: dict[str, Overlay] = {}
        labels: list[Labels] = []
        for layer, make in {
                KINGDOMS: self.kingdoms, EMPIRES: self.empires, LEAGUES: self.leagues,
                FAITHS: self.faiths, DIVIDED: self.divided, RELATIONS: self.relations,
                ROADS: self.roads, STRONGHOLDS: self.strongholds, TOWNS: self.towns,
                CAPITALS: self.capitals, MARCHES: self.marches, RAIDS: self.raids}.items():
            if layer not in fed:
                continue
            _, layers[layer], named = make()
            if named is not None:
                labels.append(named)
        layers[NAMES] = _joined(labels)
        return OverlaySet(layers, {MARCHES: MISSING_WAYS, RAIDS: MISSING_RAIDS})

    def name(self, identity: Identity) -> str:
        try:
            return self.names.lookup(identity, None, self.year)
        except LookupError:
            return ""

    def born(self, identity: Identity) -> int | None:
        entity = self.entities.get(identity)
        return None if entity is None else entity.born.year

    def _land_edge(self) -> Callable[[NDArray[np.int64], NDArray[np.int32], NDArray[np.int32]],
                                     B]:
        land = self.land
        return lambda own, other, across: (other != own) & ((other >= 0) | land[across])

    def _area_labels(self, layer: str, lon: F64, lat: F64, area_m2: F64, texts: list[str],
                     ids: list[str], *, rank: float, bigger: float = 0.0,
                     colour: object = LABEL_INK) -> Labels | None:
        keep = [k for k in range(len(texts)) if texts[k] and area_m2[k] > 0]
        if not keep:
            return None
        area_km2 = area_m2[keep] / 1e6
        size = np.clip(8.0 + 2.0 * np.log10(np.maximum(area_km2, 1.0) / 1000.0), 10.0, 20.0)
        return Labels.of(
            lon[keep], lat[keep], [texts[k] for k in keep], size=size + bigger,
            rank=rank + 0.05 * np.clip(np.log10(np.maximum(area_km2, 1.0)) / 7.0, 0, 1),
            span_km=np.sqrt(area_km2), colour=colour, of_layer=layer,
            ids=[ids[k] for k in keep])

    def kingdoms(self) -> Made:
        count = len(self.kingdom_ids)
        fill = np.concatenate((self.colour, np.full((count, 1), KINGDOM_ALPHA, np.uint8)),
                              axis=1)
        land = self.land
        ids = [str(i) for i in self.kingdom_ids]
        areas = area_overlay(
            self.planet.edges, self.region, fill,
            outline=lambda own, other, across: ((other >= 0) & (own > other)) | (
                (other < 0) & land[across]),
            outline_colour=np.tile(np.array(BORDER, np.uint8), (count, 1)), outline_width=1.5,
            ids=ids, names=self.kingdom_names)
        labels = self._area_labels(KINGDOMS, self.centre_lon, self.centre_lat, self.area_m2,
                                   [n.upper() for n in self.kingdom_names], ids, rank=0.85)
        return KINGDOMS, areas, labels

    def empires(self) -> Made:
        crown = self.kingdom["crown"].astype(np.int64)
        count = len(crown)
        heads = np.unique(crown[crown != np.arange(count)])
        bloc = np.full(count, -1, dtype=np.int64)
        index = {int(c): b for b, c in enumerate(heads.tolist())}
        for k in range(count):
            bloc[k] = index.get(int(crown[k]), -1)
        region = np.where(self.region >= 0, bloc[np.maximum(self.region, 0)], -1)
        colour = (self.colour[heads].astype(np.float64) * 0.6).astype(np.uint8)
        band = np.concatenate((colour, np.full((len(heads), 1), BLOC_ALPHA, np.uint8)), axis=1)
        fill = band.copy()
        fill[:, 3] = 0
        head_list: list[int] = [int(c) for c in heads]
        ids = [str(self.kingdom_ids[c]) for c in head_list]
        texts = [self.kingdom_names[c] for c in head_list]
        areas = area_overlay(self.planet.edges, region.astype(np.int32), fill,
                             outline=self._land_edge(), outline_colour=band,
                             outline_width=BLOC_BAND_PX, ids=ids, names=texts)
        empire = self.kingdom["empire"].astype(bool)
        widths = np.array([EMPIRE_BAND_PX if empire[heads[ids.index(i)]] else BLOC_BAND_PX
                           for i in areas.outline.ids])
        outline = replace(areas.outline, width=widths) if len(widths) else areas.outline
        areas = replace(areas, outline=outline)
        lon, lat, area = region_centres(self.planet.xyz, self.planet.area_m2, region,
                                        len(heads))
        great = [k for k, c in enumerate(head_list) if empire[c]]
        labels = self._area_labels(
            EMPIRES, lon[great], lat[great], area[great], [texts[k].upper() for k in great],
            [ids[k] for k in great], rank=0.92, bigger=3.0) if great else None
        return EMPIRES, areas, labels

    def leagues(self) -> Made:
        table = self.tables.get("league")
        first = table.columns["first"].astype(np.int64) if table is not None else np.zeros(0)
        keys: list[int] = [int(k) for k in table.columns["key"]] if table is not None else []
        index = {int(f): n for n, f in enumerate(first.tolist())}
        member = self.kingdom["league"].astype(np.int64)
        of_kingdom = np.array([index.get(int(m), -1) for m in member.tolist()], dtype=np.int64)
        region = np.where(self.region >= 0, of_kingdom[np.maximum(self.region, 0)]
                          if len(of_kingdom) else -1, -1).astype(np.int32)
        ids = [str(generated_of(EntityKind.LEAGUE, k)) for k in keys]
        texts = [self.name(generated_of(EntityKind.LEAGUE, k)) for k in keys]
        fill = np.tile(np.array([*LEAGUE[:3], 0], np.uint8), (len(keys), 1))
        areas = area_overlay(self.planet.edges, region, fill, outline=self._land_edge(),
                             outline_colour=np.tile(np.array(LEAGUE, np.uint8), (len(keys), 1)),
                             outline_width=2.0, dashed=True, ids=ids, names=texts)
        lon, lat, area = region_centres(self.planet.xyz, self.planet.area_m2, region, len(keys))
        labels = self._area_labels(LEAGUES, lon, lat, area, texts, ids, rank=0.6,
                                   colour=(16, 92, 92, 255))
        return LEAGUES, areas, labels

    def faiths(self) -> Made:
        faiths = self.scenario.faiths
        belief = self.place["belief"].astype(np.int64)
        people = self.place["people"]
        region = np.where(self.land & (belief > 0) & (people > 0), belief - 1, -1)
        region = np.where(region < len(faiths), region, -1).astype(np.int32)
        colours = FAITH_PALETTE[np.arange(len(faiths)) % len(FAITH_PALETTE)]
        fill = np.concatenate((colours, np.full((len(faiths), 1), FAITH_ALPHA, np.uint8)),
                              axis=1)
        ids = [str(f.id) for f in faiths]
        texts = [self.name(f.id) for f in faiths]
        areas = area_overlay(self.planet.edges, region, fill, outline=None, ids=ids,
                             names=texts)
        lon, lat, area = region_centres(self.planet.xyz, self.planet.area_m2, region,
                                        len(faiths))
        labels = self._area_labels(FAITHS, lon, lat, area, texts, ids, rank=0.55,
                                   colour=(40, 30, 60, 255))
        return FAITHS, areas, labels

    def divided(self) -> Made:
        region = np.where(self.land & self.place["divided"].astype(bool), 0, -1).astype(np.int32)
        areas = area_overlay(self.planet.edges, region, np.array([DIVIDED_FILL], np.uint8),
                             outline=None, ids=["divided"], names=["Land disposed to division"])
        return DIVIDED, areas, None

    def relations(self) -> Made:
        crown = self.kingdom["crown"].astype(np.int64)
        lord = self.kingdom["lord"].astype(np.int64)
        code = self.kingdom["code"]
        lon, lat = _node_lonlat(self.planet.xyz, self.capital)
        parts: list[tuple[F64, F64]] = []
        colours: list[tuple[int, int, int, int]] = []
        widths: list[float] = []
        heads = [int(c) for c in np.flatnonzero(crown == np.arange(len(crown)))]
        for i, a in enumerate(heads):
            for b in heads[i + 1:]:
                style = RELATION_STYLE.get(int(code[a, b]))
                if style is not None:
                    parts.append(great_circle((float(lon[a]), float(lon[b])),
                                              (float(lat[a]), float(lat[b]))))
                    colours.append(style[0])
                    widths.append(style[1])
        for k in (int(n) for n in np.flatnonzero(lord >= 0)):
            over = int(lord[k])
            parts.append(great_circle((float(lon[k]), float(lon[over])),
                                      (float(lat[k]), float(lat[over]))))
            colours.append(CLIENT_STYLE[0])
            widths.append(CLIENT_STYLE[1])
        lines = Lines.of(parts, colour=np.array(colours, np.uint8).reshape(-1, 4),
                         width=np.array(widths), rank=0.7)
        return RELATIONS, lines, None

    def roads(self) -> Made:
        road, nodes = self.tables.get("road"), self.tables.get("road_node")
        if road is None or nodes is None or not road.rows:
            return ROADS, Lines.of([], colour=np.zeros((0, 4), np.uint8)), None
        first = road.columns["first"].astype(np.int64)
        path = nodes.columns["node"].astype(np.int64)
        ends = np.append(first[1:], len(path))
        klass = road.columns["class"].astype(np.int64)
        kind = road.columns["kind"].astype(np.int64)
        lon, lat = _node_lonlat(self.planet.xyz, path)
        keep = [k for k in range(road.rows) if ends[k] - first[k] >= 2]
        parts = [(lon[first[k]:ends[k]], lat[first[k]:ends[k]]) for k in keep]
        grade = np.clip(klass[keep], 2, 4)
        sea = kind[keep] == SEA_LANE
        lines = Lines.of(
            parts, colour=np.where(sea[:, None], np.array(ROAD_SEA, np.uint8),
                                   np.array(ROAD_LAND, np.uint8)).astype(np.uint8),
            width=[ROAD_WIDTH_PX[int(g)] for g in grade.tolist()], rank=grade / 4.0,
            min_scale=[ROAD_SCALE[int(g)] for g in grade.tolist()], dashed=sea)
        return ROADS, lines, None

    def _towns(self) -> tuple[NDArray[np.int64], list[Identity]]:
        """Rows of the town table that stand at the year, and every row's identity."""
        towns = self.tables["town"].columns
        ids = [generated_of(EntityKind.TOWN, int(n)) for n in towns["identity"].tolist()]
        standing = [k for k, identity in enumerate(ids)
                    if (born := self.born(identity)) is None or born <= self.year]
        return np.array(standing, dtype=np.int64), ids

    def towns(self) -> Made:
        towns = self.tables["town"].columns
        standing, ids = self._towns()
        size = towns["size"][standing]
        level = towns["level"][standing].astype(np.int64)
        lon, lat = _node_lonlat(self.planet.xyz, towns["node"][standing])
        radius = np.clip(1.0 + 1.1 * np.log10(np.maximum(size, 1.0) / 150.0), 1.0, 5.0)
        rank = np.clip(np.log10(np.maximum(size, 1.0)) / 5.5, 0.0, 1.0)
        rows: list[int] = [int(k) for k in standing]
        text_ids = [str(ids[k]) for k in rows]
        texts = [self.name(ids[k]) for k in rows]
        points = Points.of(lon, lat, radius=radius, fill=TOWN_FILL, outline=TOWN_OUTLINE,
                           rank=rank, spacing=TOWN_SPACING_PX, ids=text_ids, names=texts)
        named = [k for k in range(len(texts)) if texts[k]]
        labels = Labels.of(lon[named], lat[named], [texts[k] for k in named],
                           size=9.0 + level[named], rank=0.2 + 0.6 * rank[named],
                           offset=radius[named], colour=LABEL_INK, of_layer=TOWNS,
                           ids=[text_ids[k] for k in named])
        return TOWNS, points, labels

    def capitals(self) -> Made:
        towns = self.tables["town"].columns
        standing, ids = self._towns()
        at = {int(towns["node"][k]): int(k) for k in standing.tolist()}
        seat = towns["seat"].astype(np.int64)
        rows = [at[int(n)] for n in self.kingdom["capital"].tolist() if int(n) in at]
        rows = sorted(set(rows))
        imperial = np.array([seat[k] == 2 for k in rows], dtype=bool)
        lon, lat = _node_lonlat(self.planet.xyz, towns["node"][rows] if rows
                                else np.zeros(0, np.int64))
        radius = np.where(imperial, 7.0, 5.5)
        text_ids = [str(ids[k]) for k in rows]
        texts = [self.name(ids[k]) for k in rows]
        points = Points.of(lon, lat, radius=radius, fill=CAPITAL_FILL, outline=TOWN_OUTLINE,
                           shape=Shape.STAR, rank=np.where(imperial, 1.0, 0.95), keep=True,
                           ids=text_ids, names=texts)
        named = [k for k in range(len(texts)) if texts[k]]
        labels = Labels.of(lon[named], lat[named], [texts[k] for k in named],
                           size=np.where(imperial[named], 14.0, 13.0),
                           rank=np.where(imperial[named], 0.95, 0.9), offset=radius[named],
                           colour=LABEL_INK, of_layer=CAPITALS, ids=[text_ids[k] for k in named])
        return CAPITALS, points, labels

    def strongholds(self) -> Made:
        table = self.tables.get("stronghold")
        if table is None or not table.rows:
            return STRONGHOLDS, Points.of([], [], radius=3.0, fill=(0, 0, 0, 255)), None
        nodes = table.columns["node"].astype(np.int64)
        kinds = table.columns["kind"].astype(np.int64)
        lon, lat = _node_lonlat(self.planet.xyz, nodes)
        by_cell = {str(e.where.cell): e for e in self.entities.values()
                   if e.kind is EntityKind.STRONGHOLD and e.where.cell is not None}
        keep: list[int] = []
        ids: list[str] = []
        for k in range(len(nodes)):
            entity = by_cell.get(str(cell_of(float(lon[k]), float(lat[k]))))
            if entity is not None and entity.born.year > self.year:
                continue
            keep.append(k)
            ids.append(str(entity.id) if entity is not None else "")
        styles = [STRONGHOLD_STYLE.get(int(kinds[k]), STRONGHOLD_STYLE[0]) for k in keep]
        points = Points.of(lon[keep], lat[keep], radius=3.5,
                           fill=np.array([s[1] for s in styles], np.uint8).reshape(-1, 4),
                           outline=TOWN_OUTLINE, shape=[s[0] for s in styles], rank=0.5,
                           ids=ids)
        return STRONGHOLDS, points, None

    def _events(self, layer: str, styles: Mapping[EventKind, EventStyle]) -> Made:
        chosen: list[tuple[Event, float, float]] = []
        for event in self.events:
            if event.kind not in styles or event.start.year > self.year:
                continue
            where = event.where
            if (where.lon is None or where.lat is None) and where.at is not None:
                found = self.entities.get(where.at)
                where = where if found is None else found.where
            if where.lon is None or where.lat is None:
                continue
            chosen.append((event, where.lon, where.lat))
        style = [styles[e.kind] for e, _, _ in chosen]
        points = Points.of([c[1] for c in chosen], [c[2] for c in chosen], radius=4.5,
                           fill=np.array([s[1] for s in style], np.uint8).reshape(-1, 4),
                           outline=TOWN_OUTLINE, shape=[s[0] for s in style],
                           rank=[s[2] for s in style],
                           ids=[str(e.id) for e, _, _ in chosen],
                           names=[e.kind.value for e, _, _ in chosen])
        return layer, points, None

    def marches(self) -> Made:
        return self._events(MARCHES, WAR_STYLE)

    def raids(self) -> Made:
        return self._events(RAIDS, RAID_STYLE)
