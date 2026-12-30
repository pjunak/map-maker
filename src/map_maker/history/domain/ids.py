"""Identities of history's things and the world-fixed cells they begin in (ADR-0158).

An identity is ``kind-key``. A generated key is twelve characters of base32 (60 bits)
of a hash of the kind, the year the thing began, the cell where it began and a
counter, so a thing that arises again in the same year and cell after a regeneration
keeps its identity. An authored key is a name chosen by the owner; it must hold a
character outside the base32 alphabet or differ in length, so the two never collide.
A child event (a campaign, battle or siege of a war) has a key of its own: a hash of
its event kind, the war's identity, the cell of its place and a counter, with no date.

Cells are those of the equiangular cubed sphere of ``pipeline/planet_grid.py``: the
same faces in the same order, with ``2**level`` cells along each face edge. Level 12
cells are 2.3 km wide at a face's centre on a planet of 6,000 km radius.
"""

import re
from dataclasses import dataclass
from hashlib import sha256
from math import atan, cos, floor, isfinite, pi, radians, sin

BASE32 = "0123456789abcdefghjkmnpqrstvwxyz"  # Crockford's alphabet, lower case
KEY_LENGTH = 12  # characters of a generated key: 60 bits
IDENTITY_LEVEL = 12  # cell level of an identity's origin
MAX_LEVEL = 30

_KEY_DOMAIN = b"map-maker.history-key@1\x00"
_CHILD_DOMAIN = b"map-maker.history-child@1\x00"
_ACT_DOMAIN = b"map-maker.history-act@1\x00"
_EVENT_DOMAIN = b"map-maker.history-event@1\x00"
_WAY_DOMAIN = b"map-maker.history-way@1\x00"
EVENT_KIND = "event"  # the kind of every event's identity
_KIND = re.compile(r"[a-z][a-z0-9_]*", re.ASCII)
_KEY = re.compile(r"[a-z0-9]+(?:[_-][a-z0-9]+)*", re.ASCII)
_CELL = re.compile(r"(0|[1-9][0-9]*)/([0-5])/(0|[1-9][0-9]*)/(0|[1-9][0-9]*)", re.ASCII)

# Each cube face: the axis through its centre and the two axes its angles turn about,
# ordered +X, -X, +Y, -Y, +Z, -Z as ``planet_grid.FACE_AXES``.
_FACE_AXES: tuple[tuple[tuple[int, int, int], ...], ...] = (
    ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    ((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
    ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
    ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
    ((0, 0, 1), (0, 1, 0), (-1, 0, 0)),
    ((0, 0, -1), (0, 1, 0), (1, 0, 0)),
)


def check_kind(kind: str) -> str:
    """A kind: lower-case ASCII letters, digits and underscores, starting with a letter."""
    if _KIND.fullmatch(kind) is None:
        raise ValueError(f"Kind {kind!r} must be lower-case letters, digits and underscores.")
    return kind


@dataclass(frozen=True)
class Identity:
    """``kind-key``: what a thing is and the key that tells it from others of its kind."""

    kind: str
    key: str

    def __post_init__(self) -> None:
        check_kind(self.kind)
        if _KEY.fullmatch(self.key) is None:
            raise ValueError(
                f"Key {self.key!r} must be lower-case letters and digits, "
                "optionally joined by single '-' or '_'."
            )

    def __str__(self) -> str:
        return f"{self.kind}-{self.key}"

    @classmethod
    def parse(cls, text: str) -> Identity:
        kind, dash, key = text.partition("-")
        if not dash:
            raise ValueError(f"Identity {text!r} must be 'kind-key'.")
        return cls(kind, key)

    @property
    def generated(self) -> bool:
        return is_generated_key(self.key)


def is_generated_key(key: str) -> bool:
    """Whether ``key`` has the form of a generated key."""
    return len(key) == KEY_LENGTH and all(c in BASE32 for c in key)


def authored(kind: str, key: str) -> Identity:
    """The identity of a thing set by hand; its key can never equal a generated one."""
    if is_generated_key(key):
        raise ValueError(
            f"Authored key {key!r} could be a generated key: use a letter outside "
            f"{BASE32!r} (i, l, o or u) or a length other than {KEY_LENGTH}."
        )
    return Identity(kind, key)


@dataclass(frozen=True)
class Cell:
    """A world-fixed cell ``level/face/i/j`` of the equiangular cubed sphere."""

    level: int
    face: int
    i: int
    j: int

    def __post_init__(self) -> None:
        if not 0 <= self.level <= MAX_LEVEL:
            raise ValueError(f"Cell level must be 0 to {MAX_LEVEL}, not {self.level}.")
        if not 0 <= self.face < 6:
            raise ValueError(f"Cell face must be 0 to 5, not {self.face}.")
        edge = 2**self.level
        if not (0 <= self.i < edge and 0 <= self.j < edge):
            raise ValueError(f"Cell {self} lies outside a face of {edge} cells per edge.")

    def __str__(self) -> str:
        return f"{self.level}/{self.face}/{self.i}/{self.j}"

    @classmethod
    def parse(cls, text: str) -> Cell:
        match = _CELL.fullmatch(text)
        if match is None:
            raise ValueError(f"Cell {text!r} must be 'level/face/i/j'.")
        level, face, i, j = (int(part) for part in match.groups())
        return cls(level, face, i, j)


def cell_of(lon: float, lat: float, level: int = IDENTITY_LEVEL) -> Cell:
    """The cell at ``level`` holding the point at ``lon``, ``lat`` (degrees)."""
    if not (isfinite(lon) and isfinite(lat) and -90 <= lat <= 90):
        raise ValueError(f"Position ({lon}, {lat}) is not a longitude and latitude.")
    if not 0 <= level <= MAX_LEVEL:
        raise ValueError(f"Cell level must be 0 to {MAX_LEVEL}, not {level}.")
    phi, lam = radians(lat), radians(lon)
    xyz = (cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi))
    axis = max(range(3), key=lambda k: abs(xyz[k]))  # the first largest, as numpy's argmax
    face = 2 * axis + (xyz[axis] < 0)
    centre, along_a, along_b = _FACE_AXES[face]
    normal = sum(p * q for p, q in zip(xyz, centre, strict=True))
    a = atan(sum(p * q for p, q in zip(xyz, along_a, strict=True)) / normal)
    b = atan(sum(p * q for p, q in zip(xyz, along_b, strict=True)) / normal)
    edge = 2**level
    width = pi / 2 / edge
    i = min(max(floor((a + pi / 4) / width), 0), edge - 1)
    j = min(max(floor((b + pi / 4) / width), 0), edge - 1)
    return Cell(level, face, i, j)


def generated_key(kind: str, year: int, cell: Cell, counter: int = 0) -> str:
    """The key of a thing of ``kind`` that began in ``year`` in ``cell``.

    ``counter`` is 0 and rises only when two things of one kind begin in one cell in
    one year.
    """
    check_kind(kind)
    if counter < 0:
        raise ValueError(f"Counter must not be negative, not {counter}.")
    return _key(_KEY_DOMAIN + f"{kind}\x00{year}\x00{cell}\x00{counter}".encode("ascii"))


def _key(payload: bytes) -> str:
    """The first 60 bits of the SHA-256 of ``payload``, in base32."""
    number = int.from_bytes(sha256(payload).digest()[:8], "big") >> (64 - 5 * KEY_LENGTH)
    return "".join(BASE32[(number >> (5 * k)) & 31] for k in reversed(range(KEY_LENGTH)))


def generated(kind: str, year: int, cell: Cell, counter: int = 0) -> Identity:
    """The identity of a generated thing (see ``generated_key``)."""
    return Identity(kind, generated_key(kind, year, cell, counter))


def _key_of(number: int) -> str:
    """The generated key of a 60-bit number."""
    if isinstance(number, bool) or not 0 <= number < 32**KEY_LENGTH:
        raise ValueError(f"{number!r} is not the number of a generated key.")
    return "".join(BASE32[(number >> (5 * k)) & 31] for k in reversed(range(KEY_LENGTH)))


def key_number(identity: Identity) -> int:
    """The 60-bit number of a generated identity's key, as a snapshot keeps it; an
    authored identity has none."""
    if not identity.generated:
        raise ValueError(f"{identity} is authored; only a generated key is a number.")
    number = 0
    for c in identity.key:
        number = number * 32 + BASE32.index(c)
    return number


def generated_of(kind: str, number: int) -> Identity:
    """The generated identity of ``kind`` whose key is the 60-bit ``number``."""
    return Identity(check_kind(kind), _key_of(number))


def event_identity(kind: str, year: int, cell: Cell, first: Identity) -> Identity:
    """An event's identity: a hash of its kind, the year of its century, the cell of its
    place and its first participant (data model, identities)."""
    check_kind(kind)
    payload = f"{kind}\x00{year}\x00{cell}\x00{first}".encode("ascii")
    return Identity(EVENT_KIND, _key(_EVENT_DOMAIN + payload))


def way_identity(kind: str, year: int, first: Identity, start: Cell, end: Cell) -> Identity:
    """The identity of an event that goes one way: a hash of its kind, the year of its
    century, its first participant and the cells of the two ends of the link it goes by.
    Nothing of how the event ended is in it, so ``kind`` is one for every outcome."""
    check_kind(kind)
    payload = f"{kind}\x00{year}\x00{first}\x00{start}\x00{end}".encode("ascii")
    return Identity(EVENT_KIND, _key(_WAY_DOMAIN + payload))


def child_key(kind: str, parent: Identity, cell: Cell, counter: int = 0) -> str:
    """The key of a child event of ``kind`` (``campaign``, ``battle``, ``siege``) of the
    event ``parent``, whose place lies in ``cell``.

    ``counter`` is 0 and rises by one for each earlier child of the same kind and parent
    in the same cell. The key holds no date.
    """
    check_kind(kind)
    if counter < 0:
        raise ValueError(f"Counter must not be negative, not {counter}.")
    return _key(_CHILD_DOMAIN + f"{kind}\x00{parent}\x00{cell}\x00{counter}".encode("ascii"))


def child(kind: str, parent: Identity, cell: Cell, counter: int = 0) -> Identity:
    """The identity of a child event (see ``child_key``); its kind is ``event``."""
    return Identity("event", child_key(kind, parent, cell, counter))


def act_identity(kind: str, cause: Identity, subject: Identity) -> Identity:
    """The identity of what the event ``cause`` did to ``subject``: a hash of the kind of the
    act and the two. It holds no cell, date or order, so another cause's act, or a change
    of the date, leaves it."""
    check_kind(kind)
    payload = f"{kind}\x00{cause}\x00{subject}".encode("ascii")
    return Identity(EVENT_KIND, _key(_ACT_DOMAIN + payload))
