"""What the game master changes in the forecast of a campaign (ADR-0173, LW-G0): an event is
shifted to another day, cancelled, or put back where the build has it.

A change is a line of the campaign (``forecast.Lines``), and each function here gives the
lines after it, or says in a sentence why it cannot be made. What has begun is never
changed, neither by itself nor with something else: where a change would move or take out
an event at or before the present, or bring one back there, that event gets a line of its
own that keeps it as it was.

A line is **idle** when no event would stand on another day without it: one that held the
past before a change that has been taken back, a day the present had passed before it was
set back by hand, an event moved there and back, or cancelled before what it goes with. A
change begins and ends without idle lines. Only what ``advance`` has written of the time
since the campaign began stays.
"""

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.text import short_date
from map_maker.history.pipeline.forecast import Forecast, Lines


class Edits:
    """The changes that can be made to a forecast by a campaign that began on a day, is at
    ``present`` and plays on a build that ends with the day ``last``. ``lines`` are those it
    holds."""

    def __init__(self, forecast: Forecast, lines: Lines, *, began: StandardDate,
                 present: StandardDate, last: StandardDate) -> None:
        self._forecast = forecast
        self._began = began
        self._present = present
        self._last = last
        self._lines = self._without_idle(lines)
        self._stand = forecast.changes(self._lines)

    def start(self, event: Identity) -> StandardDate:
        """The day an event of the forecast begins on, or a cancelled one would."""
        if event not in self._forecast.events:
            raise ValueError(f"{event} is no event of the build from the campaign's century on.")
        start = self._forecast.start(event, self._stand)
        if start is None:
            first = self._forecast.left_out(self._lines)[event]
            if first != event:
                raise ValueError(f"{event} is out because {first} is cancelled; restore that "
                                 "first.")
            start = self._forecast.starts(_without(self._lines, event))[event]
        elif start <= self._present:
            raise ValueError(f"{event} began on {short_date(start)}; what has begun is no longer "
                             "forecast.")
        return start

    def shifted(self, event: Identity, to: StandardDate) -> Lines:
        """The lines with an event on a day, also one that was cancelled."""
        return self._checked(event, {**self._lines, event: to})

    def cancelled(self, event: Identity) -> Lines:
        return self._checked(event, {**self._lines, event: None})

    def restored(self, event: Identity) -> Lines:
        self.start(event)
        if event not in self._lines:
            raise ValueError(f"{event} has not been shifted or cancelled.")
        lines = _without(self._lines, event)
        start = self._forecast.start(event, self._forecast.changes(lines))
        if start is not None and start <= self._present:
            raise ValueError(f"{event} would begin on {short_date(start)}, which has passed; give "
                             "it a new day with --shift.")
        return self._checked(event, lines)

    def _without_idle(self, lines: Lines) -> Lines:
        stand = self._forecast.changes(lines)
        for event, start in sorted(lines.items(), key=lambda line: str(line[0])):
            if start is not None and event in self._forecast.built \
                    and self._began < start <= self._present:
                continue
            if self._forecast.changes(rest := _without(lines, event)) == stand:
                lines = rest
        return lines

    def _checked(self, event: Identity, lines: Lines) -> Lines:
        """The lines after a change to ``event``, with what they need to leave the past as it
        was; refused for an event that is not to come and when something would begin outside
        the time to come."""
        self.start(event)
        while True:
            after = self._forecast.changes(lines)
            held: dict[Identity, StandardDate | None] = {}
            for other in sorted({*self._stand, *after}, key=str):
                was = self._forecast.start(other, self._stand)
                now = self._forecast.start(other, after)
                if was is not None and was <= self._present:
                    if now != was:
                        held[other] = was
                elif now is None or self._present < now <= self._last:
                    continue
                elif was is None and now <= self._present and other != event:
                    held[other] = None
                else:
                    what = other if other == event else f"{other} goes with it and"
                    raise ValueError(f"{what} would begin on {short_date(now)}; what is to come "
                                     f"begins after {short_date(self._present)} and ends with "
                                     f"{short_date(self._last)}.")
            if not held:
                return self._without_idle(lines)
            lines = {**lines, **held}


def _without(lines: Lines, event: Identity) -> Lines:
    return {other: start for other, start in lines.items() if other != event}
