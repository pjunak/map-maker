"""Arrays the research prototype writes at the boundaries between a century's stages.

A history folder of the prototype holds one ``dump-YYYY`` folder per dumped century.
In it every boundary is one ``NN-name.npz`` archive of named arrays, in the order the
prototype reached them, with lists that are not arrays in ``NN-name.json`` beside it,
and ``settings.json`` holds the settings of the run.
"""

import json
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

Arrays = Mapping[str, NDArray[Any]]


def _name(archive: Path) -> str:
    """The boundary of an archive ``NN-name.npz``."""
    return archive.stem.split("-", 1)[1]


class Boundary(Mapping[str, NDArray[Any]]):
    """The arrays of one boundary, each read when it is first asked for, and its lists.

    A boundary such as ``start`` holds gigabytes; a stage reads a few of its arrays.
    """

    def __init__(self, path: Path) -> None:
        self._path = path
        with np.load(path, allow_pickle=False) as archive:
            self._keys = tuple(archive.files)
        self._read: dict[str, NDArray[Any]] = {}

    def __getitem__(self, key: str) -> NDArray[Any]:
        if key not in self._read:
            if key not in self._keys:
                raise KeyError(key)
            with np.load(self._path, allow_pickle=False) as archive:
                self._read[key] = archive[key]
        return self._read[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self._keys)

    def __len__(self) -> int:
        return len(self._keys)

    def lists(self) -> dict[str, Any]:
        """What the boundary holds that is not an array (wars, marches, houses), by name."""
        path = self._path.with_suffix(".json")
        if not path.is_file():
            return {}
        loaded: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        return loaded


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

    def _archive(self, name: str) -> Path:
        matches = [path for path in sorted(self.folder.glob("*.npz")) if _name(path) == name]
        if not matches and name == "start":
            # Written once a run, into the folder of the first dumped century.
            matches = sorted(self.folder.parent.glob("dump-*/*-start.npz"))[:1]
        if len(matches) != 1:
            raise FileNotFoundError(f"{self.folder} has {len(matches)} archives of {name!r}")
        return matches[0]

    def boundary(self, name: str) -> Boundary:
        """One boundary: its arrays, read as they are asked for, and its lists."""
        return Boundary(self._archive(name))

    def lists(self, name: str) -> dict[str, Any]:
        """What a boundary holds that is not an array, by name."""
        return self.boundary(name).lists()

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
