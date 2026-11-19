"""Sample names of a scenario's sound sets, to judge them by eye (ADR-0165)."""

from dataclasses import dataclass
from pathlib import Path

from map_maker.history.adapters.scenario_files import read_scenario
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import EntityKind
from map_maker.history.pipeline.names import STAGE, sample
from map_maker.terrain.domain.seeds import stage_seed

MAX_SAMPLE = 1000
SAMPLED = (("towns", EntityKind.TOWN), ("kingdoms", EntityKind.KINGDOM),
           ("houses", EntityKind.HOUSE), ("persons", EntityKind.PERSON))


@dataclass(frozen=True)
class Samples:
    """Names drawn with one sound set, per kind; ``people`` is None for a set no people
    of the scenario names."""

    people: Identity | None
    sounds: Identity
    names: tuple[tuple[str, tuple[str, ...]], ...]


def name_samples(scenario_file: Path, count: int) -> tuple[Samples, ...]:
    """``count`` names per kind for every people of the scenario, then for every sound set
    no people names."""
    if not 1 <= count <= MAX_SAMPLE:
        raise ValueError(f"A sample is 1 to {MAX_SAMPLE} names, not {count}.")
    scenario = read_scenario(scenario_file)
    seed = stage_seed(scenario.seed, STAGE)
    sets = {sounds.id: sounds for sounds in scenario.sounds}
    peoples = [(people.id, people.sounds) for race in scenario.races for people in race.peoples]
    used = {sounds for _, sounds in peoples}
    chosen = [*peoples, *((None, sounds) for sounds in sets if sounds not in used)]
    samples: list[Samples] = []
    for people, sounds in chosen:
        if sounds is None:
            raise ValueError(f"{people} has no sound set.")
        names = tuple((label, sample(sets[sounds], kind, count, seed)) for label, kind in SAMPLED)
        samples.append(Samples(people, sounds, names))
    return tuple(samples)
