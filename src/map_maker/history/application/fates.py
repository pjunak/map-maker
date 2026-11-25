"""The fates of a build's entries (ADR-0172; LW-R5): read from every century and folded.

``fates_of`` gives each entry of the build's resolved scenario with its rows, century by
century; ``summary`` the lines a build prints: how many entries were honoured, in part,
overridden or not reached, one line for each entry that was not honoured, and per code the
notes on honoured entries. An entry whose years lie wholly outside the built centuries
has no row and is counted apart.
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
    Fate,
    FateRow,
    first_note,
    fold_centuries,
)
from map_maker.history.pipeline.fates import event_ref, override_pointers, override_ref

_WORDS = FATE_WORDS


def fates_of(build: HistoryBuild) -> tuple[EntryFate, ...]:
    """Every entry of the build's resolved scenario with its fate, in document order."""
    scenario = scenario_from_bytes(read_resolved(build), str(build.path / SCENARIO))
    refs = [*(event_ref(n, e) for n, e in enumerate(scenario.events)),
            *(override_ref(p) for p in override_pointers(scenario))]
    found: dict[tuple[str, str], list[FateRow]] = {}
    for record in build.centuries:
        for row in read_century_fates(build, record.year):
            found.setdefault(row.entry.key, []).append(row)
    out: list[EntryFate] = []
    for ref in refs:
        rows = tuple(found.get(ref.key, ()))
        fate, fit = fold_centuries(rows) if rows else (None, None)
        out.append(EntryFate(ref, rows, fate, fit))
    return tuple(out)


def summary(path: Path) -> list[str]:
    """The lines a build prints about its entries' fates; none for a scenario without
    entries."""
    build = read_build(path)
    fated = fates_of(build)
    if not fated:
        return []
    counts = Counter(f.fate for f in fated)
    lines = [
        f"Fates of {len(fated)} entries over {len(build.centuries)} centuries "
        "(fates.jsonl in each century):",
        "  " + ", ".join(f"{_WORDS[fate]} {counts[fate]}" for fate in Fate)
        + f"; outside the built years {counts[None]}",
    ]
    honoured_notes: Counter[str] = Counter()
    for found in fated:
        if found.fate is None:
            continue
        if found.fate is Fate.HONOURED:
            for code in sorted({n.code.value for row in found.rows for n in row.notes}):
                honoured_notes[code] += 1
            continue
        lines.append(f"  {_WORDS[found.fate]:<12} {found.entry.name}: " + first_note(found.rows))
    if honoured_notes:
        lines.append("  notes on honoured entries: " + ", ".join(
            f"{code} {count}" for code, count in sorted(honoured_notes.items())))
    return lines
