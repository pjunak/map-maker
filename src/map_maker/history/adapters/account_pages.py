"""Accounts as text (LW-G3): what the tool tells of a thing, as Markdown for the players, and
the pages and rows of their version that hold what they were told.

The accounts are laid beside the pages of the version once those are written, so no word of
those depends on them.
"""

import json
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

from map_maker.history.adapters.pages import (
    INDEX,
    front,
    literal,
    page_path,
    relinked,
    told_text,
)
from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import EVENT_KIND, Identity
from map_maker.history.domain.journal import (
    Learned,
    Passage,
    PlayersJournal,
    Source,
    StayKey,
    Telling,
)
from map_maker.history.domain.knowledge import Level, date_json, date_of_json
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.text import (
    KIND_PLURALS,
    coordinates,
    short_date,
    with_article,
    words,
)
from map_maker.history.pipeline.accounts import Sketch
from map_maker.history.pipeline.journal import RESIDENT
from map_maker.history.pipeline.pages import EntityPage

JOURNAL_PAGE = "journal.md"
BEFORE_PAGE = "before.md"
LEARNED = "What you have learned"
BEFORE = "What you knew before"
TOLD = "Told to the players"
_LIST_LINK = re.compile(r"\[((?:\\.|[^\]\\])*)\]\(\.\./(?:[^()\s/]+/){2,}[^()\s/]+\)")


def account_text(sketch: Sketch) -> str:
    """What the party learned of a thing: of a rumour of one that is no event only its kind; what
    has no page of its own is told by the owner's text, else by its kind."""
    if sketch.page is not None and not (
            sketch.level is Level.RUMOUR and isinstance(sketch.page, EntityPage)):
        return told_text(sketch.page, sketch.pages, sketch.level, sketch.there)
    if sketch.own and sketch.level is not Level.RUMOUR:
        return f"{sketch.own}\n"
    return kind_text(sketch.kind)


def kind_text(kind: str) -> str:
    """A thing told by its kind alone: "A town."."""
    kind = with_article(words(kind))
    return f"{kind[0].upper()}{kind[1:]}.\n"


# The pages of a version


def lay_accounts(folder: Path, journal: PlayersJournal) -> tuple[Learned, ...]:
    """Lay the accounts of a journal beside the pages of a players' version in ``folder``: a
    section at the end of the page of each thing, a page of that section alone where there is
    none, and ``journal.md``, which ``index.md`` then names. What only an earlier version told is
    listed in ``before.md``. The accounts with their texts as they stand there, a link to no page
    being plain words."""
    ours = {page_path(account.id) for account in journal.accounts}

    def there(path: str) -> bool:
        return path in ours or (folder / path).is_file()

    accounts = tuple(replace(account, text=relinked(account.text, there))
                     for account in journal.accounts)
    held = by_thing(accounts)
    for identity, mine in held.items():
        path = folder / page_path(identity)
        text = "" if path.is_file() else _head(mine[-1])
        text += f"\n## {LEARNED}\n" + "".join(map(_section, reversed(mine)))
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("ab") as stream:
            stream.write(text.encode("utf-8"))
    told = by_thing(a for a in accounts if a.source is not Source.VERSION)
    before = by_thing(a for a in accounts if a.source is Source.VERSION)
    _write(folder / JOURNAL_PAGE, _journal(journal, told, len(before)))
    if before:
        _write(folder / BEFORE_PAGE, _before(before))
    index = folder / INDEX
    head, things, rest = (index.read_text(encoding="utf-8") if index.is_file() else ""
                          ).partition("\n## Things\n")
    _write(index, f"{head}\n[{LEARNED}]({JOURNAL_PAGE}), by day.\n{things}{rest}")
    return accounts


def by_thing(accounts: Iterable[Learned]) -> dict[Identity, list[Learned]]:
    """Accounts by what they tell of, each thing's in their order."""
    held: dict[Identity, list[Learned]] = {}
    for account in accounts:
        held.setdefault(account.id, []).append(account)
    return held


def _write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def _head(latest: Learned) -> str:
    """The beginning of the page of a thing that has none in the version."""
    event = latest.id.kind == EVENT_KIND
    text = front((("id", str(latest.id)), ("kind", latest.kind),
                  ("title" if event else "name", latest.name)))
    text += f"[History](../{INDEX}) / [{LEARNED}](../{JOURNAL_PAGE})\n\n# {literal(latest.name)}\n"
    kind = RESIDENT if latest.id.kind == EntityKind.PERSON else latest.kind
    return text if event else f"{text}\n{kind_text(kind)}"


def _section(account: Learned) -> str:
    """An account on the page of its thing."""
    by = {Source.STAY: "you were there", Source.VERSION: "as you knew it then"}.get(
        account.source, account.by)
    text = f"\n### {_heading(account.day, account.since, by)}\n"
    if account.words is not None:
        text += f"\n{_quoted(account.words)}"
    # Of a thing that is no event a rumour tells its kind, which the page has said.
    if account.words is None or account.level is not Level.RUMOUR or account.id.kind == EVENT_KIND:
        text += f"\n{account.text}"
    return text


def _heading(day: StandardDate, since: StandardDate | None, by: str | None) -> str:
    when = short_date(day) if since in (None, day) else f"{short_date(since)} to {short_date(day)}"
    return when if by is None else f"{when} · {literal(by)}"


def _quoted(said: str) -> str:
    return "".join(f"> {line}".rstrip() + "\n" for line in said.splitlines())


def _journal(journal: PlayersJournal, held: Mapping[Identity, Sequence[Learned]], before: int
             ) -> str:
    text = front((("kind", "journal"),))
    text += f"[History]({INDEX}) · up to {short_date(journal.present)}\n\n# {LEARNED}\n"
    text += "".join(map(_passage, reversed(journal.passages)))
    if held:
        text += f"\n## All you were told of\n{_things(held)}"
    if before:
        text += (f"\n## {BEFORE}\n\nOf [{before:,} thing{'s' * (before != 1)}]({BEFORE_PAGE}) you "
                 "knew more than people tell today.\n")
    return text


def _before(held: Mapping[Identity, Sequence[Learned]]) -> str:
    return (f"{front((('kind', 'before'),))}[History]({INDEX}) / [{LEARNED}]({JOURNAL_PAGE})\n\n"
            f"# {BEFORE}\n\nThe page of each says what you knew, with its day.\n{_things(held)}")


def _things(held: Mapping[Identity, Sequence[Learned]]) -> str:
    """The things of accounts by kind and name."""
    text = ""
    named = sorted((mine[-1].name.casefold(), page_path(identity), mine[-1].name, identity.kind)
                   for identity, mine in held.items())
    for kind, title in (*((kind.value, KIND_PLURALS[kind]) for kind in EntityKind),
                        (EVENT_KIND, "Events")):
        lines = "".join(f"- [{literal(name)}]({path})\n" for _, path, name, of in named
                        if of == kind)
        text += f"\n**{title}**\n\n{lines}" if lines else ""
    return text


def _passage(passage: Passage) -> str:
    about = ", ".join(f"[{literal(name)}]({page_path(identity)})"
                      for identity, name in passage.about)
    if passage.since is not None:
        at = passage.maps[0].at if passage.maps else None
        where = f"in {about}" if at is None or about else f"at {coordinates(at.lon, at.lat)}"
        when = _heading(passage.day, passage.since, None) if passage.over \
            else f"Since {short_date(passage.since)}"
        return f"\n## {when}\n\nYou {'were' if passage.over else 'are'} {where}.\n"
    text = f"\n## {_heading(passage.day, None, passage.by)}\n"
    if passage.words is not None:
        text += f"\n{_quoted(passage.words)}"
    if about:
        text += f"\nAbout {about}.\n"
    if passage.maps:  # of one kind and size
        of = ", ".join(coordinates(seen.at.lon, seen.at.lat) if seen.name is None
                       else literal(seen.name) for seen in passage.maps)
        first = passage.maps[0]
        text += f"\nYou saw a {first.kind.value} map: {first.km:g} km about {of}.\n"
    return text


def told_section(told: Iterable[Telling]) -> str:
    """What the players were told and saw of a thing, on the game master's page of it, the
    latest first. The accounts lead to pages of the players' version, so their links are plain
    words here."""
    text = f"\n## {TOLD}\n"
    for one in reversed(tuple(told)):
        account, key = one.account, one.account.key
        stay = isinstance(key, StayKey)
        heading = _heading(account.day, key.since if stay else None,
                           "they were there" if stay else one.by)
        text += f"\n### {heading} · {account.level.word}\n"
        if one.words is not None:
            text += f"\n{_quoted(one.words)}"
        text += f"\n{relinked(account.text, lambda _: False)}"
        if one.note is not None:
            text += f"\nYour note: {literal(' '.join(one.note.split()))}\n"
    return text


# Rows, search and what the leak check is told


def account_row(account: Learned) -> dict[str, object]:
    """The line of an account in ``accounts.jsonl``."""
    row: dict[str, object] = {
        "id": str(account.id), "kind": account.kind, "name": account.name,
        "day": date_json(account.day), "source": account.source.value,
        "level": account.level.word, "text": account.text}
    row |= {key: value for key, value in (
        ("by", account.by), ("words", account.words), ("band", account.band)) if value is not None}
    if account.since is not None:
        row["since"] = date_json(account.since)
    return row


def account_of(row: Mapping[str, Any]) -> Learned:
    """The account a line of ``accounts.jsonl`` holds."""
    return Learned(
        Identity.parse(row["id"]), row["kind"], row["name"], date_of_json(row["day"]),
        Source(row["source"]), Level.of_word(row["level"]), row["text"], row.get("by"),
        row.get("words"), None if "since" not in row else date_of_json(row["since"]),
        row.get("band"))


def page_account(identity: Identity, page: str, day: StandardDate, level: Level, band: int | None
                 ) -> Learned:
    """What the page of a version said of a thing on its day, without what was laid beside it;
    a link to a list the version had is plain words."""
    text = page.partition("\n# ")[2].partition("\n\n")[2].partition(f"\n## {LEARNED}\n")[0]
    text = re.sub("^## (.+)$", r"**\1**", _LIST_LINK.sub(r"\1", text), flags=re.MULTILINE)
    return Learned(identity, *page_name(page), day, Source.VERSION, level, text, band=band)


def page_name(page: str) -> tuple[str, str]:
    """The kind of the thing a page of a version is about, and its name or title."""
    fields = dict(line.split(": ", 1) for line in page.split("---\n", 2)[1].splitlines())
    return json.loads(fields["kind"]), json.loads(fields.get("title") or fields["name"])


def searched(accounts: Sequence[Learned]) -> dict[Identity, tuple[str, str]]:
    """The name each thing has by its latest account, and the words of all of them."""
    return {identity: (mine[-1].name, "\n".join(
        part for account in mine for part in (account.name, *_said(account)) if part))
        for identity, mine in by_thing(accounts).items()}


def _said(account: Learned) -> tuple[str, ...]:
    return account.by or "", account.words or "", _plain(account.text)


def _plain(text: str) -> str:
    """The text of an account without its marks."""
    lines = (line.strip("| ") for line in relinked(text, lambda _: False).splitlines())
    return "\n".join(line.replace(" | ", ": ").replace("**", "").replace("\\", "")
                     for line in lines if line.strip("|:- "))


def given_words(journal: PlayersJournal) -> list[str]:
    """Every text and name of a journal, as given: what stands in them is the game master's to
    tell, so the leak check does not look for it."""
    found = [text for account in journal.accounts
             for text in (account.name, account.text, *_said(account))]
    for passage in journal.passages:
        found += [passage.by or "", passage.words or ""]
    return [line for text in found for line in text.splitlines()]
