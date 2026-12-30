"""Local events as Markdown (LW-G6). The texts of a card are Markdown as its author wrote
them, with the names of the place in them."""

from collections.abc import Callable, Iterable

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.pipeline.kept_cards import Kept, State
from map_maker.history.pipeline.local_events import (
    CardShown,
    LocalEvents,
    Shown,
    Waiting,
    day_words,
)


def _away(km: float, way: str) -> str:
    return f"{km:,.0f} km to the {way}" if way else "here"


def _until(shown: Shown) -> str:
    return f"ran out on {shown.end}: nobody acted" if shown.over else f"until {shown.end}"


def _full(shown: Shown, *, whole: bool) -> list[str]:
    """An offer in full, one that is pinned with its ends. ``whole``: any with them, and with
    the card's identity. An end has the number ``campaign cards --end`` takes."""
    words = shown.words
    stop = "" if shown.stop is None else ", stop {} of {}".format(*shown.stop)
    about = (f"*{', '.join(shown.about)}; {'pinned, ' if shown.pinned else ''}{_until(shown)}"
             f"{stop}*")
    lines = [f"### {words.title}", "", about + (f" `{shown.card}`" if whole else ""), "",
             words.scene, "", words.asks, "", f"- **In truth:** {words.truth}",
             f"- **If nobody acts:** {words.delay}"]
    if whole or shown.pinned:
        lines += ["", *(f"{n}. **{when}:** {then}."
                        for n, (when, then) in enumerate(words.ends, start=1))]
    return [*lines, ""]


def _name(_: Identity, name: str) -> str:
    return name


def event_lines(events: LocalEvents, *, whole: bool,
                link: Callable[[Identity, str], str] = _name) -> list[str]:
    """The local events about a place. ``whole``: for choosing and planning, with the
    identity of every card and the ends of all in the town. ``link`` writes the name of a
    town in a list, with a link where it has a page."""
    def mark(card: str) -> str:
        return f" `{card}`" if whole else ""

    def town(shown: Shown) -> str:
        return f"**{link(shown.town_id, shown.town)}**, {_away(shown.km, shown.way)}"

    lines: list[str] = []
    for shown in events.here:
        lines += _full(shown, whole=whole)
    if not events.here:
        lines += ["Nothing just now.", ""]
    if events.more:
        lines += [f"And {events.more} more here.", ""]
    if events.also:
        lines += ["**Also fits here:** " + "; ".join(
            f"{title}{mark(card)}" for title, card in events.also) + ".", ""]
    if events.elsewhere:
        lines += ["**Pinned elsewhere**", "", *(
            f"- {town(shown)}, {_until(shown)}: *{shown.words.title}.* {shown.first_sentence}"
            f"{mark(shown.card)}" for shown in events.elsewhere), ""]
    if events.waiting:
        lines += ["**Waiting for a place**", "", *(
            f"- {_waits(card)}{mark(card.card)}" for card in events.waiting), ""]
    lines += [f"**Within {events.km:g} km**", ""]
    lines += [f"- {town(shown)}: *{shown.words.title}.* {shown.first_sentence}"
              f"{mark(shown.card)}" for shown in events.near]
    if events.far:
        lines.append(f"- and {events.far} more")
    if not events.near:
        lines.append("Nothing just now.")
    if events.coming:
        lines += ["", "**Coming**", ""]
        lines += [f"- {shown.start}, {town(shown)}: *{shown.words.title}.*{mark(shown.card)}"
                  for shown in events.coming]
    return lines


def _waits(card: Waiting) -> str:
    if card.title is None:
        return "a card that no file holds any more, or that is switched off"
    if card.nearest is None:
        return f"*{card.title}*"
    town, km, way = card.nearest
    return f"*{card.title}*, nearest {town}, {_away(km, way)}"


def kept_line(line: Kept, name: Callable[[Identity], str], now: StandardDate) -> str:
    """What the campaign keeps of a card, on one line that names the card."""
    since = f"since {day_words(line.at, now)}"
    if line.town is None or line.words is None or line.ends is None:
        return f"`{line.card}` " + (f"waits for a place {since}" if line.waits
                                    else f"is dismissed from the campaign {since}")
    text = f"`{line.card}` {line.state.value} in {name(line.town)} on {day_words(line.at, now)}"
    if line.state is not State.PLAYED:
        until = f"ran out on {day_words(line.ends, now)}" if line.over(now) else \
            f"until {day_words(line.ends, now)}"
        return f"{text}, {until}: {line.words.title}"
    came = [] if line.end is None else [line.words.ends[line.end - 1][0]]
    return ": ".join((text, "; ".join((line.words.title, *came, *filter(None, (line.note,))))))


def card_lines(shown: CardShown) -> list[str]:
    """How a card fits the world, and the nearest towns that have it, the first in full."""
    lines = [f"`{shown.card}` fits {shown.fits:,} of {shown.towns:,} towns; "
             f"{shown.offers:,} have it now.", ""]
    if shown.nearest:
        first = shown.nearest[0]
        lines += [f"**{first.town}** (`{first.town_id}`), {_away(first.km, first.way)}", "",
                  *_full(first, whole=True)]
        lines += _nearest(shown.nearest[1:])
    return lines


def _nearest(offers: Iterable[Shown]) -> list[str]:
    return [f"- **{shown.town}** (`{shown.town_id}`), {_away(shown.km, shown.way)}, "
            f"until {shown.end}"
            for shown in offers]
