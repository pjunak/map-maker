"""The fates of a build's entries (ADR-0172; LW-R5): read from every century and folded.

``fates_of`` gives each entry of the build's resolved scenario with its rows, century by
century; ``summary`` the lines a build prints: how many entries were honoured, in part,
overridden or not reached, one line for each entry that was not honoured, and per code the
notes on honoured entries. Rows are matched to entries by identity (an override's is made
from what it sets), so a continued build whose scenario moved or added entries still
finds the rows of the centuries it took from its parent. An entry without rows is counted
apart: outside the built years, or in centuries taken from the parent, which were built
without it; rows of the parent's centuries whose entry the scenario no longer holds are
listed as such.
"""

from collections import Counter
from pathlib import Path

from map_maker.history.adapters.build_files import (
    SCENARIO,
    HistoryBuild,
    read_build,
    read_century_fates,
    read_resolved,
)
from map_maker.history.adapters.scenario_files import scenario_from_bytes
from map_maker.history.domain.fates import (
    FATE_WORDS,
    EntryFate,
    EntryRef,
    Fate,
    FateRow,
    first_note,
    fold_centuries,
)
from map_maker.history.domain.ids import Identity
from map_maker.history.pipeline import authored
from map_maker.history.pipeline.fates import event_ref, override_refs, override_touches
from map_maker.history.pipeline.world import overrides_of


def fates_of(build: HistoryBuild) -> tuple[EntryFate, ...]:
    """Every entry of the build's resolved scenario with its fate, in document order, then
    the entries of rows the scenario no longer holds."""
    scenario = scenario_from_bytes(read_resolved(build), str(build.path / SCENARIO))
    years = [record.year for record in build.centuries]
    taken = [y for y in years if build.parent is not None and y <= build.parent.year]
    found: dict[Identity, list[FateRow]] = {}
    seen: dict[Identity, EntryRef] = {}
    for year in years:
        for row in read_century_fates(build, year):
            if row.entry.id is not None:
                found.setdefault(row.entry.id, []).append(row)
                seen.setdefault(row.entry.id, row.entry)
    touches: list[tuple[EntryRef, list[int]]] = [
        (event_ref(entry.number, entry.event), [y for y in years if entry.active(y)])
        for entry in authored.entries(scenario)]
    touches += [(ref, [y for y in years if override_touches(o, y)])
                for ref, o in zip(override_refs(scenario), overrides_of(scenario), strict=True)]
    out: list[EntryFate] = []
    for ref, touched in touches:
        rows = tuple(found.pop(ref.id, ())) if ref.id is not None else ()
        if rows:
            fate, fit = fold_centuries(rows)
            out.append(EntryFate(ref, rows, fate, fit))
        else:
            reason = "taken" if touched and all(y in taken for y in touched) else "outside"
            out.append(EntryFate(ref, (), None, None, reason))
    for ident, rows in found.items():  # entries the scenario no longer holds
        fate, fit = fold_centuries(rows)
        out.append(EntryFate(seen[ident], tuple(rows), fate, fit, "gone"))
    return tuple(out)


def summary(path: Path) -> list[str]:
    """The lines a build prints about its entries' fates; none for a scenario without
    entries."""
    build = read_build(path)
    fated = fates_of(build)
    if not fated:
        return []
    current = [f for f in fated if f.reason != "gone"]
    counts = Counter(f.fate for f in current)
    reasons = Counter(f.reason for f in fated if f.reason is not None)
    line = ", ".join(f"{FATE_WORDS[fate]} {counts[fate]}" for fate in Fate)
    line += f"; outside the built years {reasons['outside']}"
    if reasons["taken"]:
        line += f"; in centuries taken from the parent build {reasons['taken']}"
    if reasons["gone"]:
        line += f"; no longer in the scenario {reasons['gone']}"
    lines = [f"Fates of {len(current)} entries over {len(build.centuries)} centuries "
             "(fates.jsonl in each century):", "  " + line]
    honoured_notes: Counter[str] = Counter()
    for found in current:
        if found.fate is None:
            continue
        if found.fate is Fate.HONOURED:
            for row in found.rows:
                for note in row.notes:
                    honoured_notes[note.code.value] += 1
            continue
        lines.append(f"  {FATE_WORDS[found.fate]:<12} {found.entry.name}: "
                     + first_note(found.rows))
    if honoured_notes:
        lines.append("  notes on honoured entries: " + ", ".join(
            f"{code} {count}" for code, count in sorted(honoured_notes.items())))
    return lines
