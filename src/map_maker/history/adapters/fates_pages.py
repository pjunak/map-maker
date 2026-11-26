"""The pages' words on fates (LW-R5): the line under an authored event's lead, the page
``fates.md`` and its line in the index.

They live apart from ``adapters/pages.py`` because a player export holds no fate: the
export's leak check allows the words of the page modules it scans, and these are not
among them.
"""

import json
import re
from collections.abc import Sequence

from map_maker.history.domain.fates import FATE_WORDS, EntryFate, Fate, first_note
from map_maker.history.domain.ids import Identity

FATES = "fates.md"

_MARKDOWN = re.compile(r"([\\`*_\[\]<>|#])")
_REASONS = {"outside": "its years lie outside the built centuries",
            "taken": "its years lie in centuries this build took from its parent, which "
                     "were built without it",
            "gone": "it is no longer in the scenario; the rows are of centuries taken from "
                    "the parent build"}


def _escape(text: str) -> str:
    return _MARKDOWN.sub(r"\\\1", text)


def fate_anchor(found: EntryFate) -> str:
    """The anchor of an entry's section of ``fates.md``: its pointer, ``events-3``; for an
    entry the scenario no longer holds, whose pointer a current entry may have, its
    identity, ``gone-event-the-old-war``."""
    if found.reason == "gone" and found.entry.id is not None:
        return f"gone-{found.entry.id}"
    return found.entry.at.strip("/").replace("/", "-")


def fate_line(found: EntryFate, up: str, *, linked: bool = True) -> str | None:
    """The line an authored event's page says of its fate, linked to its section of
    ``fates.md`` from a page ``up`` below ``pages/`` when ``linked`` (a whole run writes
    that page, a part does not); None for an entry without rows."""
    if found.fate is None:
        return None
    label = f"[Fate]({up}{FATES}#{fate_anchor(found)})" if linked else "Fate"
    fit = "" if found.fit is None else f" Fit {found.fit:.2f}."
    count = len(found.rows)
    honoured = sum(1 for row in found.rows if row.fate is Fate.HONOURED)
    if found.fate is Fate.HONOURED and honoured == count:
        where = "the one century" if count == 1 else f"all {count} centuries"
        return f"{label}: honoured in {where} it acted in.{fit}"
    if found.fate is Fate.HONOURED:
        return (f"{label}: honoured in {honoured} of {count} centuries; in the others it "
                f"found nothing to act on.{fit}")
    return f"{label}: {FATE_WORDS[found.fate]}, {_escape(first_note(found.rows))}.{fit}"


def fates_index_line(count: int) -> str:
    return f"\n## Fates\n\n- [Fates of the scenario's entries]({FATES}): {count:,}\n"


def _cell(text: str) -> str:
    return _escape(text).replace("\n", " ")


def fates_text(fated: Sequence[EntryFate], pages: frozenset[Identity],
               page_path: str) -> str:
    """The page ``fates.md``: every entry of the scenario in document order, with its fate,
    its fit and a table of its centuries. ``page_path`` is the path of a thing's page with
    ``{kind}`` and ``{key}`` in it."""
    text = "---\n" + f"kind: {json.dumps('fates')}" + "\n---\n\n[History](index.md)\n"
    text += ("\n# Fates\n\nWhat became of each entry of the scenario, century by century: "
             "honoured, in part, overridden or not reached, with the notes that say why "
             "(fates.jsonl in each century of the build).\n")
    for found in fated:
        ident = found.entry.id
        named = ""
        if ident is not None and found.entry.kind != "override":
            path = page_path.format(kind=ident.kind, key=ident.key)
            named = (f"[{_escape(str(ident))}]({path})" if ident in pages
                     else _escape(str(ident)))
        text += f"\n## {fate_anchor(found)}\n\n"
        head = ", ".join(x for x in (named, _escape(found.entry.kind)) if x)
        if found.fate is None or found.reason == "gone":
            reason = _REASONS.get(found.reason or "outside", _REASONS["outside"])
            if found.fate is None:
                text += f"{head}: {reason}.\n"
                continue
            text += f"{head}: {reason}.\n\n"
        fit = "" if found.fit is None else f"; fit {found.fit:.2f}"
        text += f"{head}: {FATE_WORDS[found.fate]}{fit}.\n\n"
        text += "| Century | Share | Fate | Fit | Notes |\n|---|---|---|---|---|\n"
        for row in found.rows:
            notes = "; ".join(f"{_cell(n.text)} ({n.code.value})" for n in row.notes)
            score = "" if row.fit is None else f"{row.fit.score:.2f}"
            text += (f"| {row.century} | {row.share:.2f} | {FATE_WORDS[row.fate]} | {score} "
                     f"| {notes} |\n")
    return text
