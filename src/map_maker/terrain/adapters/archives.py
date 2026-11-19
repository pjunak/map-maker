"""Archives of tables: equal tables give equal bytes.

An archive is a zip whose members are ``<table>.<column>.npy``, sorted, stored with a
fixed date and attributes, so equal tables give equal bytes under one zlib. Columns of
one table share their first axis (one row per item); arrays are never pickled.
"""

import io
import re
import zipfile
from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

type Columns = Mapping[str, NDArray[Any]]

ZIP_DATE = (1980, 1, 1, 0, 0, 0)  # the earliest date a zip can hold
ZIP_LEVEL = 6
_ZIP_ATTRIBUTES = 0o100644 << 16  # a regular file, readable by all
_NAME = re.compile(r"[a-z][a-z0-9_]*", re.ASCII)
_MEMBER = re.compile(r"([a-z][a-z0-9_]*)\.([a-z][a-z0-9_]*)\.npy", re.ASCII)


class ArchiveError(ValueError):
    """Bytes that are not an archive of tables."""


def check_name(what: str, name: str) -> str:
    if _NAME.fullmatch(name) is None:
        raise ValueError(f"{what} {name!r} must be lower-case letters, digits and underscores.")
    return name


def _check_rows(table: str, columns: Columns) -> None:
    lengths = {name: len(value) for name, value in columns.items()}
    if len(set(lengths.values())) > 1:
        listed = ", ".join(f"{name} {length}" for name, length in sorted(lengths.items()))
        raise ValueError(f"Columns of one table must have the same rows: {listed} ({table}).")


def encode_archive(tables: Mapping[str, Columns]) -> bytes:
    """The bytes of a zip of every column, sorted by table and column, at a fixed date."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=ZIP_LEVEL) as archive:
        for table_name in sorted(tables):
            columns = tables[check_name("Table", table_name)]
            _check_rows(table_name, columns)
            for column_name, array in sorted(columns.items()):
                check_name("Column", column_name)
                member = io.BytesIO()
                np.lib.format.write_array(member, array, version=(1, 0), allow_pickle=False)
                info = zipfile.ZipInfo(f"{table_name}.{column_name}.npy", date_time=ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = _ZIP_ATTRIBUTES
                archive.writestr(info, member.getvalue(), compresslevel=ZIP_LEVEL)
    return buffer.getvalue()


def decode_archive(data: bytes, source: str) -> dict[str, dict[str, NDArray[Any]]]:
    """The tables of an archive written by ``encode_archive``: columns by table."""
    columns: dict[str, dict[str, NDArray[Any]]] = {}
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            names = archive.namelist()
            if names != sorted(names) or len(set(names)) != len(names):
                raise ArchiveError(f"{source}: columns are not in sorted order.")
            for name in names:
                match = _MEMBER.fullmatch(name)
                if match is None:
                    raise ArchiveError(f"{source}: {name!r} is not a column of a table.")
                with archive.open(name) as stream:
                    array: NDArray[Any] = np.lib.format.read_array(stream, allow_pickle=False)
                columns.setdefault(match[1], {})[match[2]] = array
    except (zipfile.BadZipFile, OSError, ValueError, EOFError) as error:
        if isinstance(error, ArchiveError):
            raise
        raise ArchiveError(f"{source}: not an archive of tables ({error}).") from None
    for table, table_columns in columns.items():
        try:
            _check_rows(table, table_columns)
        except ValueError as error:
            raise ArchiveError(f"{source}: {error}") from None
    return columns
