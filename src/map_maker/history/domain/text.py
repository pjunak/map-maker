"""Text of the record's pages: tokens, templates and words (ADR-0158, ADR-0165).

Stored text holds identities, never names. A text's tokens are ``{identity}``, the
name of that thing with a link to its page; ``{identity:plain}``, the name alone; and
``{date:NAME}``, a date of the row the text belongs to (``start`` and ``end`` of an
event, ``born`` and ``ended`` of an entity, ``at`` of a fact). Names and dates are
filled in when a page is drawn. The owner's text for a row uses the same tokens and
replaces the generated text of that row.

Generated text comes from templates, one set per kind of event and entity, per
predicate of a fact and per lever of an effect. A template holds slots: a role or
another named value (``{target}``, ``{target:plain}``) and the date tokens above. A
set is a list of tiers: the first tier with a template whose slots can all be filled
is used, and of its templates that fit one is chosen by a hash of the row's identity,
so pages of the same kind do not read alike. Every set ends with a tier that needs
nothing a row of its kind always lacks.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from map_maker.history.domain import chance
from map_maker.history.domain.dates import Duration, Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import EntityKind, EventKind, Lever, Place, Predicate

PAGES_STAGE = "history.pages"  # the stage whose seed the choice of a variant uses
VARIANT = chance.salt("history.pages.variant")  # a template of a tier, per row and sentence

DATE_NAMES = frozenset({"start", "end", "born", "ended", "at"})
DATE_UNKNOWN = "at a time unknown"  # a date token whose date players are not shown
PLANNED_EVENT_KINDS = ("coalition_formed", "coalition_ended")
"""Event kinds of the data model's table that no rule writes yet and ``EventKind`` lacks;
they have templates so their package needs none."""

_BRACED = re.compile(r"\{([^{}]*)\}")
_SLOT = re.compile(r"[a-z][a-z_]*", re.ASCII)


class TextError(ValueError):
    """A text or template with a token that does not resolve or a stray brace."""


# Tokens of stored text


@dataclass(frozen=True)
class NameToken:
    """The name of a thing: with a link to its page, or ``plain``."""

    id: Identity
    plain: bool = False

    def __str__(self) -> str:
        return f"{{{self.id}:plain}}" if self.plain else f"{{{self.id}}}"


@dataclass(frozen=True)
class DateToken:
    """A date of the row the text belongs to."""

    name: str

    def __post_init__(self) -> None:
        if self.name not in DATE_NAMES:
            raise TextError(f"A date is one of {sorted(DATE_NAMES)}, not {self.name!r}.")

    def __str__(self) -> str:
        return f"{{date:{self.name}}}"


type Part = str | NameToken | DateToken


def _literal(text: str, whole: str) -> str:
    if "{" in text or "}" in text:
        raise TextError(f"The text {whole!r} has a brace outside a token.")
    return text


def _token(body: str, whole: str) -> NameToken | DateToken:
    head, colon, tail = body.partition(":")
    if head == "date":
        if not colon:
            raise TextError(f"{{{body}}} in {whole!r} names no date.")
        return DateToken(tail)
    try:
        identity = Identity.parse(head)
    except ValueError:
        raise TextError(f"{{{body}}} in {whole!r} is not an identity or a date.") from None
    if colon and tail != "plain":
        raise TextError(f"{{{body}}} in {whole!r}: a name is shown linked or ':plain'.")
    return NameToken(identity, bool(colon))


def parse_text(text: str) -> tuple[Part, ...]:
    """The literal parts and tokens of a stored text."""
    parts: list[Part] = []
    position = 0
    for match in _BRACED.finditer(text):
        parts.append(_literal(text[position:match.start()], text))
        parts.append(_token(match.group(1), text))
        position = match.end()
    parts.append(_literal(text[position:], text))
    return tuple(part for part in parts if part != "")


def plain(text: str) -> str:
    """``text`` with every name shown without a link."""
    return "".join(str(NameToken(p.id, True)) if isinstance(p, NameToken) else str(p)
                   for p in parse_text(text))


def listed(tokens: tuple[str, ...]) -> str:
    """Tokens joined as words: ``a``, ``a and b``, ``a, b and c``."""
    if not tokens:
        raise ValueError("A list needs at least one item.")
    if len(tokens) == 1:
        return tokens[0]
    return ", ".join(tokens[:-1]) + " and " + tokens[-1]


# Templates


@dataclass(frozen=True)
class Slot:
    """A value a template needs: a role or other name, or ``date:NAME``."""

    name: str
    plain: bool


type Filling = tuple[Identity, ...] | str
"""A slot's value: identities, shown as a list of names, or text with tokens."""


@dataclass(frozen=True)
class Template:
    text: str
    parts: tuple[str | Slot, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        parts: list[str | Slot] = []
        position = 0
        for match in _BRACED.finditer(self.text):
            parts.append(_literal(self.text[position:match.start()], self.text))
            parts.append(self._slot(match.group(1)))
            position = match.end()
        parts.append(_literal(self.text[position:], self.text))
        object.__setattr__(self, "parts", tuple(p for p in parts if p != ""))

    def _slot(self, body: str) -> Slot:
        head, colon, tail = body.partition(":")
        if head == "date":
            DateToken(tail)
            return Slot(body, False)
        if _SLOT.fullmatch(head) is None or (colon and tail != "plain"):
            raise TextError(f"{{{body}}} in the template {self.text!r} is not a slot.")
        return Slot(head, bool(colon))

    @property
    def needs(self) -> frozenset[str]:
        return frozenset(part.name for part in self.parts if isinstance(part, Slot))

    def fill(self, values: Mapping[str, Filling]) -> str:
        """The text of this template with its slots filled from ``values``."""
        out: list[str] = []
        for part in self.parts:
            if isinstance(part, str):
                out.append(part)
                continue
            if part.name not in values:
                raise TextError(f"The template {self.text!r} needs {part.name!r}.")
            value = values[part.name]
            if isinstance(value, str):
                out.append(plain(value) if part.plain else value)
            else:
                out.append(listed(tuple(str(NameToken(i, part.plain)) for i in value)))
        return "".join(out)


type Tiers = tuple[tuple[Template, ...], ...]


def choose(tiers: Tiers, values: Mapping[str, Filling], key: Identity, sentence: int,
           seed: int) -> Template:
    """The template for one sentence of the row ``key``: of the first tier with a template
    whose slots ``values`` fill, one of those that fit, drawn by hash."""
    have = set(values)
    for tier in tiers:
        fit = [template for template in tier if template.needs <= have]
        if fit:
            return fit[int(chance.uniform(key, sentence, VARIANT, seed) * len(fit))]
    raise TextError(f"No template fits {key}: it has {sorted(have)}.")


def _tiers(*tiers: tuple[str, ...]) -> Tiers:
    return tuple(tuple(Template(text) for text in tier) for tier in tiers)


def _table(entries: Mapping[str, tuple[tuple[str, ...], ...]]) -> Mapping[str, Tiers]:
    return MappingProxyType({key: _tiers(*tiers) for key, tiers in entries.items()})


def tiers_of(table: Mapping[str, Tiers], *keys: str) -> Tiers:
    """The set of the first key ``table`` has: the finest key first."""
    for key in keys:
        if key in table:
            return table[key]
    raise TextError(f"No templates for {' or '.join(map(repr, keys))}.")


# Words


def ordinal(number: int) -> str:
    suffix = "th" if 10 <= number % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(
        number % 10, "th")
    return f"{number}{suffix}"


def whole_century(date: StandardDate) -> bool:
    """Whether a date is a century's first year known to its century: it stands for the whole
    century, as in what players hear a rumour of."""
    return date.precision is Precision.CENTURY and date.year % 100 == 1


def date_words(date: StandardDate) -> str:
    """A standard date in words, with how well it is known: ``on day 187 of 1340``,
    ``in 1340``, ``in the 1340s, about 1343``, ``in the 14th century, about 1340``. The first
    year of a century stands for the whole of it: ``in the 14th century``."""
    year = date.year
    match date.precision:
        case Precision.DAY:
            return f"on day {date.day} of {year}"
        case Precision.YEAR:
            return f"in {year}"
        case Precision.DECADE:
            return f"in the {year - year % 10}s, about {year}"
        case Precision.CENTURY:
            century = (year - 1) // 100 + 1
            if century < 1:
                return f"before the 1st century, about {year}"
            about = "" if whole_century(date) else f", about {year}"
            return f"in the {ordinal(century)} century{about}"


def short_date(date: StandardDate) -> str:
    """A date for lists: ``1340, day 187``, ``1340``, ``1340s``, ``about 1340``, and
    ``14th century`` for its first year, which stands for the whole of it."""
    year = date.year
    match date.precision:
        case Precision.DAY:
            return f"{year}, day {date.day}"
        case Precision.YEAR:
            return str(year)
        case Precision.DECADE:
            return f"{year - year % 10}s"
        case Precision.CENTURY:
            return f"{ordinal(year // 100 + 1)} century" if whole_century(date) else f"about {year}"


def counted(amount: int, unit: str) -> str:
    return f"{amount:,} {unit}" if amount == 1 else f"{amount:,} {unit}s"


def duration_words(duration: Duration) -> str:
    return counted(duration.amount, duration.unit.value.removesuffix("s"))


def words(value: str) -> str:
    """A value of the record as words: underscores become spaces."""
    return value.replace("_", " ")


def with_article(word: str) -> str:
    return f"{'an' if word[:1].lower() in 'aeiou' else 'a'} {word}"


def percent(share: float) -> str:
    whole = share * 100
    if 0 < whole < 0.5:
        return "under 1%"
    return f"{round(whole):,}%"


_PERCENT = frozenset({"share", "factor", "secrecy"})
_DURATION = MappingProxyType({"years": "year", "days": "day"})
_COUNT = frozenset({"least", "most"})


def number_words(name: str, value: str | int | float | bool) -> str:
    """A lever's number in words, by its name: a share or factor as a percentage, years
    and days counted, sizes with separators."""
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, str):
        return words(value)
    if name in _PERCENT:
        return percent(value)
    if name in _DURATION:
        return counted(round(value), _DURATION[name])
    if name in _COUNT or isinstance(value, int):
        return f"{round(value):,}"
    return f"{value:g}"


HARM_WORDS = MappingProxyType({
    "raid": ("a raid", "raids"), "sack": ("a sack", "sacks"),
    "conquest": ("a conqueror's sack", "conquerors' sacks"), "unrest": ("unrest", "unrest"),
    "pestilence": ("a pestilence", "pestilences"), "drought": ("a drought", "droughts"),
    "cold_spell": ("a cold spell", "cold spells"), "flood": ("a flood", "floods"),
    "eruption": ("an eruption", "eruptions"), "earthquake": ("an earthquake", "earthquakes"),
    "sea_wave": ("a great wave", "great waves"),
})
"""The harms of a ward (the ``protect`` lever) in words: one of it, and the kind."""


def harm_words(harms: str, *, plural: bool = False) -> str:
    """The harms of a ``protect`` effect (one, or several joined by ", ") in words joined
    with "and": one of each (a spared harm), or each kind (what a ward turns away)."""
    found = [HARM_WORDS[h][plural] if h in HARM_WORDS else words(h)
             for h in harms.split(", ") if h]
    if len(found) < 2:
        return "".join(found)
    return f"{', '.join(found[:-1])} and {found[-1]}"


def coordinates(lon: float, lat: float) -> str:
    return (f"{abs(lon):.2f}° {'E' if lon >= 0 else 'W'}, "
            f"{abs(lat):.2f}° {'N' if lat >= 0 else 'S'}")


def point_text(place: Place, near: Identity | None = None) -> str | None:
    """Where a place is, as text: its entity, else its position and the town ``near``
    it (None: only cells)."""
    if place.at is not None:
        return str(NameToken(place.at))
    if place.lon is not None and place.lat is not None:
        shown = coordinates(place.lon, place.lat)
        return shown if near is None else f"{shown}, near {NameToken(near)}"
    return None


def place_phrase(place: Place, near: Identity | None = None) -> str | None:
    """Where something happened, with its preposition: ``at`` its entity, ``near`` a
    town, else ``at`` its position (None: only cells)."""
    if place.at is not None:
        return f"at {NameToken(place.at)}"
    if near is not None:
        return f"near {NameToken(near)}"
    if place.lon is not None and place.lat is not None:
        return f"at {coordinates(place.lon, place.lat)}"
    return None


def area_text(place: Place, near: Identity | None = None) -> str | None:
    """A place's extent as text: a circle or cells, with the town ``near`` its centre
    (None: it has no extent)."""
    if place.km is not None:
        centre = point_text(Place(place.lon, place.lat, place.cell, place.at), near)
        return f"the land within {place.km:,.0f} km of {centre}"
    if place.cells:
        cells = f"an area of {counted(len(place.cells), 'cell')} of the map"
        return cells if near is None else f"{cells} near {NameToken(near)}"
    return None


STRONGHOLD_GUARDS = MappingProxyType({
    "divide": "a pass", "river": "a river crossing", "landing": "a landing",
    "open town": "an open approach",
})
"""What a stronghold holds, by the barrier it stands behind (its ``sub_kind``); an open
town is the first town on a way where no barrier stands."""

STATE_WORDS = MappingProxyType({"standing": "standing", "ruin": "in ruins",
                                "deserted": "deserted"})
"""The values of the predicate ``state`` in words."""

KIND_PLURALS = MappingProxyType({
    EntityKind.RACE: "Races", EntityKind.PEOPLE: "Peoples", EntityKind.KINGDOM: "Kingdoms",
    EntityKind.LEAGUE: "Leagues", EntityKind.HOUSE: "Houses", EntityKind.TOWN: "Towns",
    EntityKind.STRONGHOLD: "Strongholds", EntityKind.FAITH: "Faiths",
    EntityKind.DEITY: "Deities", EntityKind.SITE: "Sites", EntityKind.VILLAGE: "Villages",
    EntityKind.FEATURE: "Natural features", EntityKind.REGION: "Regions",
    EntityKind.PERSON: "Persons", EntityKind.FAMILY: "Families", EntityKind.ORDER: "Orders",
    EntityKind.ITEM: "Items", EntityKind.CREATURE: "Creatures", EntityKind.FIELD: "Fields",
})

SUBJECT_LABELS = MappingProxyType({
    Predicate.BELONGS_TO: "Belongs to", Predicate.CAPITAL_OF: "Capital of",
    Predicate.OVERLORD: "Overlord", Predicate.MEMBER_OF: "Member of",
    Predicate.RULED_BY: "Ruled by", Predicate.CREED: "Faith",
    Predicate.HIGH_SEAT_OF: "High seat of", Predicate.HOLDS: "Holds",
    Predicate.STAYS_IN: "Lives in", Predicate.STATE: "State", Predicate.NAMED: "Renamed",
})
"""A fact's predicate on the page of its subject."""

OBJECT_LABELS = MappingProxyType({
    Predicate.BELONGS_TO: "Holds", Predicate.CAPITAL_OF: "Capital",
    Predicate.OVERLORD: "Clients", Predicate.MEMBER_OF: "Members",
    Predicate.RULED_BY: "Rules", Predicate.CREED: "Held by",
    Predicate.HIGH_SEAT_OF: "High seat", Predicate.HOLDS: "Held by",
    Predicate.STAYS_IN: "Residents",
})
"""A fact's predicate on the page of its object; a value has no object."""


# Events: one sentence and one title per kind. Slots: the roles of the participants;
# ``all`` (every participant), ``place`` (where, with its preposition: at its entity,
# near a town or at its position), ``area`` (its extent), ``lasts``, ``war`` (the event
# it is part of), ``guards`` (what a stronghold among them holds) and the dates. The
# founding and abandoning of a stronghold come first: a town's row names no stronghold.

EVENT_SENTENCES = _table({
    EventKind.FOUNDED: (
        ("{kingdom} built {stronghold} to hold {guards} {date:start}.",
         "{kingdom} fortified {guards} with {stronghold} {date:start}."),
        ("{stronghold} was built to hold {guards} {date:start}.",),
        ("{kingdom} built the stronghold {stronghold} {date:start}.",),
        ("The stronghold {stronghold} was built {date:start}.",),
        ("{town} was founded {date:start}.", "Settlers founded {town} {date:start}.",
         "{town} began as a market {date:start}."),
        ("A town was founded {place} {date:start}.",),
        ("A town was founded {date:start}.",)),
    EventKind.ABANDONED: (
        ("{stronghold}, built to hold {guards}, was left to fall into ruin {date:start}.",
         "With no war on its way, {stronghold} no longer held {guards} and fell into ruin "
         "{date:start}."),
        ("The stronghold {stronghold} was left to fall into ruin {date:start}.",),
        ("{town} was abandoned {date:start}.", "The last people left {town} {date:start}.",
         "{town} lost its market and emptied {date:start}."),
        ("A town {place} was abandoned {date:start}.",),
        ("A town was abandoned {date:start}.",)),
    EventKind.RESETTLED: (
        ("{town} was settled again {date:start}.", "People returned to {town} {date:start}."),
        ("A deserted town {place} was settled again {date:start}.",),
        ("A deserted town was settled again {date:start}.",)),
    EventKind.KINGDOM_BEGAN: (
        ("{kingdom} arose out of {parent} {date:start}.",
         "Out of {parent} came {kingdom}, {date:start}."),
        ("{kingdom} arose {date:start}.", "{kingdom} began {date:start}."),
        ("A kingdom arose {date:start}.",)),
    EventKind.KINGDOM_ENDED: (
        ("{kingdom} was taken by {taker} {date:start}.",
         "{taker} swallowed {kingdom} {date:start}."),
        ("{kingdom} merged into {heir} {date:start}.",
         "{kingdom} ended, its land passing to {heir}, {date:start}."),
        ("{kingdom} came to an end {date:start}.", "{kingdom} ceased to be {date:start}."),
        ("A kingdom came to an end {date:start}.",)),
    EventKind.FELL_INTO_CHAOS: (
        ("{kingdom} fell into chaos {date:start}.", "Order failed in {kingdom} {date:start}."),
        ("A kingdom fell into chaos {date:start}.",)),
    EventKind.PARTITIONED: (
        ("{kingdom} was partitioned among {taker} {date:start}.",
         "{taker} shared out the land of {kingdom} {date:start}."),
        ("{kingdom} was partitioned {date:start}.",),
        ("A kingdom was partitioned {date:start}.",)),
    EventKind.BECAME_CLIENT: (
        ("{client} left {former_overlord} and became a client of {overlord} {date:start}.",
         "{client} passed from {former_overlord} to {overlord} as a client {date:start}."),
        ("{client} became a client of {overlord} {date:start}.",
         "{overlord} took {client} as a client {date:start}.",
         "{client} bowed to {overlord} {date:start}."),
        ("{client} became a client {date:start}.",),
        ("A kingdom became a client {date:start}.",)),
    EventKind.LEFT_OVERLORD: (
        ("{client} threw off {former_overlord} {date:start}.",
         "{client} ceased to answer to {former_overlord} {date:start}.",
         "{client} left the rule of {former_overlord} {date:start}."),
        ("{client} went its own way {date:start}.",),
        ("A client went its own way {date:start}.",)),
    EventKind.LEAGUE_FORMED: (
        ("{member} formed {league} {date:start}.", "{league} was formed by {member} {date:start}."),
        ("{league} was formed {date:start}.",),
        ("A league was formed {date:start}.",)),
    EventKind.HOUSE_BEGAN: (
        ("{house} took the throne of {kingdom} {date:start}.",
         "{house} came to rule {kingdom} {date:start}.",
         "{kingdom} passed to {house} {date:start}."),
        ("{house} rose {date:start}.",),
        ("A house rose {date:start}.",)),
    EventKind.HOUSE_FELL: (
        ("{house} lost the throne of {kingdom} {date:start}.",
         "The rule of {house} over {kingdom} ended {date:start}.",
         "{house} fell from power in {kingdom} {date:start}."),
        ("{house} fell {date:start}.",),
        ("A house fell {date:start}.",)),
    EventKind.COURT_MOVED: (
        ("{kingdom} moved its court from {from} to {to} {date:start}.",
         "The court of {kingdom} left {from} for {to} {date:start}."),
        ("{kingdom} moved its court to {to} {date:start}.",
         "{to} became the seat of the court of {kingdom} {date:start}."),
        ("{kingdom} moved its court away from {from} {date:start}.",),
        ("{kingdom} moved its court {date:start}.",),
        ("A court moved {date:start}.",)),
    EventKind.CONQUEST: (
        ("{attacker} took {target} from {defender} {date:start}.",
         "{attacker} conquered {defender}, taking {target}, {date:start}."),
        ("{attacker} conquered {defender} {date:start}.",
         "{defender} fell to {attacker} {date:start}."),
        ("{attacker} took {target} {date:start}.",),
        ("Land {place} changed hands by force {date:start}.",),
        ("Land changed hands by force {date:start}.",)),
    EventKind.YIELDED: (
        ("{defender} yielded to {attacker} without a fight {date:start}.",
         "{defender} gave way to {attacker} {date:start}."),
        ("{defender} yielded {date:start}.",),
        ("A kingdom yielded {date:start}.",)),
    EventKind.SACK: (  # the rule names the town ``town``; a row may name it ``target``
        ("{attacker} sacked {town} {date:start}.",
         "{town} was sacked by {attacker} {date:start}.",
         "The army of {attacker} plundered {town} {date:start}.",
         "{attacker} sacked {target} {date:start}.",
         "{target} was sacked by {attacker} {date:start}.",
         "The army of {attacker} plundered {target} {date:start}."),
        ("{town} was sacked {date:start}.", "{target} was sacked {date:start}."),
        ("A town {place} was sacked {date:start}.",),
        ("A town was sacked {date:start}.",)),
    EventKind.RAID: (
        ("{attacker} raided {target} {date:start}.",
         "Raiders from {attacker} struck {target} {date:start}."),
        ("{attacker} raided {defender} {date:start}.",),
        ("{target} was raided {date:start}.",),
        ("Raiders struck {place} {date:start}.",),
        ("Raiders struck {date:start}.",)),
    EventKind.RAID_TURNED_BACK: (
        ("A raid of {attacker} on {target} was turned back {date:start}.",
         "{target} drove off raiders from {attacker} {date:start}."),
        ("{defender} turned back a raid of {attacker} {date:start}.",),
        ("A raid {place} was turned back {date:start}.",),
        ("A raid was turned back {date:start}.",)),
    EventKind.UNREST: (  # the rule names the town and, when it has one, its kingdom
        ("Unrest broke out in {town}, shaking the rule of {kingdom}, {date:start}.",
         "{town} was troubled by unrest against {kingdom} {date:start}."),
        ("Unrest broke out in {town} {date:start}.",),
        ("Unrest shook {kingdom} {date:start}.", "{kingdom} was troubled by unrest {date:start}."),
        ("Unrest broke out {place} {date:start}.",),
        ("Unrest broke out {date:start}.",)),
    EventKind.FAITH_FOUNDED: (
        ("{faith} was founded at {town} {date:start}.",),
        ("{faith} was founded {place} {date:start}.", "{faith} began {place} {date:start}."),
        ("{faith} was founded {date:start}.",),
        ("A faith was founded {date:start}.",)),
    EventKind.SCHISM: (
        ("{faith} split from {parent} {date:start}.",
         "A schism in {parent} gave rise to {faith} {date:start}."),
        ("{faith} arose in a schism {date:start}.",),
        ("A faith split {date:start}.",)),
    EventKind.COURT_CONVERTED: (
        ("The court of {court} turned from {former_faith} to {faith} {date:start}.",
         "{court} gave up {former_faith} for {faith} {date:start}."),
        ("The court of {court} turned to {faith} {date:start}.",
         "{court} took up {faith} {date:start}."),
        ("The court of {court} changed its faith {date:start}.",),
        ("A court changed its faith {date:start}.",)),
    EventKind.WAR_OF_FAITH: (
        ("{attacker} made war on {defender} for {faith} {date:start}.",),
        ("{attacker} made war on {defender} over faith {date:start}.",
         "A war of faith set {attacker} against {defender} {date:start}."),
        ("A war of faith broke out {date:start}.",)),
    EventKind.UNION: (  # the rule names the union's kingdom
        ("{member} joined {crown} in a union {date:start}.",),
        ("A union was made under {kingdom} {date:start}.",
         "{kingdom} gathered a union under its crown {date:start}."),
        ("A union joined {all} {date:start}.", "{all} came together in a union {date:start}."),
        ("A union was made {date:start}.",)),
    EventKind.UNION_BROKE: (
        ("The union of {all} broke apart {date:start}.", "The union of {all} ended {date:start}."),
        ("A union broke apart {date:start}.",)),
    EventKind.ABSORBED: (  # the rule names the client and its crown
        ("{crown} absorbed {client} {date:start}.",
         "{client} was absorbed into {crown} {date:start}."),
        ("{overlord} absorbed {client} {date:start}.",
         "{client} was absorbed into {overlord} {date:start}."),
        ("{kingdom} was absorbed {date:start}.",),
        ("A kingdom was absorbed into another {date:start}.",)),
    EventKind.PROVINCE_ROSE: (  # the rule names the crown, the seat town as ``province``
        # and, when it broke away, its new kingdom; a province has no identity of its own
        ("{province} rose against {crown} and broke away as {kingdom} {date:start}.",
         "The province of {province} threw off {crown} and became {kingdom} {date:start}."),
        ("{province} rose against {crown} {date:start}.",
         "The province of {province} took up arms against {crown} {date:start}."),
        ("A province of {crown} broke away as {kingdom} {date:start}.",),
        ("A province {place} rose against {crown} {date:start}.",),
        ("A province rose against {crown} {date:start}.",),
        ("A province rose {place} {date:start}.",),
        ("A province rose {date:start}.",)),
    EventKind.CLIENT_ROSE: (
        ("{client} rose against {overlord} {date:start}.",
         "{client} took up arms against its overlord {overlord} {date:start}."),
        ("{defender} rose against {attacker} {date:start}.",),
        ("{client} rose against its overlord {date:start}.",),
        ("A client rose against its overlord {date:start}.",)),
    EventKind.PESTILENCE: (
        ("A pestilence swept {area} {date:start}, lasting {lasts}.",),
        ("A pestilence swept {area} {date:start}.", "Plague spread through {area} {date:start}."),
        ("A pestilence broke out {place} {date:start}.",
         "Sickness broke out {place} {date:start}."),
        ("A pestilence struck {date:start}.",)),
    EventKind.DROUGHT: (
        ("Drought parched {area} {date:start}, lasting {lasts}.",),
        ("Drought parched {area} {date:start}.", "The rains failed over {area} {date:start}."),
        ("Drought struck the land {place} {date:start}.",),
        ("Drought struck {date:start}.",)),
    EventKind.COLD_SPELL: (
        ("Bitter cold gripped {area} {date:start}, lasting {lasts}.",),
        ("Bitter cold gripped {area} {date:start}.",
         "A run of cold years fell on {area} {date:start}."),
        ("Bitter cold set in {place} {date:start}.",),
        ("Bitter cold set in {date:start}.",)),
    EventKind.FLOOD: (
        ("Floods drowned {area} {date:start}, lasting {lasts}.",),
        ("Floods drowned {area} {date:start}.", "Waters rose over {area} {date:start}."),
        ("Floods struck the land {place} {date:start}.",),
        ("Floods struck {date:start}.",)),
    EventKind.ERUPTION: (
        ("An eruption buried {area} in ash {date:start}.",),
        ("A volcano erupted {place} {date:start}.",),
        ("A volcano erupted {date:start}.",)),
    EventKind.EARTHQUAKE: (
        ("An earthquake shook {area} {date:start}.",
         "The ground shook across {area} {date:start}."),
        ("An earthquake struck the land {place} {date:start}.",),
        ("An earthquake struck {date:start}.",)),
    EventKind.SEA_WAVE: (
        ("A great wave struck {area} {date:start}.", "The sea rose over {area} {date:start}."),
        ("A great wave struck the coast {place} {date:start}.",),
        ("A great wave struck the coast {date:start}.",)),
    EventKind.SPARED: (
        ("{target} was spared {harms} from {attacker} {date:start}.",
         "{harms} from {attacker} passed {target} by {date:start}."),
        ("{target} was spared {harms} {date:start}.", "{harms} passed {target} by {date:start}."),
        ("{target} was spared {date:start}.", "Harm passed {target} by {date:start}."),
        ("A place {place} was spared {date:start}.",),
        ("A place was spared {date:start}.",)),
    EventKind.CUSTOM: (
        ("An event touched {all} {date:start}.",),
        ("An event took place {place} {date:start}.",),
        ("An event took place {date:start}.",)),
    EventKind.CAMPAIGN: (
        ("{attacker} marched against {defender} {date:start}.",
         "{attacker} sent an army against {defender} {date:start}."),
        ("{attacker} took the field {date:start}.",),
        ("A campaign set out {date:start}.",)),
    EventKind.BATTLE: (
        ("{attacker} and {defender} met in battle {place} {date:start}.",
         "{attacker} fought {defender} {place} {date:start}."),
        ("{attacker} fought {defender} {date:start}.",),
        ("A battle was fought {place} {date:start}.",),
        ("A battle was fought {date:start}.",)),
    EventKind.SIEGE: (
        ("{attacker} besieged {target} {date:start}; the siege lasted {lasts}.",),
        ("{attacker} besieged {target} {date:start}.",
         "{target} was besieged by {attacker} {date:start}."),
        ("{attacker} laid siege against {defender} {place} {date:start}.",),
        ("A siege was laid {place} {date:start}.",),
        ("A siege was laid {date:start}.",)),
    EventKind.REIGN: (
        ("{ruler} came to the throne of {kingdom} {date:start}, and reigned {lasts}.",),
        ("{ruler} came to the throne of {kingdom} {date:start}.",
         "{ruler} began to reign over {kingdom} {date:start}."),
        ("{ruler} came to the throne {date:start}.",),
        ("A reign began {date:start}.",)),
    EventKind.DIED_OUT: (
        ("The last of {people} died out {date:start}.", "{people} died out {date:start}."),
        ("A people died out {date:start}.",)),
    "coalition_formed": (
        ("A coalition of {member} formed against {target} {date:start}.",
         "{member} joined against {target} {date:start}."),
        ("A coalition formed against {target} {date:start}.",),
        ("A coalition formed {date:start}.",)),
    "coalition_ended": (
        ("The coalition of {member} against {target} broke up {date:start}.",),
        ("The coalition against {target} broke up {date:start}.",),
        ("A coalition broke up {date:start}.",)),
})

RUNNING_SENTENCES = _table({
    EventKind.CONQUEST: (
        ("{attacker} made war on {defender} {date:start}.",
         "War broke out between {attacker} and {defender} {date:start}."),
        ("{attacker} went to war {date:start}.",),
        ("A war broke out {date:start}.",)),
})
"""The sentence of an event that is not over yet, for the kind whose own sentence tells how it
ends (``OUTCOMES`` names the others by a kind that does not)."""

OUTCOMES: Mapping[EventKind, EventKind] = MappingProxyType({
    EventKind.YIELDED: EventKind.CONQUEST, EventKind.RAID_TURNED_BACK: EventKind.RAID})
"""Kinds that tell how an event ended, with the kind it has while it goes on."""

OUTCOME_ROLES: Mapping[EventKind, str] = MappingProxyType({EventKind.PROVINCE_ROSE: "kingdom"})
"""The role of a participant whom only the end of an event brings into it: the kingdom a
province broke away as, or went to, is named by a rising that succeeds. The facts do not tell
it from the others: who wins a war gains by its end too, and was in it from the start."""

EVENT_TITLES = _table({
    EventKind.FOUNDED: (("Building of {stronghold:plain} by {kingdom:plain}",),
                        ("Building of {stronghold:plain}",), ("Founding of {town:plain}",),
                        ("Founding of a town",)),
    EventKind.ABANDONED: (("Ruin of {stronghold:plain}",), ("Abandonment of {town:plain}",),
                          ("A town abandoned",)),
    EventKind.RESETTLED: (("Resettling of {town:plain}",), ("A town resettled",)),
    EventKind.KINGDOM_BEGAN: (("Rise of {kingdom:plain}",), ("A kingdom arose",)),
    EventKind.KINGDOM_ENDED: (("End of {kingdom:plain}",), ("A kingdom ended",)),
    EventKind.FELL_INTO_CHAOS: (("Fall of {kingdom:plain} into chaos",),
                                ("A kingdom fell into chaos",)),
    EventKind.PARTITIONED: (("Partition of {kingdom:plain}",), ("A partition",)),
    EventKind.BECAME_CLIENT: (("Submission of {client:plain} to {overlord:plain}",),
                              ("Submission of {client:plain}",), ("A submission",)),
    EventKind.LEFT_OVERLORD: (("Release of {client:plain} from {former_overlord:plain}",),
                              ("Release of {client:plain}",), ("A client went free",)),
    EventKind.LEAGUE_FORMED: (("Forming of {league:plain}",), ("A league formed",)),
    EventKind.HOUSE_BEGAN: (("Accession of {house:plain} in {kingdom:plain}",),
                            ("Rise of {house:plain}",), ("A house rose",)),
    EventKind.HOUSE_FELL: (("Fall of {house:plain} in {kingdom:plain}",),
                           ("Fall of {house:plain}",), ("A house fell",)),
    EventKind.COURT_MOVED: (("Move of the court of {kingdom:plain} to {to:plain}",),
                            ("Move of the court of {kingdom:plain}",), ("A court moved",)),
    EventKind.CONQUEST: (("Conquest of {target:plain} by {attacker:plain}",),
                         ("Conquest of {defender:plain} by {attacker:plain}",),
                         ("Conquest by {attacker:plain}",), ("A conquest",)),
    EventKind.YIELDED: (("Yielding of {defender:plain} to {attacker:plain}",),
                        ("Yielding of {defender:plain}",), ("A kingdom yielded",)),
    EventKind.SACK: (("Sack of {town:plain}", "Sack of {target:plain}"), ("A sack",)),
    EventKind.RAID: (("Raid on {target:plain}",), ("Raid on {defender:plain}",),
                     ("Raid by {attacker:plain}",), ("A raid",)),
    EventKind.RAID_TURNED_BACK: (("Raid on {target:plain} turned back",),
                                 ("Raid on {defender:plain} turned back",),
                                 ("Raid by {attacker:plain} turned back",),
                                 ("A raid turned back",)),
    EventKind.UNREST: (("Unrest in {town:plain}",), ("Unrest in {kingdom:plain}",),
                       ("Unrest",)),
    EventKind.FAITH_FOUNDED: (("Founding of {faith:plain}",), ("A faith founded",)),
    EventKind.SCHISM: (("Schism of {faith:plain} from {parent:plain}",),
                       ("Schism of {faith:plain}",), ("A schism",)),
    EventKind.COURT_CONVERTED: (("Conversion of {court:plain} to {faith:plain}",),
                                ("Conversion of {court:plain}",), ("A conversion",)),
    EventKind.WAR_OF_FAITH: (("War of faith of {attacker:plain} against {defender:plain}",),
                             ("A war of faith",)),
    EventKind.UNION: (("Union under {kingdom:plain}",), ("Union of {all:plain}",),
                      ("A union",)),
    EventKind.UNION_BROKE: (("Break of the union of {all:plain}",), ("A union broke",)),
    EventKind.ABSORBED: (("Absorption of {client:plain} into {crown:plain}",
                          "Absorption of {client:plain} into {overlord:plain}"),
                         ("Absorption of {all:plain}",), ("An absorption",)),
    EventKind.PROVINCE_ROSE: (("Rising of {province:plain} against {crown:plain}",),
                              ("Rising against {crown:plain}",), ("A province rose",)),
    EventKind.CLIENT_ROSE: (("Rising of {client:plain} against {overlord:plain}",),
                            ("Rising of {defender:plain} against {attacker:plain}",),
                            ("A client rose",)),
    EventKind.PESTILENCE: (("Pestilence {place:plain}",), ("A pestilence",)),
    EventKind.DROUGHT: (("Drought {place:plain}",), ("A drought",)),
    EventKind.COLD_SPELL: (("Cold years {place:plain}",), ("A cold spell",)),
    EventKind.FLOOD: (("Flood {place:plain}",), ("A flood",)),
    EventKind.ERUPTION: (("Eruption {place:plain}",), ("An eruption",)),
    EventKind.EARTHQUAKE: (("Earthquake {place:plain}",), ("An earthquake",)),
    EventKind.SEA_WAVE: (("Great wave {place:plain}",), ("A great wave",)),
    EventKind.SPARED: (("Sparing of {target:plain}",), ("A place spared",)),
    EventKind.CUSTOM: (("Event {place:plain}",), ("An event",)),
    EventKind.CAMPAIGN: (("Campaign of {attacker:plain} against {defender:plain}",),
                         ("Campaign of {attacker:plain}",), ("A campaign",)),
    EventKind.BATTLE: (("Battle {place:plain}",), ("A battle",)),
    EventKind.SIEGE: (("Siege of {target:plain}",), ("Siege {place:plain}",), ("A siege",)),
    EventKind.REIGN: (("Reign of {ruler:plain}",), ("A reign",)),
    EventKind.DIED_OUT: (("End of {people:plain}",), ("A people died out",)),
    "coalition_formed": (("Coalition against {target:plain}",), ("A coalition",)),
    "coalition_ended": (("End of the coalition against {target:plain}",),
                        ("A coalition ended",)),
})

_WAR = (("War of {attacker:plain} on {defender:plain}",),
        ("War of {attacker:plain} on {target:plain}",), ("War by {attacker:plain}",), ("A war",))
RUNNING_TITLES: Mapping[str, Tiers] = {
    **_table({EventKind.CONQUEST: _WAR, EventKind.YIELDED: _WAR}),
    EventKind.RAID_TURNED_BACK: EVENT_TITLES[EventKind.RAID],
}
"""The titles of an event that is not over yet, for the kinds whose own title tells how it
ends. The other kinds that can last (a raid, a sack, a siege, a battle, a campaign, a war of
faith, a rising, a reign, a disaster, a union or a conversion held for some years) have a
title that tells no end."""
UNDER_WAY = "still under way"


# Entities: the opening sentence of a page. Slots: ``self``, ``date:born``,
# ``date:ended`` (when it ended), and ``a_sub_kind`` and ``a_family`` (with an
# article).

ENTITY_SENTENCES = _table({
    EntityKind.RACE: (("{self} is one of the races of the world.",
                       "{self} is a race of this world."),),
    EntityKind.PEOPLE: (("{self} is a people of the world.", "{self} is one of the peoples."),),
    EntityKind.KINGDOM: (
        ("{self} was a kingdom that arose {date:born}, and ended {date:ended}.",
         "{self} arose {date:born}, and fell {date:ended}."),
        ("{self} is a kingdom that arose {date:born}.", "{self} arose {date:born}.",
         "The kingdom of {self} began {date:born}."),),
    EntityKind.LEAGUE: (("{self} is a league of kingdoms formed {date:born}.",
                         "{self} was formed {date:born}, as a league of kingdoms."),),
    EntityKind.HOUSE: (
        ("{self} was a ruling house that rose {date:born}, and fell {date:ended}.",
         "{self} rose {date:born}, and lost its throne {date:ended}."),
        ("{self} is a ruling house that rose {date:born}.", "{self} came to power {date:born}."),),
    EntityKind.TOWN: (
        ("{self} was a town founded {date:born}, and abandoned {date:ended}.",
         "Founded {date:born}, {self} was abandoned {date:ended}."),
        ("{self} is a town founded {date:born}.", "{self} was founded {date:born}.",
         "Founded {date:born}, {self} is a town."),),
    EntityKind.STRONGHOLD: (
        ("{self} is a stronghold, {a_sub_kind}, built {date:born}.",
         "{self} was built {date:born}, as a stronghold, {a_sub_kind}."),
        ("{self} is a stronghold built {date:born}.", "{self} was fortified {date:born}."),),
    EntityKind.FAITH: (
        ("{self} is a faith that began as {a_sub_kind} {date:born}.",),
        ("{self} is a faith founded {date:born}.", "{self} began {date:born}."),),
    EntityKind.DEITY: (("{self} is a deity.", "{self} is worshipped as a deity."),),
    EntityKind.SITE: (
        ("{self} is {a_sub_kind}, first recorded {date:born}.",
         "{self} became {a_sub_kind} {date:born}."),
        ("{self} is a site first recorded {date:born}.",),),
    EntityKind.VILLAGE: (("{self} is a village settled {date:born}.",
                          "{self} was settled {date:born}."),),
    EntityKind.FEATURE: (
        ("{self} is {a_sub_kind}.", "{self} is {a_sub_kind} of the world."),
        ("{self} is {a_family}.",),
        ("{self} is a natural feature.",),),
    EntityKind.REGION: (("{self} is a region of the world.",),),
    EntityKind.PERSON: (
        ("{self} is {a_sub_kind}, born {date:born}.",),
        ("{self} was born {date:born}.",),),
    EntityKind.FAMILY: (("{self} is a family first recorded {date:born}.",
                         "Records of {self} begin {date:born}."),),
    EntityKind.ORDER: (
        ("{self} is {a_sub_kind} founded {date:born}.",
         "{self} was founded {date:born}, as {a_sub_kind}."),
        ("{self} is an order founded {date:born}.",),),
    EntityKind.ITEM: (("{self} is an item first recorded {date:born}.",
                       "{self} is first heard of {date:born}."),),
    EntityKind.CREATURE: (("{self} is a creature first recorded {date:born}.",
                           "{self} is first heard of {date:born}."),),
    EntityKind.FIELD: (("{self} is a custom field of the world.",),),
})


# Facts. ``PRESENT`` says what holds at the page's date, on the subject's page: keyed by
# predicate, or by predicate and value. ``CHANGE`` says what an event set or ended:
# keyed by predicate and operation, or with the value. Slots: ``s``, ``o``, ``v`` and
# ``date:at``.

PRESENT = _table({
    Predicate.BELONGS_TO: (("It belongs to {o}.", "It came under {o} {date:at}.",
                            "It is held by {o}."),),
    Predicate.CAPITAL_OF: (("It is the seat of the court of {o}.",
                            "It became the capital of {o} {date:at}.",
                            "The court of {o} sits here."),),
    Predicate.OVERLORD: (("It is a client of {o}.", "It became a client of {o} {date:at}.",
                          "It answers to {o}."),),
    Predicate.MEMBER_OF: (("It is a member of {o}.", "It joined {o} {date:at}."),),
    Predicate.RULED_BY: (("It is ruled by {o}.", "It came under the rule of {o} {date:at}."),),
    Predicate.CREED: (("It holds to {o}.", "Its court took up {o} {date:at}.",
                       "Its faith is {o}."),),
    Predicate.HIGH_SEAT_OF: (("It is the high seat of {o}.",
                              "It became the high seat of {o} {date:at}."),),
    Predicate.HOLDS: (("{s:plain} holds {o}.", "{s:plain} came to hold {o} {date:at}."),),
    Predicate.STAYS_IN: (("{s:plain} lives in {o}.", "{s:plain} came to live in {o} {date:at}."),),
    f"{Predicate.STATE}/standing": (("It still stands.", "It stands to this day."),),
    f"{Predicate.STATE}/ruin": (("It lies in ruins.", "It fell into ruin {date:at}."),),
    f"{Predicate.STATE}/deserted": (("It lies deserted.", "It was left empty {date:at}."),),
    Predicate.STATE: (("It is {v}.",),),
    Predicate.NAMED: (("It took the name {v} {date:at}.",),),
})

PRESENT_ABOUT = _table({
    Predicate.BELONGS_TO: (("It holds {count}.",),),
    Predicate.CAPITAL_OF: (("Its court sits at {s}.", "Its capital is {s}."),
                           ("It has its court in {count}.",)),
    Predicate.OVERLORD: (("It is overlord to {s}.", "It holds {s} as clients."),
                         ("It is overlord to {count}.",)),
    Predicate.MEMBER_OF: (("It counts {s} among its members.",), ("It has {count} as members.",)),
    Predicate.RULED_BY: (("It rules {s}.", "It holds the throne of {s}."), ("It rules {count}.",)),
    Predicate.CREED: (("It is the faith of the court of {s}.",),
                      ("It is the faith of the courts of {count}.",)),
    Predicate.HIGH_SEAT_OF: (("Its high seat is {s}.",), ("It has high seats in {count}.",)),
    Predicate.HOLDS: (("It is held by {s}.",), ("It is held by {count}.",)),
    Predicate.STAYS_IN: (("It is home to {count}.",),),
})
"""What holds at the page's date about a thing that is the object of facts. Slots:
``s`` (the subjects, when there are a few) and ``count`` (how many of each kind)."""

CHANGE = _table({
    "belongs_to/set": (("{s} came under {o}.", "{s} passed to {o}."),),
    "belongs_to/end": (("{s} no longer belonged to {o}.", "{o} lost {s}."),),
    "capital_of/set": (("{s} became the capital of {o}.",),),
    "capital_of/end": (("{s} ceased to be the capital of {o}.",),),
    "overlord/set": (("{s} became a client of {o}.",),),
    "overlord/end": (("{s} no longer answered to {o}.",),),
    "member_of/set": (("{s} joined {o}.",),),
    "member_of/end": (("{s} left {o}.",),),
    "ruled_by/set": (("{s} came under the rule of {o}.",),),
    "ruled_by/end": (("The rule of {o} over {s} ended.",),),
    "creed/set": (("{s} took up {o}.",),),
    "creed/end": (("{s} gave up {o}.",),),
    "high_seat_of/set": (("{s} became the high seat of {o}.",),),
    "high_seat_of/end": (("{s} ceased to be the high seat of {o}.",),),
    "holds/set": (("{s} came to hold {o}.",),),
    "holds/end": (("{s} gave up {o}.",),),
    "stays_in/set": (("{s} came to live in {o}.",),),
    "stays_in/end": (("{s} left {o}.",),),
    "state/set/standing/stronghold": (("{s} was manned.",),),
    "state/set/standing": (("{s} was inhabited.",),),
    "state/set/ruin": (("{s} fell into ruin.",),),
    "state/set/deserted": (("{s} was left deserted.",),),
    "state/set": (("{s} became {v}.",),),
    "state/end": (("{s} was no longer {v}.",),),
    "named/set": (("{s} took the name {v}.",),),
    "named/end": (("{s} gave up the name {v}.",),),
})


# Effects: what an event did through a lever, keyed by lever, or by lever and a variant
# (the flag of ``site``, the relation of ``relation``). Slots: ``target`` and the
# lever's numbers by name.

EFFECTS = _table({
    Lever.PEOPLE: (
        ("{target} lost {share} of its people to {to}.",),
        ("{target} lost {share} of its people.",
         "{share} of the people of {target} were killed or driven off."),
        ("The people of {target} suffered.",)),
    Lever.HARVEST: (
        ("Harvests in {target} fell to {factor} of their yield for {years}.",),
        ("Harvests in {target} fell to {factor} of their yield.",),
        ("Harvests in {target} failed.",)),
    Lever.TOWN_DAMAGE: (
        ("{target} lost {share} of its size.", "{share} of {target} was laid waste."),
        ("{target} was damaged.",)),
    f"{Lever.SITE}/found/stronghold": (("{target} was built.", "{target} was raised."),),
    f"{Lever.SITE}/abandon/stronghold": (("{target} was left to ruin.",),),
    f"{Lever.SITE}/found": (("{target} was settled.", "{target} was founded."),),
    f"{Lever.SITE}/abandon": (("{target} was abandoned.", "{target} was left empty."),),
    f"{Lever.SITE}/destroy": (("{target} was destroyed.",),),
    Lever.SITE: (("The state of {target} changed.",),),
    Lever.ROUTE: (
        ("Routes through {target} were closed for {years}.",),
        ("Routes through {target} were closed.",)),
    Lever.RULE: (
        ("Rule over {target} passed to {to}.", "{to} took over {target}."),
        ("Rule over {target} changed hands.",)),
    f"{Lever.RELATION}/allied": (
        ("{target} became allied with {with}.",), ("{target} entered an alliance.",)),
    f"{Lever.RELATION}/client": (
        ("{target} became a client of {with}.",), ("{target} became a client.",)),
    f"{Lever.RELATION}/neutral": (
        ("{target} owed nothing more to {with}.", "{target} was no longer bound to {with}."),
        ("{target} stood alone.",)),
    f"{Lever.RELATION}/hostile": (
        ("{target} turned hostile to {with}.",), ("{target} turned hostile.",)),
    Lever.RELATION: (
        ("The relations of {target} with {with} changed.",),
        ("The relations of {target} changed.",)),
    Lever.BELIEF: (
        ("{share} of {target} turned to {faith}.",),
        ("The faith of {target} changed.",)),
    Lever.SHARES: (
        ("{share} of {target} became {people}.",),
        ("The peoples of {target} shifted.",)),
    Lever.STRENGTH: (
        ("{target} counted for {factor} of its strength for {years}.",),
        ("{target} counted for {factor} of its strength.",),
        ("The strength of {target} changed.",)),
    Lever.PROTECT: (
        ("{target} was warded against {harms}.",),
        ("{target} was warded.",)),
    Lever.SIZE_BAND: (
        ("{target} was kept between {least} and {most} people.",),
        ("{target} was kept above {least} people.",),
        ("{target} was kept below {most} people.",),
        ("The size of {target} was bounded.",)),
    Lever.KNOWLEDGE: (
        ("Knowledge of {target} was guarded: its secrecy became {secrecy}.",),
        ("Knowledge of {target} changed.",)),
})
