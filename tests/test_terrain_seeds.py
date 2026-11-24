"""Portable seed vectors and the named-stage seed policy."""

from typing import cast

import pytest

from map_maker.terrain.domain.seeds import stage_seed, validate_master_seed

RELIEF = "terrain.relief"


# Independently calculated using .NET SHA256, ASCII and big-endian UInt32.
@pytest.mark.parametrize(
    ("master", "stage", "expected"),
    [
        (0, "terrain.relief", 1845932015),
        (0, "test.rainfall", 1509020038),
        (42, "terrain.relief", 2355644248),
        (42, "test.rainfall", 3354607557),
        (20260902, "terrain.relief", 3486507418),
        (20260902, "test.rainfall", 3681552239),
        (4294967295, "terrain.relief", 380401938),
        (4294967295, "test.rainfall", 377551747),
    ],
)
def test_portable_seed_vectors(master: int, stage: str, expected: int) -> None:
    assert stage_seed(master, stage) == expected


def test_unrelated_stage_insertion_and_order_do_not_change_existing_streams() -> None:
    before = {
        name: stage_seed(42, name) for name in (RELIEF, "test.rainfall")
    }
    after = {
        name: stage_seed(42, name)
        for name in ("test.rainfall", "test.new-stage", RELIEF)
    }
    assert before == {name: after[name] for name in before}
    assert before[RELIEF] != before["test.rainfall"]


@pytest.mark.parametrize("seed", [-1, 4294967296, True, 1.5, "42"])
def test_invalid_master_seed_is_rejected_at_domain_boundary(seed: object) -> None:
    with pytest.raises(ValueError, match="Seed must be an integer"):
        validate_master_seed(seed)
    with pytest.raises(ValueError, match="Seed must be an integer"):
        stage_seed(cast("int", seed), RELIEF)


@pytest.mark.parametrize("name", ["", "Terrain.relief", "a\x00b", "a/b", "é", "a" * 129])
def test_invalid_stage_names_are_rejected(name: str) -> None:
    with pytest.raises(ValueError, match="Stage identifier"):
        stage_seed(42, name)
