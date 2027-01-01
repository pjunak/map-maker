"""What a build did with each drawn structure, as report lines (ADR-0183 to ADR-0185).

A build records one entry per drawn river, lake and range in ``metrics.structures``; the
command line prints these lines and the app's Generate step shows them.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import cast

# Each kind's key in ``metrics.structures`` and its noun in the lines, in report order.
KINDS: tuple[tuple[str, str], ...] = (
    ("rivers", "river"), ("lakes", "lake"), ("ranges", "range"),
)
MOST_LISTED = 24  # of one kind: the coast step alone can draw hundreds of rivers


@dataclass(frozen=True, slots=True)
class ReportLine:
    """One drawn structure in a build's report: the line printed, and a warning if any."""

    kind: str  # "rivers", "lakes" or "ranges"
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
    """The report lines a build recorded, rivers, lakes then ranges; () without any."""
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


def report_messages(lines: Sequence[ReportLine]) -> tuple[str, ...]:
    """What to print of a report besides its warnings: each structure's line, or for a kind
    with more than ``MOST_LISTED`` how many were honoured."""
    out: list[str] = []
    for kind, _ in KINDS:
        own = [line for line in lines if line.kind == kind]
        if len(own) <= MOST_LISTED:
            out.extend(line.message for line in own)
        else:
            honoured = sum(line.warning is None for line in own)
            out.append(
                f"{honoured} of {len(own)} drawn {kind} are honoured; the build's "
                "manifest.json describes each."
            )
    return tuple(out)
