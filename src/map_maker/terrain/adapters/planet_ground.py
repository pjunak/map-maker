"""Kept grounds of planet builds: the state after erosion and climate (ADR-0188).

A ground is what a planet build spends most of its time on. Kept under its identity, a
later build of the same inputs, settings and pipeline code starts from it and repeats
only what follows: wonders, lakes, ice, the sea floor and the files. The store is a
private cache in Python's own serialization, not a build product: it holds grounds this
installation made, and only the newest few.
"""

import os
import pickle
import tempfile
from pathlib import Path

from map_maker.terrain.pipeline.planet_ground import PlanetGround

KEPT_GROUNDS = 3  # a 3.2M-node ground is about 1.6 GiB
SUFFIX = ".ground"


class GroundStore:
    """Grounds in ``directory``, one file each, named by their identity."""

    def __init__(self, directory: Path) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        self.directory = directory

    def _path(self, key: str) -> Path:
        return self.directory / f"{key}{SUFFIX}"

    def load(self, key: str) -> PlanetGround | None:
        """The ground kept under ``key``; None when there is none.

        Raises ``ValueError`` when the file cannot be read as a ground.
        """
        path = self._path(key)
        if not path.is_file():
            return None
        try:
            with path.open("rb") as stream:
                ground = pickle.load(stream)
        except Exception as error:  # a damaged file fails in many ways
            raise ValueError(f"The kept ground {path.name} cannot be read: {error}") from error
        if not isinstance(ground, PlanetGround):
            raise ValueError(f"The kept ground {path.name} holds something else.")
        os.utime(path)  # the newest by use are the ones kept
        return ground

    def save(self, key: str, ground: PlanetGround) -> None:
        """Keep ``ground`` under ``key`` and drop all but the newest ``KEPT_GROUNDS``."""
        handle, temporary = tempfile.mkstemp(prefix=".ground-", dir=self.directory)
        try:
            with os.fdopen(handle, "wb") as stream:
                pickle.dump(ground, stream, protocol=pickle.HIGHEST_PROTOCOL)
            os.replace(temporary, self._path(key))
        except BaseException:
            Path(temporary).unlink(missing_ok=True)
            raise
        kept = sorted(
            self.directory.glob(f"*{SUFFIX}"), key=lambda path: path.stat().st_mtime, reverse=True
        )
        for old in kept[KEPT_GROUNDS:]:
            old.unlink(missing_ok=True)
