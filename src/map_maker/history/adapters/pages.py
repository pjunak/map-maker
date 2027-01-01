"""The pages of a history build as Markdown files (data model, text and links; LW-C2,
LW-C5).

Pages lie under ``pages/`` in the build: one per entity and per event at
``<kind>/<key>.md``; the list pages of an entity whose box names only the greatest of a
row's things (``_list/<kind>/<key>-<predicate>.md``) or whose timeline keeps only the most
important events (``_list/<kind>/<key>-timeline.md``), and of an event whose page tells
only some of its effects (``_list/event/<key>-effects.md``); an index per kind of entity
(``_kind/<kind>.md``), per kind of event (``_event/<kind>.md``, listed in
``_kind/event.md``) and per century (``_century/<year>.md``); and ``index.md``. An index
folder starts with an underscore, which no kind or key of an identity can, so a page and
an index never share a path. No list passes ``PAGE_LIMIT``: a longer one becomes a head
page that links its parts in the folder of its name, things by the first letter of their
names (``_kind/town/b.md``), the events of a kind by century (``_event/founded/1200.md``),
a century by kind (``_century/2700/sack.md``, ``_century/2700/began-town.md``), an
event's effects in numbered parts (``_list/event/<key>-effects/part-1.md``).

Every page starts with front matter (identity, kind, name or title, dates and its
century) and links to other pages by relative paths; a thing without a page is named
without a link. A page of a record that stops at a day, as a campaign's, names that day in
the line above its title.

Pages are derived and written in place, each file only when its text changed: a run
over a build whose pages are already there writes again only the pages that differ. A
whole run removes ``index.md`` first, removes the pages of rows the record no longer
holds and writes ``index.md`` last, so pages without ``index.md`` are unfinished; a run
for a part writes only the pages of its rows and their list pages, never the indexes, and
links them to the pages there are.

A folder of pages is known by the file ``.history-pages`` a run puts there first. It keeps
what the pages were made from (the build, or the state of a campaign): a run for a part never
leaves the pages of another state beside its own. A run
into a folder that holds files but no such file is refused before anything is written or
removed, so pages never replace or remove someone's own notes; only the build's own
``pages/`` is the pages' whatever it holds.
"""

import json
import re
import unicodedata
from collections import defaultdict
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from types import MappingProxyType

from map_maker.history.adapters.fates_pages import (
    FATES,
    fate_line,
    fates_index_line,
    fates_text,
)
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.fates import EntryFate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import Level
from map_maker.history.domain.record import EVENT_KIND, EntityKind
from map_maker.history.domain.text import KIND_PLURALS, date_words, short_date, words
from map_maker.history.pipeline.pages import (
    Book,
    BoxRow,
    EntityPage,
    EventPage,
    Line,
    Name,
    Ref,
    Rich,
    ThingList,
)
from map_maker.terrain.pipeline.control import ProgressCallback

PAGES = "pages"
INDEX = "index.md"
KINDS = "_kind"
EVENT_KINDS = "_event"
CENTURIES = "_century"
LISTS = "_list"
EFFECTS = "effects"  # the list page of an event's effects
TIMELINE = "timeline"  # the list page of an entity's whole timeline
REPORT_EVERY = 25_000  # pages between reports of progress
PAGE_LIMIT = 1_000_000  # bytes a page of a list may hold; a longer list is split
PAGE_HEAD = 2_000  # what a part's front matter, trail and title may take of it
MARKER = ".history-pages"  # the file that makes a folder one of pages
MARKER_TEXT = ("Pages of a history build, written by `map-maker history pages`; a run "
               "rewrites and removes the pages here.\n")

_MARKDOWN = re.compile(r"([\\`*_\[\]<>|#])")


def page_path(identity: Identity) -> str:
    """The path of a thing's page inside ``pages/``."""
    return f"{identity.kind}/{identity.key}.md"


def century_path(year: int) -> str:
    return f"{CENTURIES}/{year:04d}.md"


def list_path(identity: Identity, key: str) -> str:
    """The path of a list page: of a row of an entity's box (``key`` a predicate's
    value), of an entity's whole timeline (``TIMELINE``) or of an event's effects
    (``EFFECTS``)."""
    return f"{LISTS}/{identity.kind}/{identity.key}-{key}.md"


def literal(text: str) -> str:
    """A name or value shown as it is in Markdown."""
    return _MARKDOWN.sub(r"\\\1", text)


def _date(date: StandardDate) -> str:
    fields = [f"year: {date.year}"]
    if date.day is not None:
        fields.append(f"day: {date.day}")
    fields.append(f"precision: {date.precision.value}")
    return "{" + ", ".join(fields) + "}"


def front(fields: Iterable[tuple[str, str | int | StandardDate | None]]) -> str:
    """YAML front matter; text as JSON strings, which YAML reads alike."""
    lines = ["---"]
    for key, value in fields:
        if value is None:
            continue
        if isinstance(value, StandardDate):
            shown = _date(value)
        elif isinstance(value, int):
            shown = str(value)
        else:
            shown = json.dumps(value, ensure_ascii=False)
        lines.append(f"{key}: {shown}")
    return "\n".join([*lines, "---", ""]) + "\n"


def _years(year: int) -> str:
    return f"Years {year - 99} to {year}"


@dataclass(frozen=True)
class _Entry:
    """What an index lists of a page."""

    path: str
    label: str
    kind: str
    start: StandardDate
    ended: StandardDate | None
    century: int


@dataclass(frozen=True)
class PagesWritten:
    """What a run did: files written, files left as they were because their text was the
    same, and pages of rows no longer in the record removed."""

    written: int
    unchanged: int
    removed: int


class _Writer:
    def __init__(self, folder: Path, pages: frozenset[Identity], *, fresh: bool,
                 there: Collection[str] | None = None, day: StandardDate | None = None,
                 more: Mapping[Identity, str] = MappingProxyType({})) -> None:
        self.folder = folder
        self.pages = pages
        self.fresh = fresh  # an empty folder: nothing to compare with
        self.there = there  # the pages a run for a part finds and writes; None: every page
        self.day = day  # the day the pages tell, when they stop at one
        self.more = more  # what stands at the end of a thing's page
        self.written = 0
        self.unchanged = 0
        self.paths: set[str] = set()
        self._folders: set[Path] = set()

    def write(self, path: str, text: str) -> None:
        """Write a file unless one with the same text is there."""
        data = text.encode("utf-8")
        target = self.folder / path
        self.paths.add(path)
        if not self.fresh:
            try:
                if target.stat().st_size == len(data) and target.read_bytes() == data:
                    self.unchanged += 1
                    return
            except FileNotFoundError:
                pass
        if target.parent not in self._folders:
            target.parent.mkdir(parents=True, exist_ok=True)
            self._folders.add(target.parent)
        with target.open("wb") as stream:
            stream.write(data)
        self.written += 1

    def rich(self, spans: Rich, here: Identity | None, up: str) -> str:
        """Spans as Markdown; a reference links to its page from a page ``up`` below
        ``pages/``, except to the page itself."""
        out: list[str] = []
        for span in spans:
            if isinstance(span, str):
                out.append(span)
            elif isinstance(span, Name):
                out.append(literal(span.text))
            elif span.id == here:
                out.append(f"**{literal(span.name)}**")
            else:
                out.append(self.ref(span, up))
        return "".join(out)

    def ref(self, ref: Ref, up: str) -> str:
        if ref.id not in self.pages:
            return literal(ref.name)
        return self.link(ref.name, page_path(ref.id), up)

    def link(self, label: str, path: str, up: str) -> str:
        """A label, linked to its page when there is one."""
        if self.there is None or path in self.there or path in self.paths:
            return f"[{literal(label)}]({up}{path})"
        return literal(label)

    def trail(self, *links: tuple[str, str], up: str = "../") -> str:
        """The line above a title: the pages above this one, and the day it tells."""
        day = "" if self.day is None else f" · {_stands(self.day)}"
        return " / ".join(self.link(label, path, up) for label, path in links) + f"{day}\n"

    def inline(self, spans: Rich, here: Identity | None, up: str) -> str:
        return " ".join(self.rich(spans, here, up).split())

    def box(self, rows: tuple[BoxRow, ...], here: Identity) -> str:
        lines = ["| | |", "|:--|:--|"]
        for row in rows:
            values = ", ".join(self.inline(value, here, "../") for value in row.values)
            if row.more and row.listed is not None:
                values += f" and [{row.more:,} more](../{list_path(here, row.listed)})"
            elif row.more:
                values += f" and {row.more:,} more"
            lines.append(f"| {row.label} | {values} |")
        return "\n".join(lines) + "\n"

    def lines(self, lines: tuple[Line, ...], here: Identity) -> str:
        out: list[str] = []
        for line in lines:
            item = f"- {line.date} · {self.ref(line.event, '../')}"
            if line.text:
                item += f": {self.inline(line.text, here, '../')}"
            out.append(item)
        return "\n".join(out) + "\n"

    def section(self, title: str, body: str) -> str:
        return f"\n## {title}\n\n{body}"


def _stands(date: StandardDate) -> str:
    """The moment the pages of a day or of a year tell."""
    if date.day is None:
        return f"as it stands at the end of the year {date.year}"
    return f"as it stands {date_words(date)}"


def _more(page: EntityPage) -> str:
    """The events left out of a timeline, linked to the list of the whole timeline and
    counted by century."""
    total = sum(count for _, count in page.more)
    by_century = ", ".join(f"{_years(century)} ({count:,})" for century, count in page.more)
    return (f"\nAnd [{total:,} more events](../{list_path(page.id, TIMELINE)}), by century: "
            f"{by_century}.\n")


def _timeline(writer: _Writer, page: EntityPage) -> None:
    kind = EntityKind(page.kind)
    text = front((("kind", "list"), ("of", str(page.id)), ("list", TIMELINE)))
    text += writer.trail(("History", INDEX), (KIND_PLURALS[kind], f"{KINDS}/{page.kind}.md"),
                         (page.name, page_path(page.id)), up="../../")
    text += f"\n# {literal(page.name)}: timeline\n"
    century = None
    for found, line in page.every_event:
        if found != century:
            century = found
            text += f"\n## {_years(century)}\n\n"
        text += f"- {line.date} · {writer.ref(line.event, '../../')}\n"
    writer.write(list_path(page.id, TIMELINE), text)


def _list(writer: _Writer, page: EntityPage, found: ThingList) -> None:
    kind = EntityKind(page.kind)
    text = front((("kind", "list"), ("of", str(page.id)), ("list", found.key)))
    text += writer.trail(("History", INDEX), (KIND_PLURALS[kind], f"{KINDS}/{page.kind}.md"),
                         (page.name, page_path(page.id)), up="../../")
    text += f"\n# {literal(page.name)}: {literal(found.label.lower())}\n\n"
    text += "".join(f"- {writer.ref(ref, '../../')}\n" for ref in found.things)
    writer.write(list_path(page.id, found.key), text)


def _effects(writer: _Writer, page: EventPage) -> None:
    fields: tuple[tuple[str, str | int], ...] = (
        ("kind", "list"), ("of", str(page.id)), ("list", EFFECTS))
    trail = (("History", INDEX),
             (words(page.kind).capitalize(), f"{EVENT_KINDS}/{page.kind}.md"),
             (page.title, page_path(page.id)))
    title = f"{page.title}: effects"

    def lines(effects: tuple[Rich, ...], up: str) -> list[str]:
        return [f"- {writer.inline(effect, page.id, up)}\n" for effect in effects]

    text = front(fields) + writer.trail(*trail, up="../../")
    text += f"\n# {literal(title)}\n\n" + "".join(lines(page.every_effect, "../../"))
    effects = page.every_effect
    _paged(writer, list_path(page.id, EFFECTS), fields, trail, title, text,
           [(None, [_Group("Effects", "part", lambda up: lines(effects, up))])])


def _entity(writer: _Writer, page: EntityPage) -> _Entry:
    path = page_path(page.id)
    kind = EntityKind(page.kind)
    text = front((("id", str(page.id)), ("kind", page.kind), ("name", page.name),
                   ("born", page.born), ("ended", page.ended), ("century", page.century)))
    text += writer.trail(("History", INDEX), (KIND_PLURALS[kind], f"{KINDS}/{page.kind}.md"),
                         (_years(page.century), century_path(page.century)))
    text += f"\n# {literal(page.name)}\n\n{writer.rich(page.text, page.id, '../')}\n\n"
    text += writer.box(page.box, page.id)
    if page.timeline:
        text += writer.section("Timeline", writer.lines(page.timeline, page.id))
    if page.more:
        text += _more(page)
    writer.write(path, text + writer.more.get(page.id, ""))
    for found in page.lists:
        _list(writer, page, found)
    if page.every_event:
        _timeline(writer, page)
    return _Entry(path, page.name, page.kind, page.born, page.ended, page.century)


def _event(writer: _Writer, page: EventPage, fate: EntryFate | None = None,
           linked: bool = True) -> _Entry:
    path = page_path(page.id)
    text = front((("id", str(page.id)), ("kind", page.kind), ("title", page.title),
                   ("start", page.start), ("end", page.end), ("century", page.century)))
    text += writer.trail(("History", INDEX),
                         (words(page.kind).capitalize(), f"{EVENT_KINDS}/{page.kind}.md"),
                         (_years(page.century), century_path(page.century)))
    text += f"\n# {literal(page.title)}\n\n{writer.rich(page.text, page.id, '../')}\n\n"
    said = None if fate is None else fate_line(fate, "../", linked=linked)
    if said is not None:
        text += f"{said}\n\n"
    text += writer.box(page.box, page.id)
    if page.participants:
        body = "".join(f"- {role}: {writer.ref(ref, '../')}\n"
                       for role, ref in page.participants)
        text += writer.section("Participants", body)
    if page.causes:
        text += writer.section("Causes", writer.lines(page.causes, page.id))
    if page.effects:
        body = "".join(f"- {writer.inline(effect, page.id, '../')}\n" for effect in page.effects)
        if page.more_effects:
            body += (f"\nAnd [{page.more_effects:,} more effects]"
                     f"(../{list_path(page.id, EFFECTS)}).\n")
        text += writer.section("Effects", body)
    if page.led_to:
        text += writer.section("Led to", writer.lines(page.led_to, page.id))
    if page.parts:
        text += writer.section("Parts", writer.lines(page.parts, page.id))
    writer.write(path, text + writer.more.get(page.id, ""))
    if page.every_effect:
        _effects(writer, page)
    return _Entry(path, page.title, page.kind, page.start, page.end, page.century)


def told_text(page: EntityPage | EventPage, pages: frozenset[Identity], level: Level,
              there: Sequence[Line] = ()) -> str:
    """What an account tells of a page (LW-G3): of a rumour its text; from known on also the box
    and who took part; at detailed the rest of the page. ``there`` are the events of a stay.
    Links lead to ``pages`` as from a page of the same folder; lists that a page cuts are
    cut and counted."""
    writer = _Writer(Path(), pages, fresh=True)
    text = f"{writer.rich(page.text, page.id, '../')}\n"
    if level is Level.RUMOUR:
        return text
    text += "\n" + writer.box(tuple(replace(row, listed=None) for row in page.box), page.id)

    def part(title: str, body: str) -> str:
        return f"\n**{title}**\n\n{body}"

    if isinstance(page, EventPage) and page.participants:
        text += part("Who", "".join(f"- {role}: {writer.ref(ref, '../')}\n"
                                    for role, ref in page.participants))
    if there:
        text += part("In that time", writer.lines(tuple(there), page.id))
    if level is not Level.DETAILED:
        return text
    if isinstance(page, EntityPage):
        if page.timeline:
            text += part("Its past", writer.lines(page.timeline, page.id))
        if page.more:
            text += f"- and {sum(count for _, count in page.more):,} more\n"
        return text
    if page.causes:
        text += part("Causes", writer.lines(page.causes, page.id))
    if page.effects:
        text += part("What it did", "".join(
            f"- {writer.inline(effect, page.id, '../')}\n" for effect in page.effects))
        if page.more_effects:
            text += f"- and {page.more_effects:,} more\n"
    if page.led_to:
        text += part("Led to", writer.lines(page.led_to, page.id))
    if page.parts:
        text += part("Parts", writer.lines(page.parts, page.id))
    return text


_LINK = re.compile(r"\[((?:\\.|[^\]\\])*)\]\(\.\./([a-z0-9_]+/[a-z0-9_-]+\.md)\)")


def relinked(text: str, there: Callable[[str], bool], up: str = "../") -> str:
    """The text of an account for a page ``up`` below ``pages/``: a link stays where its page is
    there, else its label alone."""
    return _LINK.sub(lambda link: f"[{link[1]}]({up}{link[2]})" if there(link[2]) else link[1],
                     text)


def _listed(entry: _Entry, up: str) -> str:
    return f"[{literal(entry.label)}]({up}{entry.path})"


def _by_date(entries: Iterable[_Entry]) -> list[_Entry]:
    return sorted(entries, key=lambda e: (e.start.sort_key(), e.path))


@dataclass(frozen=True)
class _Group:
    """A part of a long list: its label, the name of its page and its lines for a page
    ``up`` below ``pages/``."""

    label: str
    slug: str
    lines: Callable[[str], list[str]]


def _chunks(group: _Group, up: str) -> list[tuple[str, str, list[str]]]:
    """A group's pages: itself, or numbered pages when its lines pass ``PAGE_LIMIT``."""
    lines = group.lines(up)
    chunks: list[list[str]] = [[]]
    size = 0
    for line in lines:
        width = len(line.encode("utf-8"))
        if chunks[-1] and size + width > PAGE_LIMIT - PAGE_HEAD:
            chunks.append([])
            size = 0
        chunks[-1].append(line)
        size += width
    if len(chunks) == 1:
        return [(group.label, group.slug, lines)]
    return [(f"{group.label} ({n})", f"{group.slug}-{n}", chunk)
            for n, chunk in enumerate(chunks, start=1)]


def _paged(writer: _Writer, path: str, fields: tuple[tuple[str, str | int], ...],
           trail: tuple[tuple[str, str], ...], title: str, single: str,
           sections: Sequence[tuple[str | None, Sequence[_Group]]]) -> None:
    """Write a list at ``path``: the page ``single`` when it holds at most ``PAGE_LIMIT``
    bytes; else a head page there that links its parts, each a page in the folder named
    after it, so that a reader finds a row in two steps."""
    if len(single.encode("utf-8")) <= PAGE_LIMIT:
        writer.write(path, single)
        return
    writer.paths.add(path)  # its parts link to it before it is written
    folder = path[:-len(".md")]
    name = folder.rsplit("/", 1)[-1]
    up, part_up = "../" * path.count("/"), "../" * (path.count("/") + 1)
    head = front(fields) + writer.trail(*trail, up=up) + f"\n# {literal(title)}\n"
    for heading, groups in sections:
        head += "\n" if heading is None else f"\n## {heading}\n\n"
        for group in groups:
            for label, slug, lines in _chunks(group, part_up):
                head += f"- [{literal(label)}]({name}/{slug}.md): {len(lines):,}\n"
                text = front((*fields, ("part", label)))
                text += writer.trail(*trail, (title, path), up=part_up)
                text += f"\n# {literal(title)}: {literal(label)}\n\n" + "".join(lines)
                writer.write(f"{folder}/{slug}.md", text)
    writer.write(path, head)


def _letter(label: str) -> str:
    """The letter a name is filed under: its first letter, without accents; ``#`` for a
    name that begins otherwise."""
    for char in unicodedata.normalize("NFKD", label.casefold()):
        if char.isalnum():
            return char.upper() if "a" <= char <= "z" else "#"
    return "#"


def _indexes(writer: _Writer, things: list[_Entry], events: list[_Entry], date: StandardDate,
             fates: int = 0) -> str:
    """Write the indexes by kind, by kind of event and by century, each split into parts
    under a head page when it passes ``PAGE_LIMIT``: things by the first letter of their
    names, events of a kind by century, a century by kind; the text of ``index.md``, which
    the run writes last."""
    by_kind: dict[str, list[_Entry]] = defaultdict(list)
    by_event_kind: dict[str, list[_Entry]] = defaultdict(list)
    happened: dict[int, list[_Entry]] = defaultdict(list)
    began: dict[int, list[_Entry]] = defaultdict(list)
    for entry in things:
        by_kind[entry.kind].append(entry)
        began[entry.century].append(entry)
    for entry in events:
        by_event_kind[entry.kind].append(entry)
        happened[entry.century].append(entry)
    order = list(EntityKind)
    kinds = sorted(by_kind, key=lambda k: order.index(EntityKind(k)))
    event_kinds = sorted(by_event_kind)
    centuries = sorted({*happened, *began})

    def thing(entry: _Entry, up: str) -> str:
        return (f"- {_listed(entry, up)}: since {short_date(entry.start)}"
                + (f", until {short_date(entry.ended)}" if entry.ended is not None else "")
                + "\n")

    def dated(entry: _Entry, up: str, kind: bool = False) -> str:
        return (f"- {short_date(entry.start)} · {_listed(entry, up)}"
                + (f" ({words(entry.kind)})" if kind else "") + "\n")

    def group(label: str, slug: str, entries: list[_Entry], line: Callable[[_Entry, str], str]
              ) -> _Group:
        return _Group(label, slug, lambda up: [line(e, up) for e in entries])

    for kind in kinds:
        listed = sorted(by_kind[kind], key=lambda e: (e.label.casefold(), e.path))
        title = KIND_PLURALS[EntityKind(kind)]
        fields: tuple[tuple[str, str | int], ...] = (("kind", "index"), ("of", kind))
        text = front(fields) + writer.trail(("History", INDEX))
        text += f"\n# {title}\n\n" + "".join(thing(e, "../") for e in listed)
        letters: dict[str, list[_Entry]] = defaultdict(list)
        for entry in listed:
            letters[_letter(entry.label)].append(entry)
        groups = [group(letter, letter.lower() if letter != "#" else "other", letters[letter],
                        thing) for letter in sorted(letters, key=lambda c: (c == "#", c))]
        _paged(writer, f"{KINDS}/{kind}.md", fields, (("History", INDEX),), title, text,
               [(None, groups)])
    text = front((("kind", "index"), ("of", EVENT_KIND))) + writer.trail(("History", INDEX))
    text += "\n# Events by kind\n\n" + "".join(
        f"- [{words(kind).capitalize()}](../{EVENT_KINDS}/{kind}.md): "
        f"{len(by_event_kind[kind]):,}\n" for kind in event_kinds)
    writer.write(f"{KINDS}/{EVENT_KIND}.md", text)
    for kind in event_kinds:
        fields = (("kind", "index"), ("of", kind))
        trail = (("History", INDEX), ("Events by kind", f"{KINDS}/{EVENT_KIND}.md"))
        title = words(kind).capitalize()
        listed = _by_date(by_event_kind[kind])
        text = front(fields) + writer.trail(*trail)
        text += f"\n# {title}\n\n" + "".join(dated(e, "../") for e in listed)
        by_century: dict[int, list[_Entry]] = defaultdict(list)
        for entry in listed:
            by_century[entry.century].append(entry)
        groups = [group(_years(c), f"{c:04d}", by_century[c], dated) for c in sorted(by_century)]
        _paged(writer, f"{EVENT_KINDS}/{kind}.md", fields, trail, title, text,
               [(None, groups)])
    for century in centuries:
        fields = (("kind", "index"), ("century", century))
        title = _years(century)
        text = front(fields) + writer.trail(("History", INDEX))
        text += f"\n# {title}\n"
        sections: list[tuple[str | None, list[_Group]]] = []
        if century in happened:
            listed = _by_date(happened[century])
            text += "\n## Events\n\n" + "".join(dated(e, "../") for e in listed)
            per_kind: dict[str, list[_Entry]] = defaultdict(list)
            for entry in listed:
                per_kind[entry.kind].append(entry)
            sections.append(("Events", [group(words(k).capitalize(), k, per_kind[k], dated)
                                        for k in sorted(per_kind)]))
        if century in began:
            listed = _by_date(began[century])
            text += "\n## Began\n\n" + "".join(dated(e, "../", kind=True) for e in listed)
            per_kind = defaultdict(list)
            for entry in listed:
                per_kind[entry.kind].append(entry)
            sections.append(("Began", [
                group(KIND_PLURALS[EntityKind(k)], f"began-{k}", per_kind[k],
                      lambda e, up: dated(e, up, kind=True))
                for k in sorted(per_kind, key=lambda k: order.index(EntityKind(k)))]))
        _paged(writer, century_path(century), fields, (("History", INDEX),), title, text,
               sections)
    top = front((("kind", "index"), ("year", date.year)))
    top += f"# History\n\nThe record {_stands(date)}.\n"
    top += "\n## Things\n\n" + "".join(
        f"- [{KIND_PLURALS[EntityKind(kind)]}]({KINDS}/{kind}.md): "
        f"{len(by_kind[kind]):,}\n" for kind in kinds)
    top += f"\n## Events\n\n- [Events by kind]({KINDS}/{EVENT_KIND}.md): {len(events):,}\n"
    top += "\n## Centuries\n\n" + "".join(
        f"- [{_years(century)}]({century_path(century)})\n" for century in centuries)
    if fates:
        top += fates_index_line(fates)
    return top


def _remove_others(folder: Path, kept: set[str]) -> int:
    """Remove the pages in ``folder`` that a whole run did not write."""
    removed = 0
    for path in folder.rglob("*.md"):
        if path.relative_to(folder).as_posix() not in kept:
            path.unlink()
            removed += 1
    return removed


def _marker(state: str | None) -> str:
    return MARKER_TEXT + (f"State: {state}\n" if state is not None else "")


def are_pages_of(folder: Path, state: str) -> bool:
    """Whether the pages in ``folder`` were all written for a state (``write_pages``)."""
    try:
        return (folder / MARKER).read_text(encoding="utf-8") == _marker(state)
    except FileNotFoundError:
        return False


def write_pages(folder: Path, book: Book, among: frozenset[Identity] | None = None, *,
                owned: bool = False, progress: ProgressCallback | None = None,
                fates: Sequence[EntryFate] = (), date: StandardDate | None = None,
                state: str | None = None, more: Mapping[Identity, str] = MappingProxyType({})
                ) -> PagesWritten:
    """Write the pages of ``book`` into ``folder``: every page with the indexes, or only
    the pages of the rows ``among`` a set with their list pages. ``folder`` is new, empty,
    marked as one of pages (``MARKER``) or, when ``owned``, the build's own ``pages/``;
    any other is refused before anything changes. A file is written only when its text
    differs from the one there; a whole run removes the pages of rows the book does not
    hold and writes ``index.md`` last. ``progress`` hears of every ``REPORT_EVERY``
    pages. The fates of the scenario's entries (``fates``) give each authored event's page
    a line, and a whole run the page ``fates.md``. ``date`` is what the record tells, the end
    of the book's year unless given; each page of a record that stops at a day names it.
    ``more`` stands at the end of the pages of some things.

    ``state`` says what the pages are made from: the marker keeps it once a run is over. A run
    for a part into pages of another state removes those first, so the pages in a folder agree
    with each other."""
    if among is not None and not among <= book.pages:
        missing = sorted(among - book.pages, key=str)[:3]
        raise ValueError(f"Rows that are not in the record have no pages: "
                         f"{', '.join(map(str, missing))}.")
    fresh = not folder.exists() or not any(folder.iterdir())
    marked = (folder / MARKER).is_file()
    if not (fresh or marked or owned):
        raise ValueError(f"{folder} holds files but is not a folder of pages (it has no "
                         f"{MARKER} file), so nothing was written: give a new or empty "
                         "folder, or one an earlier pages run wrote.")
    folder.mkdir(parents=True, exist_ok=True)
    removed = 0
    if state is None or not are_pages_of(folder, state):
        (folder / MARKER).write_text(MARKER_TEXT, encoding="utf-8", newline="\n")
        if among is not None and state is not None and not fresh:
            removed = _remove_others(folder, set())
    if among is None:
        (folder / INDEX).unlink(missing_ok=True)
    there = None if among is None else {page_path(identity) for identity in among} | {
        path.relative_to(folder).as_posix() for path in folder.rglob("*.md")}
    date = date or StandardDate(book.year, None, Precision.YEAR)
    writer = _Writer(folder, book.pages, fresh=fresh, there=there,
                     day=None if date.day is None else date, more=more)
    total = len(book.pages if among is None else among)
    done = 0

    def counted[E](entry: E) -> E:
        nonlocal done
        done += 1
        if progress is not None and done % REPORT_EVERY == 0:
            progress(done / total, f"{done:,} of {total:,} pages")
        return entry

    by_event = {f.entry.id: f for f in fates if f.entry.id is not None}
    things = [counted(_entity(writer, page)) for page in book.entity_pages(among)]
    events = [counted(_event(writer, page, by_event.get(page.id), linked=among is None))
              for page in book.event_pages(among)]
    if among is None:
        if fates:
            writer.write(FATES, fates_text(fates, book.pages, "{kind}/{key}.md"))
        top = _indexes(writer, things, events, date, len(fates))
        removed = 0 if fresh else _remove_others(folder, writer.paths | {INDEX})
        writer.write(INDEX, top)
    (folder / MARKER).write_text(_marker(state), encoding="utf-8", newline="\n")
    return PagesWritten(writer.written, writer.unchanged, removed)
