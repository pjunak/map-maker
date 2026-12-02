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


# The sources that can run while a planet, a context or a regional map is made: the
# four layers, and the viewport type that three renderers still take from the desktop
# app. The app, the command line and the generated history are left out, so an edit
# there changes no terrain build (ADR-0187). Folders end in a slash.
TERRAIN_SOURCES = (
    "__init__.py",
    "terrain/__init__.py",
    "terrain/domain/",
    "terrain/pipeline/",
    "terrain/adapters/",
    "terrain/application/",
    "terrain/viewport.py",
)


# The sources that can run while a planet's ground is made (erosion and climate): the
# pipeline and the domain types it works on. Adapters and the application layer only
# hand it parsed inputs, which the ground's identity hashes in their canonical form.
GROUND_SOURCES = ("__init__.py", "terrain/__init__.py", "terrain/domain/", "terrain/pipeline/")


def source_sha256(package: Path, sources: tuple[str, ...]) -> str:
    """One hash of the Python files of ``package`` that lie under ``sources``."""
    hashes = {
        name: file_sha256(path)
        for path in sorted(package.rglob("*.py"))
        if (name := path.relative_to(package).as_posix()).startswith(sources)
    }
    return sha256(canonical_json(hashes)).hexdigest()


def runtime_identity(sources: tuple[str, ...] = TERRAIN_SOURCES) -> dict[str, object]:
    """Fingerprint the installed ``sources``, including editable changes, without Git."""
    gdal, proj = rasterio_native_versions()
    return {
        "map_maker_version": map_maker.__version__,
        "package_source_sha256": source_sha256(Path(map_maker.__file__).parent, sources),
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
