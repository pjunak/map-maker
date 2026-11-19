"""Names: sound sets, name rows and patterns that refer to other names (ADR-0165).

Stored text holds identities, never names. A name is looked up when it is shown: the
owner's name rows first, then names inside history, then the formula, which draws a
name by hash from the identity and the sound set of the people that named the thing
(``pipeline/names.py``).

A sound set lists the onsets, vowels and codas of a people's words, the shapes of
their syllables, how many syllables a stem has and the endings per kind of entity. An
entry listed twice is drawn twice as often. A syllable's shape is ``V``, ``OV``,
``VC`` or ``OVC``: an onset, a vowel, a coda. An ending is a template holding
``{name}`` once, such as ``"{name}ford"`` or ``"House {name}"``; it is chosen by the
kind of entity, or by a finer key such as a feature's sub-kind.

A name row's name is a pattern: ``{identity}`` stands for the name of another thing,
looked up when the name is shown, so ``"House of {town-...}"`` follows a rename of the
town. Names must not refer to each other in a circle.
"""

import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import EntityKind, Origin

NAMES_STAGE = "history.names"  # the stage whose seed every draw of a name uses
SOUNDS_KIND = "sounds"  # the identity kind of a sound set: ``sounds-<key>``
SHAPES = ("V", "OV", "VC", "OVC")
MAX_SYLLABLES = 6
PLACEHOLDER = "{name}"

_ENDING_KEY = re.compile(r"[a-z][a-z0-9_]*", re.ASCII)
_BRACED = re.compile(r"\{([^{}]*)\}")


def _letters(what: str, sounds: tuple[str, ...], *, required: bool) -> None:
    if required and not sounds:
        raise ValueError(f"A sound set needs at least one {what}.")
    for sound in sounds:
        if not (sound.isalpha() and sound.islower()):
            raise ValueError(f"The {what} {sound!r} must be lower-case letters.")


@dataclass(frozen=True)
class SoundSet:
    """How a people's names sound: the parts of a stem and the endings per kind."""

    id: Identity
    onsets: tuple[str, ...]
    vowels: tuple[str, ...]
    codas: tuple[str, ...]
    patterns: tuple[str, ...]
    length: tuple[int, int]
    endings: Mapping[str, tuple[str, ...]] = field(default_factory=lambda: {})

    def __post_init__(self) -> None:
        if self.id.kind != SOUNDS_KIND:
            raise ValueError(f"{self.id} must be of kind {SOUNDS_KIND!r}.")
        _letters("onset", self.onsets, required=True)
        _letters("vowel", self.vowels, required=True)
        _letters("coda", self.codas, required=False)
        if not self.patterns:
            raise ValueError("A sound set needs at least one syllable shape.")
        for shape in self.patterns:
            if shape not in SHAPES:
                raise ValueError(f"A syllable shape is one of {list(SHAPES)}, not {shape!r}.")
        if not self.codas and any("C" in shape for shape in self.patterns):
            raise ValueError("A sound set whose syllables end in a coda needs codas.")
        least, most = self.length
        if not 1 <= least <= most <= MAX_SYLLABLES:
            raise ValueError(f"A stem's length is 1 to {MAX_SYLLABLES} syllables, the least "
                             f"first, not {self.length}.")
        for key, endings in self.endings.items():
            if _ENDING_KEY.fullmatch(key) is None:
                raise ValueError(f"Ending key {key!r} must be lower-case letters, digits and "
                                 "underscores.")
            if not endings:
                raise ValueError(f"The endings of {key!r} must not be empty.")
            for ending in endings:
                rest = ending.replace(PLACEHOLDER, "")
                if ending.count(PLACEHOLDER) != 1 or "{" in rest or "}" in rest:
                    raise ValueError(f"The ending {ending!r} of {key!r} must hold {PLACEHOLDER} "
                                     "once and no other braces.")
        object.__setattr__(self, "endings",
                           MappingProxyType({k: tuple(v) for k, v in sorted(self.endings.items())}))

    def endings_of(self, key: str) -> tuple[str, ...]:
        """The endings of a kind or sub-kind; a bare stem when the set names none."""
        return self.endings.get(key, (PLACEHOLDER,))


@dataclass(frozen=True)
class Pattern:
    """A name as text and references: each identity stands for that thing's name."""

    parts: tuple[str | Identity, ...]

    @classmethod
    def parse(cls, text: str) -> Pattern:
        parts: list[str | Identity] = []
        position = 0
        for match in _BRACED.finditer(text):
            parts.append(text[position:match.start()])
            try:
                parts.append(Identity.parse(match.group(1)))
            except ValueError:
                raise ValueError(f"{{{match.group(1)}}} in the name {text!r} is not an "
                                 "identity.") from None
            position = match.end()
        parts.append(text[position:])
        for part in parts:
            if isinstance(part, str) and ("{" in part or "}" in part):
                raise ValueError(f"The name {text!r} has a brace outside a reference.")
        return cls(tuple(part for part in parts if part != ""))

    @property
    def references(self) -> tuple[Identity, ...]:
        return tuple(part for part in self.parts if isinstance(part, Identity))

    def fill(self, name_of: Callable[[Identity], str]) -> str:
        return "".join(part if isinstance(part, str) else name_of(part) for part in self.parts)


@dataclass(frozen=True)
class NameRow:
    """A name of a thing: the owner's (origin ``authored``) or one inside history.

    ``by`` says whose name it is (None: every people's); ``start`` and ``until`` bound a
    renaming to the years [start, until). The name is a pattern (see ``Pattern``).
    """

    id: Identity
    name: str
    by: Identity | None = None
    start: int | None = None
    until: int | None = None
    origin: Origin = Origin.AUTHORED
    pattern: Pattern = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("A name must not be empty.")
        if self.by is not None and self.by.kind != EntityKind.PEOPLE:
            raise ValueError(f"{self.by} must be of kind {str(EntityKind.PEOPLE)!r}.")
        if self.start is not None and self.until is not None and self.start >= self.until:
            raise ValueError(f"A name's years must not be empty: {self.start} to {self.until}.")
        pattern = Pattern.parse(self.name)
        if self.id in pattern.references:
            raise ValueError(f"The name of {self.id} refers to itself.")
        object.__setattr__(self, "pattern", pattern)

    def holds_in(self, year: int) -> bool:
        return ((self.start is None or self.start <= year)
                and (self.until is None or year < self.until))


def check_patterns(rows: Iterable[NameRow]) -> None:
    """Refuse names that refer to each other in a circle, whatever their years and
    peoples."""
    refers: dict[Identity, set[Identity]] = {}
    for row in rows:
        refers.setdefault(row.id, set()).update(row.pattern.references)
    done: set[Identity] = set()
    for start in sorted(refers, key=str):
        if start in done:
            continue
        path: list[Identity] = [start]
        on_path = {start}
        stack = [iter(sorted(refers.get(start, ()), key=str))]
        while stack:
            following = next(stack[-1], None)
            if following is None:
                stack.pop()
                finished = path.pop()
                on_path.discard(finished)
                done.add(finished)
                continue
            if following in on_path:
                circle = [*path[path.index(following):], following]
                raise ValueError("Names refer to each other in a circle: "
                                 + " -> ".join(map(str, circle)) + ".")
            if following in done or following not in refers:
                continue
            path.append(following)
            on_path.add(following)
            stack.append(iter(sorted(refers[following], key=str)))
