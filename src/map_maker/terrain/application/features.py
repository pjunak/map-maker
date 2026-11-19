"""Find the natural features of a planet build (LW-I6, ``map-maker world features``).

The features are written to ``<build>.features/`` beside the planet build. A complete
folder for the same planet and algorithm is reused; one for another, or one a failed
run left without a manifest, is refused, never overwritten.
"""

from dataclasses import dataclass
from pathlib import Path

from map_maker.terrain.adapters.planet_features import (
    features_folder,
    planet_identity,
    read_feature_inputs,
    read_features,
    write_features,
)
from map_maker.terrain.domain.features import ALGORITHM, PlanetFeatures
from map_maker.terrain.pipeline.planet_features import find_features


@dataclass(frozen=True)
class FeaturesResult:
    folder: Path
    features: PlanetFeatures
    reused: bool  # an existing complete folder for this planet


def planet_features(planet: Path, output: Path | None = None) -> FeaturesResult:
    """The features of the planet build at ``planet`` (its folder or manifest), found
    and written to ``output`` (default: beside the build) unless already there."""
    folder, manifest = planet_identity(planet)
    planet_sha256 = str(manifest["build_sha256"])
    target = output if output is not None else features_folder(folder)
    if target.exists():
        found, features = read_features(target)
        if found["planet_sha256"] != planet_sha256 or found["algorithm"] != ALGORITHM:
            raise ValueError(
                f"{target} holds features of another planet build or algorithm; remove it."
            )
        return FeaturesResult(target, features, reused=True)
    features = find_features(*read_feature_inputs(folder, manifest))
    write_features(target, planet_sha256, features)
    return FeaturesResult(target, features, reused=False)
