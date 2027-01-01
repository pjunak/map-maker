"""The folder of a campaign (data model, campaign; ``campaign-v1.schema.json``; LW-G0).

``campaign.json`` is the campaign: a folder without it is none. ``forecast.jsonl`` holds
the dates the campaign keeps in place of the build's: a line for each event the game master
has shifted or cancelled, and for each the present has passed to which the build gives no
day. ``cards.jsonl``, written once there is something to keep, has a line for each local event
that was pinned, dismissed or played (``pipeline/kept_cards.py``), and ``shown.jsonl`` one for
each thing the party was told of or saw (``journal_files.py``). ``now.md`` says how the world
stands for the game master, with links to the pages the folder holds; it is worked out from the
campaign, the build and the cards and is written again whenever the campaign changes, after
``campaign.json``, so it never tells of a day the campaign has not reached. Each is replaced
whole, through a pending name, and a write that fails leaves the folder as it was.
"""

import json
import os
import re
from collections.abc import Callable, Iterable, Mapping, Sequence
from hashlib import sha256
from pathlib import Path
from typing import cast

from map_maker.history.adapters.card_pages import event_lines
from map_maker.history.adapters.journal_files import SHOWN, encode_shown
from map_maker.history.adapters.pages import PAGES, are_pages_of, page_path
from map_maker.history.domain.campaign import Campaign, Party, Stay
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.journal import Reminder, Shown
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import NameToken, parse_text
from map_maker.history.pipeline.card_words import Words
from map_maker.history.pipeline.forecast import Lines
from map_maker.history.pipeline.kept_cards import Kept, State, in_order
from map_maker.history.pipeline.local_events import LocalEvents
from map_maker.history.pipeline.now import Item, NowPage
from map_maker.terrain.adapters.build_identity import canonical_json

SCHEMA = "history-campaign-v1"
CAMPAIGN = "campaign.json"
FORECAST = "forecast.jsonl"
CARDS = "cards.jsonl"
NOW = "now.md"

_KEYS = {"schema", "build", "build_sha256", "began", "present", "place", "home", "party",
         "secret"}
_TEXTS = ("title", "scene", "asks", "truth", "delay")
_MARKDOWN = re.compile(r"([\\`*_\[\]<>|#])")


class CampaignFileError(ValueError):
    """A campaign folder without its file, or a file that is not a campaign's."""


# campaign.json


def _date_json(date: StandardDate) -> dict[str, object]:
    return {"year": date.year, "day": date.day, "precision": date.precision.value}


def _place_json(place: Identity | Point) -> dict[str, object]:
    return {"town": str(place)} if isinstance(place, Identity) \
        else {"lon": place.lon, "lat": place.lat}


def encode_campaign(campaign: Campaign) -> bytes:
    party = campaign.party
    return canonical_json({
        "schema": SCHEMA, "build": campaign.build, "build_sha256": campaign.build_sha256,
        "began": _date_json(campaign.began), "present": _date_json(campaign.present),
        "place": _place_json(campaign.place),
        "home": [str(home) for home in campaign.home],
        "party": {**{name: None if of is None else str(of) for name, of in (
            ("people", party.people), ("faith", party.faith), ("kingdom", party.kingdom))},
            "orders": [str(order) for order in party.orders]},
        "secret": campaign.secret,
        **({} if campaign.cards is None else {"cards": campaign.cards}),
        **({} if campaign.since is None else {"since": _date_json(campaign.since)}),
        **({} if not campaign.been else {"been": [
            {"place": _place_json(stay.place), "since": _date_json(stay.since),
             "until": _date_json(cast(StandardDate, stay.until))} for stay in campaign.been]}),
    })


def _object(value: object, what: str, keys: set[str], maybe: Iterable[str] = ()
            ) -> dict[str, object]:
    """A JSON object with some keys, and no others but those it may have."""
    if not isinstance(value, dict) or set(cast(dict[str, object], value)) - set(maybe) != keys:
        raise ValueError(f"{what} needs the keys {sorted(keys)} and no other")
    return cast(dict[str, object], value)


def _text(value: object, what: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{what} is a string")
    return value


def _identities(value: object, what: str) -> tuple[Identity, ...]:
    if not isinstance(value, list):
        raise ValueError(f"{what} is a list")
    return tuple(Identity.parse(_text(item, what)) for item in cast(list[object], value))


def _date(value: object, what: str) -> StandardDate:
    item = _object(value, what, {"year", "day", "precision"})
    year, day = item["year"], item["day"]
    if type(year) is not int or type(day) is not int or item["precision"] != Precision.DAY:
        raise ValueError(f"{what} is a date with a year, a day and the precision 'day'")
    return StandardDate(year, day, Precision.DAY)


def _place(value: object) -> Identity | Point:
    item = cast(dict[str, object], value) if isinstance(value, dict) else {}
    if set(item) == {"town"}:
        return Identity.parse(_text(item["town"], "place.town"))
    item = _object(item, "place", {"lon", "lat"})
    lon, lat = item["lon"], item["lat"]
    if type(lon) not in (int, float) or type(lat) not in (int, float):
        raise ValueError("place.lon and place.lat are numbers")
    return Point(cast(float, lon), cast(float, lat))


def _been(value: object) -> tuple[Stay, ...]:
    if not isinstance(value, list):
        raise ValueError("been is a list")
    stays = [_object(item, "a place in been", {"place", "since", "until"})
             for item in cast(list[object], value)]
    return tuple(Stay(_place(stay["place"]), _date(stay["since"], "been.since"),
                      _date(stay["until"], "been.until")) for stay in stays)


def _party(value: object) -> Party:
    item = _object(value, "party", {"people", "faith", "kingdom", "orders"})
    people, faith, kingdom = (
        None if item[key] is None else Identity.parse(_text(item[key], f"party.{key}"))
        for key in ("people", "faith", "kingdom"))
    return Party(people, faith, kingdom, _identities(item["orders"], "party.orders"))


def read_campaign(folder: Path) -> Campaign:
    """The campaign in ``folder``."""
    path = folder / CAMPAIGN
    try:
        data = path.read_bytes()
    except OSError:
        raise CampaignFileError(f"{folder} is not a campaign: it has no {CAMPAIGN}.") from None
    try:
        item = _object(json.loads(data.decode("utf-8")), "a campaign", _KEYS,
                       {"cards", "since", "been"})
        if item["schema"] != SCHEMA:
            raise ValueError(f"its schema is {item['schema']!r}, not {SCHEMA!r}")
        return Campaign(
            _text(item["build"], "build"), _text(item["build_sha256"], "build_sha256"),
            _date(item["began"], "began"), _date(item["present"], "present"),
            _place(item["place"]), _identities(item["home"], "home"), _party(item["party"]),
            _text(item["secret"], "secret"),
            _text(item["cards"], "cards") if "cards" in item else None,
            _date(item["since"], "since") if "since" in item else None,
            _been(item["been"]) if "been" in item else ())
    except ValueError as error:
        raise CampaignFileError(f"{path}: {str(error).removesuffix('.')}.") from None


# forecast.jsonl


def encode_forecast(lines: Lines) -> bytes:
    """What a campaign holds of events, one line per event in the order of the identities."""
    return "".join(
        json.dumps({"event": str(event), **({"cancelled": True} if start is None else
                                            {"start": _date_json(start)})},
                   sort_keys=True, separators=(",", ":")) + "\n"
        for event, start in sorted(lines.items(), key=lambda item: str(item[0]))
    ).encode("ascii")


def read_forecast(folder: Path) -> dict[Identity, StandardDate | None]:
    """What the campaign in ``folder`` holds of events (``forecast.Lines``)."""
    path = folder / FORECAST
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        raise CampaignFileError(f"{folder} is not a whole campaign: it has no {FORECAST}."
                                ) from None
    kept: dict[Identity, StandardDate | None] = {}
    for number, line in enumerate(lines, start=1):
        try:
            cancelled = '"cancelled"' in line
            item = _object(json.loads(line), "a line",
                           {"event", "cancelled" if cancelled else "start"})
            event = Identity.parse(_text(item["event"], "event"))
            if event in kept:
                raise ValueError(f"{event} has two lines")
            if cancelled and item["cancelled"] is not True:
                raise ValueError("cancelled is true, or the line is left out")
            kept[event] = None if cancelled else _date(item["start"], "start")
        except ValueError as error:
            raise CampaignFileError(f"{path}:{number}: {str(error).removesuffix('.')}."
                                    ) from None
    return kept


# cards.jsonl


def encode_kept(kept: Iterable[Kept]) -> bytes:
    """What a campaign keeps of local events, one line for each, by day, card and town."""
    return "".join(json.dumps(_kept_json(line), sort_keys=True, separators=(",", ":")) + "\n"
                   for line in in_order(kept)).encode("ascii")


def _kept_json(line: Kept) -> dict[str, object]:
    out: dict[str, object] = {"card": line.card, "state": line.state.value,
                              "at": _date_json(line.at)}
    if line.town is not None:
        assert line.ends is not None and line.words is not None  # an offer has all of it
        words = line.words
        out |= {"town": str(line.town), "ends": _date_json(line.ends), "about": list(line.about),
                "who": {part: str(person) for part, person in words.who.items()},
                "words": {**{name: getattr(words, name) for name in _TEXTS},
                          "ends": [{"when": when, "then": then} for when, then in words.ends]}}
    return out | {name: value for name, value in (("end", line.end), ("note", line.note))
                  if value is not None}


def read_kept(folder: Path) -> tuple[Kept, ...]:
    """What the campaign in ``folder`` keeps of local events; nothing without a file."""
    path = folder / CARDS
    kept: list[Kept] = []
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else ()
    for number, text in enumerate(lines, start=1):
        try:
            line = _kept(json.loads(text))
            if any((line.card, line.town) == (other.card, other.town) for other in kept):
                raise ValueError(f"{line.card} has two lines in one place")
            kept.append(line)
        except ValueError as error:
            raise CampaignFileError(f"{path}:{number}: {str(error).removesuffix('.')}."
                                    ) from None
    return in_order(kept)


def _kept(value: object) -> Kept:
    given = cast(dict[str, object], value) if isinstance(value, dict) else {}
    there = "town" in given
    offer = {"town", "ends", "about", "who", "words"} if there else set[str]()
    item = _object(given, "a line", {"card", "state", "at"} | offer, ("end", "note"))
    state, end = _text(item["state"], "state"), item.get("end")
    if state not in tuple(State):
        raise ValueError(f"state is one of {', '.join(State)}")
    if "end" in item and type(end) is not int:
        raise ValueError("end is the number of an end")
    return Kept(
        _text(item["card"], "card"), State(state), _date(item["at"], "at"),
        Identity.parse(_text(item["town"], "town")) if there else None,
        _date(item["ends"], "ends") if there else None,
        _strings(item["about"], "about") if there else (),
        _words(item["words"], item["who"]) if there else None,
        cast(int | None, end), _text(item["note"], "note") if "note" in item else None)


def _strings(value: object, what: str) -> tuple[str, ...]:
    if not isinstance(value, list):
        raise ValueError(f"{what} is a list")
    return tuple(_text(item, what) for item in cast(list[object], value))


def _words(value: object, who: object) -> Words:
    item = _object(value, "words", {*_TEXTS, "ends"})
    if not isinstance(who, dict) or not isinstance(item["ends"], list):
        raise ValueError("who is an object and words.ends a list")
    ends = [_object(end, "an end", {"when", "then"}) for end in cast(list[object], item["ends"])]
    return Words(
        **{name: _text(item[name], f"words.{name}") for name in _TEXTS},
        ends=tuple((_text(end["when"], "when"), _text(end["then"], "then")) for end in ends),
        who={part: Identity.parse(_text(person, f"who.{part}"))
             for part, person in cast(dict[str, object], who).items()})


def campaign_state(campaign: Campaign, lines: Lines) -> str:
    """What the caches of a campaign are made from: its build, its first day, its present and
    its forecast. Where the party is and what it keeps of local events do not count."""
    dates = [[date.year, date.day] for date in (campaign.began, campaign.present)]
    return sha256(canonical_json({"build_sha256": campaign.build_sha256, "dates": dates})
                  + encode_forecast(lines)).hexdigest()


# Writing


def now_text(page: NowPage, events: LocalEvents, told: Sequence[Reminder],
             name: Callable[[Identity], str], folder: Path, state: str) -> str:
    """The page of the world now as Markdown, with the last entries of the journal and the local
    events about the party. The
    things it names are tokens: ``name`` gives the name of each, which links to its page where
    the campaign in ``folder`` has one that was written for its ``state``. The texts of cards
    hold names as plain words."""
    there = are_pages_of(folder / PAGES, state)

    def link(identity: Identity, called: str) -> str:
        path = f"{PAGES}/{page_path(identity)}"
        return f"[{_plain(called)}]({path})" if there and (folder / path).is_file() \
            else _plain(called)

    def linked(text: str) -> str:
        return "".join(link(part.id, name(part.id)) if isinstance(part, NameToken)
                       else _plain(str(part)) for part in parse_text(text))

    def entries(items: tuple[Item, ...]) -> str:
        if not items:
            return "Nothing."
        return "\n".join(line for item in items for line in (
            f"- {linked(item.text)}", *(f"  - {linked(text)}" for text in item.under)))

    def recalled(entry: Reminder) -> str:
        about = ", ".join(link(identity, called) for identity, called in entry.about)
        return "\n".join((f"- {_plain(entry.line)}", *([f"  - about {about}"] if about else []), *(
            [] if entry.note is None else [f"  - note: {_plain(' '.join(entry.note.split()))}"])))

    parts = [f"# {linked(page.title)}", "## Here", linked(page.here),
             *(["## Last told to the players, with your notes (secret)",
                "\n".join(map(recalled, told))] if told else []),
             "## Local events (secret)",
             "\n".join(event_lines(events, whole=False, link=link)), "## Under way",
             entries(page.under_way), "## To come (secret)"]
    for span in page.to_come:
        parts += [f"**{span.title}**", entries(span.items)]
        if span.more is not None:
            parts.append(f"… and {span.more.count:,} more. To list them all, in this folder: "
                         f"`map-maker history campaign forecast . --until {span.more.until}`")
    if page.ends is not None:
        parts.append(linked(page.ends))
    if page.misfits:
        parts += ["## Does not fit (secret)",
                  "\n".join(f"- {linked(text)}" for text in page.misfits)]
    return "\n\n".join(parts) + "\n"


def _plain(text: str) -> str:
    return _MARKDOWN.sub(r"\\\1", text)


def _pending(path: Path) -> Path:
    return path.with_name(path.name + ".pending")


def _replace(folder: Path, files: Mapping[str, bytes]) -> None:
    """Write files into a folder, made when it is new, one after the other in their order.
    When one cannot be written, as Windows refuses while another program holds it open, the
    folder is left as it was."""
    new = {folder / name: data for name, data in files.items()}
    old = {path: path.read_bytes() if path.exists() else None for path in new}
    made = [path for path in (folder, *folder.parents) if not path.exists()]
    replaced: list[Path] = []
    try:
        folder.mkdir(parents=True, exist_ok=True)
        for path, data in new.items():
            _pending(path).write_bytes(data)
        for path in new:
            os.replace(_pending(path), path)
            replaced.append(path)
    except OSError:
        for path in reversed(replaced):
            if (data := old[path]) is None:
                path.unlink()
            else:
                _pending(path).write_bytes(data)
                os.replace(_pending(path), path)
        for path in new:
            _pending(path).unlink(missing_ok=True)
        for path in made:
            if path.exists():
                path.rmdir()
        raise


def write_campaign(folder: Path, campaign: Campaign, lines: Lines, kept: Iterable[Kept],
                   shown: Iterable[Shown], page: NowPage, events: LocalEvents,
                   told: Sequence[Reminder], name: Callable[[Identity], str]) -> Path:
    """Write the campaign into its folder, made when it is new; the path of ``now.md``, whose
    tokens ``name`` gives the names of. The
    dates it keeps come first: those a step of the present adds are the ones the events have
    anyway, so a run that is ended in between leaves a campaign that can go on."""
    _replace(folder, {FORECAST: encode_forecast(lines),
                      **{name: data for name, data in (
                          (CARDS, encode_kept(kept)), (SHOWN, encode_shown(shown)))
                         if data or (folder / name).exists()},
                      CAMPAIGN: encode_campaign(campaign),
                      NOW: now_text(page, events, told, name, folder,
                                    campaign_state(campaign, lines)).encode("utf-8")})
    return folder / NOW


def write_shown(folder: Path, shown: Iterable[Shown]) -> None:
    """Write ``shown.jsonl`` alone, once a command that only reads has made accounts."""
    _replace(folder, {SHOWN: encode_shown(shown)})


def write_now(folder: Path, page: NowPage, events: LocalEvents, told: Sequence[Reminder],
              name: Callable[[Identity], str], state: str) -> None:
    """Write ``now.md`` alone again, once the pages it links to are written."""
    _replace(folder, {NOW: now_text(page, events, told, name, folder, state).encode("utf-8")})
