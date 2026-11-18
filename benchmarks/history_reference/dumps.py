"""Arrays the research prototype writes at the boundaries between a century's stages.

A history folder of the prototype holds one ``dump-YYYY`` folder per dumped century.
In it every boundary is one ``NN-name.npz`` archive of named arrays, in the order the
prototype reached them, and ``settings.json`` holds the settings of the run.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

Arrays = dict[str, NDArray[Any]]


def _name(archive: Path) -> str:
    """The boundary of an archive ``NN-name.npz``."""
    return archive.stem.split("-", 1)[1]


@dataclass(frozen=True)
class Dump:
    """One dumped century of a prototype history."""

    folder: Path

    @property
    def year(self) -> int:
        return int(self.folder.name.removeprefix("dump-"))

    def boundaries(self) -> tuple[str, ...]:
        """Boundary names in the order the prototype reached them."""
        return tuple(_name(path) for path in sorted(self.folder.glob("*.npz")))

    def boundary(self, name: str) -> Arrays:
        """The arrays of one boundary."""
        matches = [path for path in sorted(self.folder.glob("*.npz")) if _name(path) == name]
        if not matches and name == "start":
            # Written once a run, into the folder of the first dumped century.
            matches = sorted(self.folder.parent.glob("dump-*/*-start.npz"))[:1]
        if len(matches) != 1:
            raise FileNotFoundError(f"{self.folder} has {len(matches)} archives of {name!r}")
        with np.load(matches[0], allow_pickle=False) as archive:
            return {key: archive[key] for key in archive.files}

    def settings(self) -> dict[str, str]:
        """The settings the prototype ran with, by name."""
        text = (self.folder / "settings.json").read_text(encoding="utf-8")
        loaded: dict[str, Any] = json.loads(text)
        return {str(key): str(value) for key, value in loaded.items()}


def open_dump(history: Path, year: int) -> Dump:
    """The dump of one century of the prototype history in ``history``."""
    folder = history / f"dump-{year:04d}"
    if not folder.is_dir():
        raise FileNotFoundError(f"no dump of the year {year} in {history}")
    return Dump(folder)
