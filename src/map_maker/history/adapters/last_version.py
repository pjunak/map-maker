"""The last version the players of a campaign were given (LW-G3), kept in its folder as
``last.player/``: a player export without its index. The next one reads from it what it must not
take back."""

import json
import re
import shutil
from collections.abc import Mapping
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.adapters.account_pages import account_of, kind_text, page_account
from map_maker.history.adapters.pages import page_path
from map_maker.history.adapters.player_export import (
    ACCOUNTS,
    KNOWN,
    MANIFEST,
    NAMES,
    PAGES,
    PRESENT,
    listed_files,
    read_manifest,
)
from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.journal import Learned, Source
from map_maker.history.domain.knowledge import Level, date_of_json
from map_maker.history.domain.text import words
from map_maker.terrain.adapters.archives import decode_archive

LAST = "last.player"
_ROWS = re.compile(r"centuries/[0-9]+/(entities|events)\.jsonl")


@dataclass(frozen=True, eq=False)
class LastVersion:
    """What the last version told, by opaque identities: ``day``, up to which its homes knew the
    world, the ``levels`` at which they knew things, with the ``kinds`` and ``names`` of those;
    what it had ``kept`` of the versions before it and its accounts of ``stays``; ``told``, the
    things it had accounts of; the node and the size band of the
    ``towns`` on its map; the cells (``known``) and ``areas`` its homes knew."""

    folder: Path
    files: Mapping[str, str]
    day: StandardDate
    levels: Mapping[Identity, Level]
    kinds: Mapping[Identity, str]
    names: Mapping[Identity, str]
    kept: tuple[Learned, ...]
    stays: tuple[Learned, ...]
    told: frozenset[Identity]
    towns: Mapping[Identity, tuple[int, int]]
    known: NDArray[np.uint8]
    areas: NDArray[np.float64]

    def page(self, identity: Identity) -> Learned:
        """What the page of a thing said, as an account of the version's day. A thing without a
        date and a place, such as a people, has none: its kind is told."""
        path = f"{PAGES}/{page_path(identity)}"
        if path not in self.files:
            kind = self.kinds[identity]
            return Learned(identity, kind, self.names.get(identity, words(kind).capitalize()),
                           self.day, Source.VERSION, self.levels[identity], kind_text(kind))
        text = _read(self.folder, self.files, path).decode("utf-8")
        town = self.towns.get(identity)
        return page_account(identity, text, self.day, self.levels[identity],
                            None if town is None else town[1])


def _read(folder: Path, files: Mapping[str, str], name: str) -> bytes:
    try:
        data = (folder / name).read_bytes()
    except OSError:
        data = b""
    if sha256(data).hexdigest() != files.get(name):
        raise ValueError(f"{folder / name} is not the file its {MANIFEST} names. Put the folder of "
                         "a whole version there, or delete it: then the next version starts "
                         "from what the homes know.")
    return data


def _pending(campaign: Path) -> Path:
    return campaign / f"{LAST}.pending"


def read_last(campaign: Path) -> LastVersion | None:
    """The last version of the campaign in a folder; None before the first."""
    folder = campaign / LAST
    if not folder.exists():
        folder = _pending(campaign)  # whole, when it was to take the place of the one before
        if not (folder / MANIFEST).is_file():
            return None
    manifest = cast(dict[str, Any], read_manifest(folder))
    files = {name: str(entry["sha256"]) for name, entry in manifest["files"].items()}
    levels, kinds = dict[Identity, Level](), dict[Identity, str]()
    for name in files:
        if _ROWS.fullmatch(name):
            for line in _read(folder, files, name).splitlines():
                row = json.loads(line)
                identity = Identity.parse(row["id"])
                levels[identity], kinds[identity] = Level.of_word(row["level"]), row["kind"]
    people = manifest["observer"]["people"]
    names = {Identity.parse(row["id"]): str(row["name"])
             for row in map(json.loads, _read(folder, files, NAMES).splitlines())
             if row.get("by") == people and "from" not in row}
    accounts = [account_of(json.loads(line))
                for line in _read(folder, files, ACCOUNTS).splitlines()]
    town = decode_archive(_read(folder, files, PRESENT), PRESENT)["town"]
    known = decode_archive(_read(folder, files, KNOWN), KNOWN)
    area = known["area"]
    areas = np.stack([np.asarray(area[name], dtype=np.float64)
                      for name in ("lon", "lat", "km", "map")], axis=1).reshape(-1, 4)
    return LastVersion(
        folder, files, date_of_json(manifest["observer"]["date"]), levels, kinds, names,
        tuple(account for account in accounts if account.source is Source.VERSION),
        tuple(account for account in accounts if account.source is Source.STAY),
        frozenset(account.id for account in accounts),
        {Identity.parse(str(of)): (int(node), int(band)) for of, node, band in zip(
            town["id"].tolist(), town["node"].tolist(), town["band"].tolist(), strict=True)},
        np.asarray(known["planet"]["known"], dtype=np.uint8),
        areas[np.asarray(area["told"]) == 0])


def keep_last(campaign: Path, version: Path) -> None:
    """Keep the finished ``version`` as the last one of the campaign. Its copy is whole before the
    one before is moved aside and it takes its place, each in one step: a run that is ended in
    between leaves one of them whole, and so does a file of it that another program holds open."""
    folder, pending, aside = campaign / LAST, _pending(campaign), campaign / f"{LAST}.before"
    try:
        if not folder.exists() and (pending / MANIFEST).is_file():
            pending.rename(folder)  # a run was ended before it did
        for rest in (pending, aside):
            if rest.exists():
                shutil.rmtree(rest)
        for path in (*listed_files(version), version / MANIFEST):
            target = pending / path.relative_to(version)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
        if folder.exists():
            folder.rename(aside)
        try:
            pending.rename(folder)
        except OSError:
            if aside.exists():
                aside.rename(folder)
            raise
    except OSError as error:
        shutil.rmtree(pending, ignore_errors=True)
        raise ValueError(
            f"{version} is finished, but the campaign does not count it as given: {folder} could "
            f"not be replaced ({error}). Close what has it open and export again.") from None
    shutil.rmtree(aside, ignore_errors=True)
