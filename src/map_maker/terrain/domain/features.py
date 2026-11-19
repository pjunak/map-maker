"""Natural features of a planet: families, sub-kinds and the finder's fixed limits (LW-I6).

A feature is a named-able thing of the land or the sea that a planet build holds: a
sea, a bay, an island, a range, a peak, a forest. The finder reads a planet build
only, and its rules and limits are fixed and versioned by ``ALGORITHM``, bumped
whenever outputs change. No scenario setting changes them: a scenario may only hide
or rename a feature.

A feature's identity is ``feature-<key>``, the key a hash of ``feature_<family>``,
year 0, the level-12 cell of its anchor and a counter (the data model's generated
key); the finder stores the cell and the counter, history makes the key.
"""

from dataclasses import dataclass
from math import isfinite

import numpy as np
from numpy.typing import NDArray

type F64 = NDArray[np.float64]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]

ALGORITHM = "planet-features-v1"
IDENTITY_LEVEL = 12  # cell level of an anchor's identity (as history's ``ids``)

# Fixed list, grown by addition: stored files hold indices into it.
FAMILIES = (
    "sea", "bay", "strait", "island", "archipelago", "peninsula", "isthmus", "range",
    "peak", "pass", "landform", "forest", "desert", "ice", "lake", "river",
)
FOREST_CLASSES = (
    "taiga", "temperate rainforest", "temperate broadleaf forest",
    "cold-temperate mixed forest", "tropical rainforest", "tropical seasonal forest",
)
# Sub-kinds of each family, also grown by addition. Rivers wait for river identity.
SUB_KINDS: dict[str, tuple[str, ...]] = {
    "sea": ("ocean", "sea"),
    "bay": ("gulf", "bay", "inlet"),
    "strait": ("strait",),
    "island": ("continent", "island"),
    "archipelago": ("archipelago",),
    "peninsula": ("peninsula",),
    "isthmus": ("isthmus",),
    "range": ("system", "range"),
    "peak": ("peak", "volcano"),
    "pass": ("pass",),
    "landform": ("hills", "plateau", "trap plateau", "plain", "basin", "mountains"),
    "forest": FOREST_CLASSES,
    "desert": ("hot desert", "cold desert"),
    "ice": ("ice sheet", "ice cap"),
    "lake": ("lake", "salt lake"),
    "river": (),
}
# A feature's parent is the smallest feature of these families holding its anchor.
PARENT_FAMILIES: dict[str, tuple[str, ...]] = {
    "bay": ("bay", "strait", "sea"),
    "strait": ("sea",),
    "island": ("archipelago",),
    "archipelago": ("archipelago",),
    "peninsula": ("peninsula", "island"),
    "isthmus": ("peninsula", "island"),
    "range": ("range",),
    "peak": ("range",),
    "pass": ("range",),
}

MIN_NODES = 4  # every feature holds at least four mesh nodes
KM2 = 1e6

# Seas: the merge tree of the distance from land over the sea.
SEA_KM2 = 20_000.0  # a necked sea's area at closing; a separate water body's area
SEA_RELATIVE = 0.5  # a sea's neck is at most half as wide as the sea (relative persistence)
OCEAN_PERSISTENCE_M = 500e3  # a branch this persistent with OCEAN_KM2 is kept whatever its neck
OCEAN_KM2 = 1e6
OCEAN_CENTRE_M = 1_000e3  # a sea whose centre lies this far from land is an ocean

# Thin parts of the sea and the land, at half-widths R of a ladder of rungs.
RUNGS_M = (25e3, 50e3, 100e3, 200e3, 400e3)
RUNG_SPACINGS = 3.0  # a rung is used when R spans at least this many mesh spacings
THIN_SPLIT = 0.5  # a branch of a thin part is a part of its own from persistence R/2
THIN_REACH = 0.5  # a part is kept when it reaches R/2 from the thick part...
# ...and its area is at least R^2 (and four nodes). Going up the ladder, a part that
# holds one part of the rung below and less than this times its first area is it grown.
THIN_GROWTH = 2.5
GULF_KM2 = 100_000.0
STRAIT_WIDTH_M = 200e3  # thin sea touching two thick parts is a strait up to this width
SAME_SEA_SHARE = 0.5  # a bay sharing this share of nodes both ways with a sea is that sea

# Islands and archipelagos.
CONTINENT_KM2 = 5e6
ARCHIPELAGO_ISLANDS = 3
ARCHIPELAGO_GAP = 2.0  # its gap to other land is at least this times its largest inside

# Mountains: the merge tree of height over land.
SYSTEM_PROMINENCE_M = 1_500.0
SYSTEM_KM2 = 100_000.0
RANGE_PROMINENCE_M = 500.0
RANGE_KM2 = 5_000.0  # a range's area at closing; also any range's or system's extent
RANGE_OWN_SHARE = 0.8  # a range that is its system's own branch and holds this share is not apart
PEAK_PROMINENCE_M = 300.0
VOLCANO_HEIGHT_M = 1_500.0  # an extinct volcano is a feature from this height
VALLEY_KM2 = 2_000.0  # a valley is a river segment draining this much

# Landform classes, from relief within RELIEF_M and height, smoothed over SMOOTH_M.
RELIEF_M = 50e3
SMOOTH_M = 100e3
MOUNTAIN_RELIEF_M = (600.0, 1_000.0)
MOUNTAIN_HEIGHT_M = (2_000.0, 3_000.0)
HILL_RELIEF_M = (200.0, 400.0)
PLATEAU_HEIGHT_M = (450.0, 750.0)
LANDFORM_KM2 = 50_000.0
LANDFORM_NECK = 0.3  # regions split where a neck is at most this share of their depth
BASIN_SEDIMENT_M = 100.0  # a plain with half its extent on this much sediment is a basin
TRAP_BASALT = 0.5  # a plateau with half its extent on this much flood basalt is a trap plateau

# Cover regions, split where a neck is at most half their depth.
COVER_NECK = 0.5
FOREST_KM2 = 10_000.0
DESERT_KM2 = 10_000.0
DESERT_DRY = 0.5  # share of ground bare for want of water
HOT_DESERT_C = 18.0  # median annual temperature of a hot desert
ICE_M = 50.0
ICE_KM2 = 10_000.0
ICE_SHEET_KM2 = 100_000.0

# Extents and labels.
EXTENT_CELL_SPACINGS = 0.8  # extent cells at a face's centre are at most this many spacings
SPINE_POINTS = 32
SPINE_SMOOTH_NODES = 5

# Landform classes at nodes (``landform_classes``): -1 off land.
MOUNTAINS, HILLS, PLATEAU, PLAIN, ICE = 0, 1, 2, 3, 4


def family_index(family: str) -> int:
    try:
        return FAMILIES.index(family)
    except ValueError:
        raise ValueError(f"Unknown feature family {family!r}.") from None


def sub_kind_index(family: str, sub_kind: str) -> int:
    try:
        return SUB_KINDS[family].index(sub_kind)
    except (KeyError, ValueError):
        raise ValueError(f"Unknown sub-kind {sub_kind!r} of family {family!r}.") from None


@dataclass(frozen=True, slots=True, eq=False)
class Feature:
    """One natural feature as the finder leaves it.

    ``anchor`` is the node of its most stable point, which fixes its identity
    (``cell`` and ``counter``; a volcano's anchor position is its listed position);
    ``label`` the node a label centres on (the core of an area, the summit, saddle or
    neck of a point). ``extent`` holds half-open ranges of cell indices at the
    file's extent level; ``cap`` the unit centre of its nodes and the largest angle
    (radians) from it. Measures that do not apply are NaN.
    """

    family: str
    sub_kind: str
    anchor: int
    anchor_xyz: F64  # (3,)
    cell: tuple[int, int, int]  # level-12 face, i, j of the anchor
    counter: int
    parent: int  # index of the parent feature, -1 for none
    depth: int  # number of ancestors
    point: bool  # a point feature: its extent is its anchor's cell
    label: int
    label_xyz: F64  # (3,)
    tip: int  # a peninsula's tip node, -1 otherwise
    size_km2: float
    area_km2: float  # of its extent's nodes; 0 for a point
    summit_m: float  # highest height of a range, peak or volcano; a pass's height
    prominence_m: float  # peak or range over its saddle (an island's top over the sea)
    saddle_depth_m: float  # a pass: the lower summit over its saddle
    width_m: float  # a bay, strait, peninsula or isthmus
    centre_m: float  # a sea: its centre's distance from land
    active: bool  # an active volcano
    depth_m: float  # largest distance from its extent's edge
    spine: F64  # (k, 3) unit vectors, at most SPINE_POINTS
    spine_m: float
    extent: I64  # (r, 2) sorted half-open ranges of cell indices
    cap: F64  # (4,): unit centre and largest angle

    def __post_init__(self) -> None:
        sub_kind_index(self.family, self.sub_kind)
        if self.counter < 0 or self.depth < 0 or self.parent < -1:
            raise ValueError("A feature's counter, depth and parent must not be negative.")
        if not (isfinite(self.size_km2) and self.size_km2 >= 0):
            raise ValueError(f"A feature's size must be finite, not {self.size_km2}.")

    @property
    def elongation(self) -> float:
        """Spine length squared over area (0 for a point)."""
        return self.spine_m**2 / (self.area_km2 * KM2) if self.area_km2 > 0 else 0.0


@dataclass(frozen=True, slots=True, eq=False)
class PlanetFeatures:
    """Every feature of a planet build, and per node and family the deepest one.

    ``members[family]`` gives, per mesh node, the index of the deepest feature of
    that family whose extent holds it (-1 for none). For ``landform`` it is the
    feature of the landform level that tiles the node's land: a landform, a mountain
    system or an ice feature.
    """

    radius_m: float
    spacing_m: float
    nodes: int
    extent_level: int
    features: tuple[Feature, ...]
    members: dict[str, I32]

    def __post_init__(self) -> None:
        if set(self.members) != set(FAMILIES):
            raise ValueError("Memberships must name every family.")
        for family, member in self.members.items():
            if member.shape != (self.nodes,):
                raise ValueError(f"Membership of {family} must hold one value per node.")
            if member.size and (member.min() < -1 or member.max() >= len(self.features)):
                raise ValueError(f"Membership of {family} names a feature that is not there.")
        for feature in self.features:
            if feature.parent >= len(self.features):
                raise ValueError("A feature's parent is not there.")
