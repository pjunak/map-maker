"""What the names in a campaign's journal mean (LW-G3).

A name is looked up among those that things begun by the entry's day bore on that day, for the
game master or for the party's people, then among the residents of the town the party was in and
those it was told of before.
When it is no name its first word may be a kind: "kingdom Wond". Of several things of one kind the
nearest to the party is meant; of several kinds none is, until the entry says which.
"""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass

from map_maker.history.domain.ids import EVENT_KIND, Identity
from map_maker.history.domain.journal import RESIDENT
from map_maker.history.domain.persons import Person
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import words
from map_maker.history.pipeline.names import Names

_KINDS: Mapping[str, str] = {**{words(kind.value): kind.value for kind in EntityKind},
                             RESIDENT: EntityKind.PERSON.value}


class NotUnderstood(ValueError):
    """What an entry is about is nothing on its day, or could be several things."""


@dataclass(frozen=True)
class Meaning:
    """What a name was found to mean, and how far from the party that is in km (None: without
    a place, or the party was at none)."""

    id: Identity
    km: float | None = None


@dataclass(frozen=True, eq=False)
class Day:
    """What a name is looked up in on a day: the things begun by it, the names they had
    then, where each and the party was, and with their names the residents of the town the party
    was in and those it was told of by then (``met``), None for one who lives no more."""

    known: Callable[[Identity], bool]
    names: Names
    year: int
    reader: Identity | None
    place: Callable[[Identity], Point | None]
    here: Point | None
    km: Callable[[Point, Point], float]
    residents: Callable[[], Mapping[Identity, tuple[str, Person]]]
    met: Callable[[], Mapping[Identity, tuple[str, Person | None]]]

    def resident(self, identity: Identity) -> tuple[str, Person | None] | None:
        """One of them, None for any other identity."""
        return self.residents().get(identity) or self.met().get(identity)


class Finder:
    """Which thing a name in the journal means. ``names`` are those of any day and ``opaque``
    gives the things by the identities players see."""

    def __init__(self, names: Names, opaque: Callable[[], Mapping[Identity, Identity]]) -> None:
        self._rows = sorted(names.rows_of, key=str)
        self._opaque = opaque
        self._bare: dict[str, list[Identity]] = {}
        for identity, name in names.bare():
            self._bare.setdefault(name.casefold(), []).append(identity)

    def mean(self, text: str, day: Day) -> Meaning:
        """The thing a name or an identity means on a day."""
        if (identity := _identity(text)) is not None:
            return self._given(identity, day)
        first, _, rest = text.partition(" ")
        kind = _KINDS.get(first.casefold()) if rest.strip() else None
        found = self._called(text, day)
        if not found and kind is not None:
            found = self._called(rest.strip(), day, kind)
        if not found:  # the list of a town takes long to work out, so it is asked last
            found = self._residents(text, day)
        if not found and kind == EntityKind.PERSON:
            found = self._residents(rest.strip(), day)
        if not found:
            raise NotUnderstood("nothing had this name then")
        kinds = sorted({words(identity.kind) for identity in found})
        if len(kinds) > 1:
            raise NotUnderstood(f"it was the name of a {' and of a '.join(kinds)}: write "
                                f"\"{kinds[0]} {text}\" or an identity, "
                                f"{' or '.join(map(str, found))}")
        return self._nearest(found, day)

    def _given(self, identity: Identity, day: Day) -> Meaning:
        if not day.known(identity):
            shown = self._opaque().get(identity)
            if shown is not None and day.known(shown):
                identity = shown
            elif day.resident(identity) is None:
                raise NotUnderstood("nothing had this identity then")
        return Meaning(identity, self._km(identity, day))

    def _called(self, text: str, day: Day, kind: str | None = None) -> list[Identity]:
        """The things, of a kind, that had a name on a day."""
        name = text.casefold()

        def has(identity: Identity) -> bool:
            for reader in {None, day.reader}:
                try:
                    if day.names.lookup(identity, reader, day.year).casefold() == name:
                        return True
                except LookupError, ValueError:
                    continue
            return False

        maybe = dict.fromkeys((*self._bare.get(name, ()), *self._rows))
        return [i for i in maybe if kind in (None, i.kind) and day.known(i) and has(i)]

    @staticmethod
    def _residents(text: str, day: Day) -> list[Identity]:
        """The residents of the town the party was in that have a name, else those it was told
        of."""
        name = text.casefold()
        for folk in (day.residents, day.met):
            if found := [i for i, (called, _) in folk().items() if called.casefold() == name]:
                return found
        return []

    def _nearest(self, found: Iterable[Identity], day: Day) -> Meaning:
        away = [Meaning(identity, self._km(identity, day)) for identity in found]
        if len(away) == 1:
            return away[0]
        placed = [(meaning.km, str(meaning.id), meaning) for meaning in away
                  if meaning.km is not None]
        if not placed:
            raise NotUnderstood("several things had this name then: write an identity, "
                                + " or ".join(sorted(str(meaning.id) for meaning in away)))
        return min(placed, key=lambda item: item[:2])[2]

    @staticmethod
    def _km(identity: Identity, day: Day) -> float | None:
        at = day.place(identity)
        return None if at is None or day.here is None else day.km(day.here, at)


def _identity(text: str) -> Identity | None:
    """The identity a text is; None for a name, also one with a dash in it."""
    try:
        identity = Identity.parse(text)
    except ValueError:
        return None
    return identity if identity.kind in (EVENT_KIND, *EntityKind) else None
