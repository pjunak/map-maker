"""An object written once is read by several processes as views of one file."""

import gc
import pickle
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.terrain.adapters.shared_pickle import read_shared, write_shared


@dataclass(frozen=True)
class _Job:
    name: str
    heights: NDArray[np.float64]
    links: NDArray[np.int64]
    columns: NDArray[np.float64]  # Fortran order
    every_other: NDArray[np.float64]  # not contiguous
    parts: tuple[NDArray[np.float64], NDArray[np.bool_]]


def _job() -> _Job:
    rng = np.random.default_rng(7)
    return _Job(
        "tiles", rng.normal(size=(500, 3)), np.arange(9, dtype=np.int64),
        np.asfortranarray(rng.normal(size=(6, 4))), rng.normal(size=(40, 2))[::2],
        (np.zeros(0), np.array([True, False, True])),
    )


def _fields(job: _Job) -> list[NDArray[np.generic]]:
    return [job.heights, job.links, job.columns, job.every_other, *job.parts]


def test_a_shared_object_reads_back_equal_with_its_arrays_on_the_file(tmp_path: Path) -> None:
    job = _job()
    write_shared(job, tmp_path / "job.shared")
    back = read_shared(tmp_path / "job.shared")
    assert isinstance(back, _Job) and back.name == "tiles"
    for wrote, read in zip(_fields(job), _fields(back), strict=True):
        assert np.array_equal(wrote, read)
        assert wrote.dtype == read.dtype and wrote.shape == read.shape
        assert wrote.flags.f_contiguous == read.flags.f_contiguous
        assert read.flags.aligned
    # Contiguous arrays are views of the file, which no reader can change.
    for read in (back.heights, back.links, back.columns):
        assert not read.flags.owndata and not read.flags.writeable
    with pytest.raises(ValueError, match="read-only"):
        back.heights[0, 0] = 1.0
    # The arrays are not in the pickle itself: the file holds them once, in place.
    assert len(pickle.dumps(job)) > 12_000
    with open(tmp_path / "job.shared", "rb") as stream:
        raw = stream.read()
    assert raw.count(job.heights.tobytes()) == 1
    del back, read
    gc.collect()


def test_a_file_that_is_not_a_shared_object_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "other.pickle"
    path.write_bytes(pickle.dumps(_job()))
    with pytest.raises(ValueError, match="Not a shared object file"):
        read_shared(path)


def _total(path: str) -> tuple[float, bool]:
    job = read_shared(Path(path))
    assert isinstance(job, _Job)
    return float(job.heights.sum()), bool(job.heights.flags.writeable)


def test_other_processes_read_the_same_object(tmp_path: Path) -> None:
    job = _job()
    path = tmp_path / "job.shared"
    write_shared(job, path)
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(_total, [str(path)] * 2))
    assert results == [(float(job.heights.sum()), False)] * 2
    path.unlink()  # no process holds the file once the readers have ended
