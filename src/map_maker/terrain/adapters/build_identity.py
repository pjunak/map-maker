# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false, reportMissingTypeStubs=false
"""Canonical JSON, file hashes and the runtime fingerprint shared by build products."""

import json
import platform
import sys
from hashlib import file_digest, sha256
from importlib.metadata import version
from pathlib import Path
from typing import cast

import rasterio
import shapely

import map_maker


def rasterio_native_versions() -> tuple[str, str]:
    return cast("str", rasterio.__gdal_version__), rasterio.__proj_version__


def file_sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def canonical_json(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def runtime_identity() -> dict[str, object]:
    """Fingerprint installed source, including editable changes, without Git."""
    package = Path(map_maker.__file__).parent
    sources = {
        path.relative_to(package).as_posix(): file_sha256(path)
        for path in sorted(package.rglob("*.py"))
    }
    gdal, proj = rasterio_native_versions()
    return {
        "map_maker_version": map_maker.__version__,
        "package_source_sha256": sha256(canonical_json(sources)).hexdigest(),
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "byteorder": sys.byteorder,
        "dependencies": {
            name: version(name)
            for name in ("numpy", "scipy", "Pillow", "shapely", "svgelements", "rasterio", "affine")
        },
        "geos": shapely.geos_version_string,
        "gdal": gdal,
        "proj": proj,
    }
