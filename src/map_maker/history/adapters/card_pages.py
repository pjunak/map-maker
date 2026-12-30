"""Local events as Markdown (LW-G6). The texts of a card are Markdown as its author wrote
them, with the names of the place in them."""

from collections.abc import Callable, Iterable

from map_maker.history.domain.ids import Identity
from map_maker.history.pipeline.local_events import CardShown, LocalEvents, Shown


def _away(shown: Shown) -> str:
    return f"{shown.km:,.0f} km to the {shown.way}" if shown.way else "here"


def _full(shown: Shown, *, whole: bool) -> list[str]:
    """An offer in full. ``whole``: with the card's identity and its ends."""
    words = shown.words
    stop = "" if shown.stop is None else ", stop {} of {}".format(*shown.stop)
    about = f"*{', '.join(shown.card.about)}; until {shown.end}{stop}*"
    lines = [f"### {words.title}", "", about + (f" `{shown.card.id}`" if whole else ""), "",
             words.scene, "", words.asks, "", f"- **In truth:** {words.truth}",
             f"- **If nobody acts:** {words.delay}"]
    if whole:
        lines += [f"- **{when}:** {then}." for when, then in words.ends]
    return [*lines, ""]


def _name(_: Identity, name: str) -> str:
    return name


def event_lines(events: LocalEvents, *, whole: bool,
                link: Callable[[Identity, str], str] = _name) -> list[str]:
    """The local events about a place. ``whole``: for choosing and planning, with the
    identity of every card and the ends of those in the town. ``link`` writes the name of a
    town in a list, with a link where it has a page."""
    def mark(card: str) -> str:
        return f" `{card}`" if whole else ""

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
    lines += [f"**Within {events.km:g} km**", ""]
    lines += [f"- **{link(shown.town_id, shown.town)}**, {_away(shown)}: *{shown.words.title}.* "
              f"{shown.first_sentence}{mark(shown.card.id)}" for shown in events.near]
    if events.far:
        lines.append(f"- and {events.far} more")
    if not events.near:
        lines.append("Nothing just now.")
    if events.coming:
        lines += ["", "**Coming**", ""]
        lines += [f"- {shown.start}, **{link(shown.town_id, shown.town)}**, {_away(shown)}: "
                  f"*{shown.words.title}.*{mark(shown.card.id)}" for shown in events.coming]
    return lines


def card_lines(shown: CardShown) -> list[str]:
    """How a card fits the world, and the nearest towns that have it, the first in full."""
    lines = [f"`{shown.card.id}` fits {shown.fits:,} of {shown.towns:,} towns; "
             f"{shown.offers:,} have it now.", ""]
    if shown.nearest:
        first = shown.nearest[0]
        lines += [f"**{first.town}** (`{first.town_id}`), {_away(first)}", "",
                  *_full(first, whole=True)]
        lines += _nearest(shown.nearest[1:])
    return lines


def _nearest(offers: Iterable[Shown]) -> list[str]:
    return [f"- **{shown.town}** (`{shown.town_id}`), {_away(shown)}, until {shown.end}"
            for shown in offers]
