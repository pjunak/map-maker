"""The pages of a history build as Markdown files (data model, text and links; LW-C2).

Pages lie under ``pages/`` in the build: one per entity and per event at
``<kind>/<key>.md``; an index per kind of entity (``_kind/<kind>.md``), per kind of
event (``_event/<kind>.md``, listed in ``_kind/event.md``) and per century
(``_century/<year>.md``); and ``index.md``. An index folder starts with an underscore,
which no kind or key of an identity can, so a page and an index never share a path.

Every page starts with front matter (identity, kind, name or title, dates and its
century) and links to other pages by relative paths; a thing without a page is named
without a link. Pages are derived and rebuilt whole: a run writes a new folder and puts
it in the place of the old one, so a failed run leaves the pages before it.
"""

import json
import re
import shutil
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import EVENT_KIND, EntityKind
from map_maker.history.domain.text import KIND_PLURALS, short_date, words
from map_maker.history.pipeline.pages import (
    Book,
    BoxRow,
    EntityPage,
    EventPage,
    Line,
    Name,
    Ref,
    Rich,
)

PAGES = "pages"
INDEX = "index.md"
KINDS = "_kind"
EVENT_KINDS = "_event"
CENTURIES = "_century"

_MARKDOWN = re.compile(r"([\\`*_\[\]<>|#])")


def page_path(identity: Identity) -> str:
    """The path of a thing's page inside ``pages/``."""
    return f"{identity.kind}/{identity.key}.md"


def century_path(year: int) -> str:
    return f"{CENTURIES}/{year:04d}.md"


def _escape(text: str) -> str:
    """A name or value shown as it is in Markdown."""
    return _MARKDOWN.sub(r"\\\1", text)


def _date(date: StandardDate) -> str:
    fields = [f"year: {date.year}"]
    if date.day is not None:
        fields.append(f"day: {date.day}")
    fields.append(f"precision: {date.precision.value}")
    return "{" + ", ".join(fields) + "}"


def _front(fields: Iterable[tuple[str, str | int | StandardDate | None]]) -> str:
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


class _Writer:
    def __init__(self, folder: Path, pages: frozenset[Identity]) -> None:
        self.folder = folder
        self.pages = pages
        self.count = 0

    def write(self, path: str, text: str) -> None:
        target = self.folder / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(text.encode("utf-8"))
        self.count += 1

    def rich(self, spans: Rich, here: Identity | None, up: str) -> str:
        """Spans as Markdown; a reference links to its page from a page ``up`` below
        ``pages/``, except to the page itself."""
        out: list[str] = []
        for span in spans:
            if isinstance(span, str):
                out.append(span)
            elif isinstance(span, Name):
                out.append(_escape(span.text))
            elif span.id == here:
                out.append(f"**{_escape(span.name)}**")
            else:
                out.append(self.ref(span, up))
        return "".join(out)

    def ref(self, ref: Ref, up: str) -> str:
        if ref.id in self.pages:
            return f"[{_escape(ref.name)}]({up}{page_path(ref.id)})"
        return _escape(ref.name)

    def inline(self, spans: Rich, here: Identity | None, up: str) -> str:
        return " ".join(self.rich(spans, here, up).split())

    def box(self, rows: tuple[BoxRow, ...], here: Identity) -> str:
        lines = ["| | |", "|:--|:--|"]
        for row in rows:
            values = ", ".join(self.inline(value, here, "../") for value in row.values)
            if row.more:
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


def _trail(*links: tuple[str, str]) -> str:
    return " / ".join(f"[{_escape(label)}](../{path})" for label, path in links) + "\n"


def _entity(writer: _Writer, page: EntityPage) -> _Entry:
    path = page_path(page.id)
    kind = EntityKind(page.kind)
    text = _front((("id", str(page.id)), ("kind", page.kind), ("name", page.name),
                   ("born", page.born), ("ended", page.ended), ("century", page.century)))
    text += _trail(("History", INDEX), (KIND_PLURALS[kind], f"{KINDS}/{page.kind}.md"),
                   (_years(page.century), century_path(page.century)))
    text += f"\n# {_escape(page.name)}\n\n{writer.rich(page.text, page.id, '../')}\n\n"
    text += writer.box(page.box, page.id)
    if page.timeline:
        text += writer.section("Timeline", writer.lines(page.timeline, page.id))
    writer.write(path, text)
    return _Entry(path, page.name, page.kind, page.born, page.ended, page.century)


def _event(writer: _Writer, page: EventPage) -> _Entry:
    path = page_path(page.id)
    text = _front((("id", str(page.id)), ("kind", page.kind), ("title", page.title),
                   ("start", page.start), ("end", page.end), ("century", page.century)))
    text += _trail(("History", INDEX),
                   (words(page.kind).capitalize(), f"{EVENT_KINDS}/{page.kind}.md"),
                   (_years(page.century), century_path(page.century)))
    text += f"\n# {_escape(page.title)}\n\n{writer.rich(page.text, page.id, '../')}\n\n"
    text += writer.box(page.box, page.id)
    if page.participants:
        body = "".join(f"- {role}: {writer.ref(ref, '../')}\n"
                       for role, ref in page.participants)
        text += writer.section("Participants", body)
    if page.causes:
        text += writer.section("Causes", writer.lines(page.causes, page.id))
    if page.effects:
        body = "".join(f"- {writer.inline(effect, page.id, '../')}\n" for effect in page.effects)
        text += writer.section("Effects", body)
    if page.led_to:
        text += writer.section("Led to", writer.lines(page.led_to, page.id))
    if page.parts:
        text += writer.section("Parts", writer.lines(page.parts, page.id))
    writer.write(path, text)
    return _Entry(path, page.title, page.kind, page.start, page.end, page.century)


def _listed(entry: _Entry, up: str) -> str:
    return f"[{_escape(entry.label)}]({up}{entry.path})"


def _by_date(entries: Iterable[_Entry]) -> list[_Entry]:
    return sorted(entries, key=lambda e: (e.start.sort_key(), e.path))


def _indexes(writer: _Writer, things: list[_Entry], events: list[_Entry], year: int) -> None:
    kinds = sorted({entry.kind for entry in things}, key=lambda k: list(EntityKind).index(
        EntityKind(k)))
    event_kinds = sorted({entry.kind for entry in events})
    centuries = sorted({entry.century for entry in (*things, *events)})
    top = _front((("kind", "index"), ("year", year)))
    top += f"# History\n\nThe record as it stands at the end of the year {year}.\n"
    top += "\n## Things\n\n" + "".join(
        f"- [{KIND_PLURALS[EntityKind(kind)]}]({KINDS}/{kind}.md): "
        f"{sum(e.kind == kind for e in things):,}\n" for kind in kinds)
    top += f"\n## Events\n\n- [Events by kind]({KINDS}/{EVENT_KIND}.md): {len(events):,}\n"
    top += "\n## Centuries\n\n" + "".join(
        f"- [{_years(century)}]({century_path(century)})\n" for century in centuries)
    writer.write(INDEX, top)
    for kind in kinds:
        listed = sorted((e for e in things if e.kind == kind),
                        key=lambda e: (e.label.casefold(), e.path))
        title = KIND_PLURALS[EntityKind(kind)]
        text = _front((("kind", "index"), ("of", kind))) + _trail(("History", INDEX))
        text += f"\n# {title}\n\n" + "".join(
            f"- {_listed(e, '../')}: since {short_date(e.start)}"
            + (f", until {short_date(e.ended)}" if e.ended is not None else "") + "\n"
            for e in listed)
        writer.write(f"{KINDS}/{kind}.md", text)
    text = _front((("kind", "index"), ("of", EVENT_KIND))) + _trail(("History", INDEX))
    text += "\n# Events by kind\n\n" + "".join(
        f"- [{words(kind).capitalize()}](../{EVENT_KINDS}/{kind}.md): "
        f"{sum(e.kind == kind for e in events):,}\n" for kind in event_kinds)
    writer.write(f"{KINDS}/{EVENT_KIND}.md", text)
    for kind in event_kinds:
        text = _front((("kind", "index"), ("of", kind)))
        text += _trail(("History", INDEX), ("Events by kind", f"{KINDS}/{EVENT_KIND}.md"))
        text += f"\n# {words(kind).capitalize()}\n\n" + "".join(
            f"- {short_date(e.start)} · {_listed(e, '../')}\n"
            for e in _by_date(e for e in events if e.kind == kind))
        writer.write(f"{EVENT_KINDS}/{kind}.md", text)
    for century in centuries:
        text = _front((("kind", "index"), ("century", century))) + _trail(("History", INDEX))
        text += f"\n# {_years(century)}\n"
        happened = _by_date(e for e in events if e.century == century)
        if happened:
            text += "\n## Events\n\n" + "".join(
                f"- {short_date(e.start)} · {_listed(e, '../')}\n" for e in happened)
        began = _by_date(e for e in things if e.century == century)
        if began:
            text += "\n## Began\n\n" + "".join(
                f"- {short_date(e.start)} · {_listed(e, '../')} ({words(e.kind)})\n"
                for e in began)
        writer.write(century_path(century), text)


def write_pages(build: Path, book: Book) -> int:
    """Write the pages of ``book`` to ``pages/`` in the build folder, in the place of any
    there before; the number of files written."""
    folder = build / PAGES
    pending = build / f"{PAGES}.pending"
    old = build / f"{PAGES}.old"
    for leftover in (pending, old):
        if leftover.exists():
            shutil.rmtree(leftover)
    pending.mkdir()
    writer = _Writer(pending, book.pages)
    try:
        things = [_entity(writer, page) for page in book.entity_pages()]
        events = [_event(writer, page) for page in book.event_pages()]
        _indexes(writer, things, events, book.year)
    except BaseException:
        shutil.rmtree(pending)
        raise
    if folder.exists():
        folder.rename(old)
    pending.rename(folder)
    if old.exists():
        shutil.rmtree(old)
    return writer.count
