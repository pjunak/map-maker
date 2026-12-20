"""A raid's identity is the way it was sent: the century, the raider and the link the
raid crossed between the two kingdoms. It holds neither the order in which the century's
raids were worked out nor the place another raid took (raids@3). Two histories that
stopped before that, and before a storm was a sack of its own (plunder@4), build.

The world is the tests' synthetic one; a century of it sends some hundreds of ways."""

from collections import Counter
from typing import Any, cast

import pytest
from history_ground import synthetic_ground

from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import EventKind, Place
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import raids, step
from map_maker.history.pipeline.world import World

RAIDS = (EventKind.RAID, EventKind.RAID_TURNED_BACK)
type Way = tuple[int, int, tuple[int, int]]  # raider, raided and the link's two nodes


@pytest.fixture(scope="module")
def ground() -> Ground:
    return synthetic_ground()


def _turned(value: Any) -> Any:
    """The ways of a century in the opposite order; anything else as it is."""
    if not isinstance(value, list):
        return value
    ways = cast(list[Any], value)
    return ways[::-1] if ways and hasattr(ways[0], "link") else ways


def century(ground: Ground, made: Scenario, last: int, monkeypatch: pytest.MonkeyPatch,
            backwards: bool) -> tuple[step.Work, dict[Way, tuple[Identity, Place]]]:
    """The century ending in ``last`` and each of its raids by its way; ``backwards``
    works that century's ways out in the opposite order."""
    world = World.of(ground, made)
    previous = Snapshot.empty(0)
    for year in range(100, last, 100):
        previous = step.century(previous, world, made, year).snapshot
    march: Any = raids._march  # pyright: ignore[reportPrivateUsage]
    rows: Any = raids._rows  # pyright: ignore[reportPrivateUsage]
    sent: dict[Way, tuple[Identity, Place]] = {}

    def turned(*args: Any, **more: Any) -> Any:
        ways = [_turned(a) for a in args]
        assert sum(a is not b for a, b in zip(ways, args, strict=True)) == 1
        return march(*ways, **more)

    def noted(year: int, realm: Any, raid: raids.Raid, link: tuple[int, int], *args: Any
              ) -> tuple[Any, Any]:
        event, draft = rows(year, realm, raid, link, *args)
        assert (raid.by, raid.on, link) not in sent
        sent[raid.by, raid.on, link] = event.id, event.where
        return event, draft

    if backwards:
        monkeypatch.setattr(raids, "_march", turned)
    monkeypatch.setattr(raids, "_rows", noted)
    work = step.century(previous, world, made, last)
    monkeypatch.undo()
    return work, sent


def test_the_order_of_the_ways_changes_no_raid_identity(
        ground: Ground, monkeypatch: pytest.MonkeyPatch) -> None:
    made = Scenario("synthetic")
    work, plain = century(ground, made, 300, monkeypatch, backwards=False)
    _, turned = century(ground, made, 300, monkeypatch, backwards=True)
    both = plain.keys() & turned.keys()
    assert len(both) >= 100  # a raid may go or not by the order; most go in both
    assert max(Counter(by for by, _, _ in both).values()) > 1  # one raider, several ways
    assert {way: turned[way] for way in both} == {way: plain[way] for way in both}
    events = [e.id for e in work.raided.events if e.kind in RAIDS]
    assert len(events) == len(set(events)) == len(plain)


@pytest.mark.parametrize("seed", (1, 9))
def test_a_history_that_once_stopped_builds(ground: Ground, seed: int) -> None:
    # Seed 1 stopped before 1500: two raids of one kingdom on two others entered through
    # the same cells, and the second found no free place for its event. Seed 9 stopped in
    # the century to 1500: a conqueror stormed a town another war had sacked, the two wars
    # shared the sack, and each waited for the other (plunder@4).
    made = Scenario("synthetic", seed=seed)
    world = World.of(ground, made)
    previous = Snapshot.empty(0)
    raided = 0
    for year in range(100, 1501, 100):
        work = step.century(previous, world, made, year)
        events = [e.id for e in work.raided.events if e.kind in RAIDS]
        assert len(events) == len(set(events))
        raided += len(events)
        previous = work.snapshot
    assert raided > 1000
