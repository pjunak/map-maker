"""What a build did with each drawn structure, as report lines (ADR-0183, ADR-0184).

A build records one entry per drawn river and lake in ``metrics.structures``; the
command line prints these lines and the app's Generate step shows them.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import cast

# Each kind's key in ``metrics.structures`` and its noun in the lines, in report order.
KINDS: tuple[tuple[str, str], ...] = (("rivers", "river"), ("lakes", "lake"))


@dataclass(frozen=True, slots=True)
class ReportLine:
    """One drawn structure in a build's report: the line printed, and a warning if any."""

    kind: str  # "rivers" or "lakes"
    name: str
    message: str
    warning: str | None


def structure_warning(noun: str, entry: Mapping[str, object]) -> str:
    """The build's warning for a drawn structure it did not honour."""
    return (
        f"WARNING: drawn {noun} {entry['name']} is not honoured: "
        f"{entry['not_honoured_because']}."
    )


def structure_report(metrics: Mapping[str, object]) -> tuple[ReportLine, ...]:
    """The report lines a build recorded, rivers then lakes; () without drawn structures."""
    structures = metrics.get("structures")
    if not isinstance(structures, dict):
        return ()
    lines: list[ReportLine] = []
    for kind, noun in KINDS:
        entries = cast(dict[str, object], structures).get(kind)
        if not isinstance(entries, list):
            continue
        for item in cast(list[object], entries):
            if not isinstance(item, dict):
                raise ValueError(f"A build's {noun} report entry must be an object.")
            entry = cast(dict[str, object], item)
            lines.append(ReportLine(
                kind, str(entry["name"]), str(entry["message"]),
                None if entry["honoured"] else structure_warning(noun, entry),
            ))
    return tuple(lines)
