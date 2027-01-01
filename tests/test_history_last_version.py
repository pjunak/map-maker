"""What a campaign's players' versions do not take back (LW-G3, ``last.player/``): of whatever the
version before told and the homes tell no more, the next has the old page with its day. On the
written history of ``test_history_accounts.py``."""

import contextlib
import json
import re
import shutil
from collections.abc import Callable, Iterable
from itertools import pairwise, product
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from test_history_accounts import _world  # pyright: ignore[reportPrivateUsage]
from test_history_campaign_readers import (
    Built,
    _mapped,  # pyright: ignore[reportPrivateUsage]
    _shown,  # pyright: ignore[reportPrivateUsage]
    of_the_homes,
    run,
)
from test_history_journal import said, write
from test_history_learned import (
    _bytes,  # pyright: ignore[reportPrivateUsage]
    _rows,  # pyright: ignore[reportPrivateUsage]
)

from map_maker.history.adapters.last_version import keep_last, read_last
from map_maker.history.adapters.overlays import PlayerOverlays
from map_maker.history.application.knowledge import Exported, export_campaign
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import Level
from map_maker.terrain.adapters.map_overlays import Points


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Built:
    return Built(_mapped(_world()), tmp_path_factory.mktemp("last"))


def _export(built: Built, folder: Path, output: Path, **more: Any) -> Exported:
    return export_campaign(folder, output, planet=built.world.planet, **more)


def _change(folder: Path, **values: object) -> None:
    """Change what ``campaign.json`` says, as its owner can by hand."""
    path = folder / "campaign.json"
    path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), **values}),
                    encoding="utf-8")


def _levels(output: Path) -> dict[str, Level]:
    """The level at which the homes know each thing."""
    return {row["id"]: Level.of_word(row["level"])
            for path in output.glob("centuries/*/*.jsonl") if path.name != "facts.jsonl"
            for row in map(json.loads, path.read_text(encoding="utf-8").splitlines())}


def _own(output: Path, identity: str) -> str:
    """The page of a thing without its title and what was laid beside it, as an account has it."""
    kind, key = identity.split("-", 1)
    page = (output / "pages" / kind / f"{key}.md").read_text(encoding="utf-8")
    page = page.split("\n# ", 1)[1].split("\n\n", 1)[1]
    return re.sub("^## (.+)$", r"**\1**", page.split("\n## What you have learned\n")[0],
                  flags=re.MULTILINE)


def _words(text: str) -> str:
    return re.sub(r"\[((?:\\.|[^\]\\])*)\]\([^)]*\)", r"\1", text)


def _nothing_gone(before: Iterable[tuple[Path, int]], now: Path) -> int:
    """Whether everything the versions of some years told is in a later one; how many things it
    holds by their old pages."""
    levels, old = _levels(now), dict[tuple[str, int], list[dict[str, Any]]]()
    for row in _rows(now):
        if row["source"] == "version":
            old.setdefault((row["id"], row["day"]["year"]), []).append(row)
    for output, year in before:
        for identity, level in _levels(output).items():
            if levels.get(identity, Level.UNKNOWN) < level:
                assert any(_words(row["text"]) == _words(_own(output, identity))
                           and row["level"] == level.word for row in old[identity, year])
    for identity, _ in old:
        assert "\n### 1" in (now / "pages" / f"{identity.replace('-', '/', 1)}.md").read_text(
            encoding="utf-8")
    return len(old)


def test_nothing_is_taken_back(built: Built, tmp_path: Path) -> None:
    """Fifty years pass, the party moves its home to an island, then to the other kingdom."""
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    first, second, third = (tmp_path / f"{n}.player" for n in range(3))
    assert _export(built, folder, first).kept == 0
    _change(folder, home=[ids["i1"]])
    run("campaign", "advance", folder, "150/1")
    kept = _export(built, folder, second).kept
    assert kept == _nothing_gone([(first, 132)], second) > 5
    _change(folder, home=[ids["f2"]])
    run("campaign", "advance", folder, "182/1")
    _export(built, folder, third)
    assert _nothing_gone([(first, 132), (second, 150)], third) > 5
    # What the homes know is what it would be without the versions before, but for their land.
    shutil.rmtree(folder / "last.player")
    _export(built, folder, tmp_path / "new.player")
    a, b = (of_the_homes(output) for output in (third, tmp_path / "new.player"))
    land = "map/known.npz:planet.known"
    assert a.pop(land) != b.pop(land) and a == b
    cells = [np.load(output / "map/known.npz")["planet.known"] for output in (first, second, third)]
    assert all((later >= earlier).all() for earlier, later in pairwise(cells))
    # The towns once known are still on the map, and every link leads somewhere.
    towns: list[set[str]] = []
    for output, year in ((first, 132), (second, 150), (third, 182)):
        layer = PlayerOverlays(output, _shown(built.world)).overlays(year).layers["towns"]
        assert isinstance(layer, Points)
        towns.append({identity for identity in layer.ids if identity})
    assert towns[0] < towns[2] and towns[1] <= towns[2]
    for page in (third / "pages").rglob("*.md"):
        for path in re.findall(r"\]\(([^)\s]+?\.md)\)", page.read_text(encoding="utf-8")):
            assert (page.parent / path).is_file(), (page, path)
    before = (third / "pages/before.md").read_text(encoding="utf-8")
    journal = (third / "pages/journal.md").read_text(encoding="utf-8")
    assert "# What you knew before\n" in before and "](before.md) you knew more" in journal
    assert before.count("\n- [") == len({row["id"] for row in _rows(third)
                                         if row["source"] == "version"})


def test_what_the_homes_know_as_well_again_goes(built: Built, tmp_path: Path) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    first = tmp_path / "0.player"
    _export(built, folder, first)
    _change(folder, home=[ids["i1"]])
    assert _export(built, folder, tmp_path / "1.player").kept > 5
    _change(folder, home=[ids["h"], ids["i1"]])
    found = _export(built, folder, tmp_path / "2.player")
    levels = _levels(tmp_path / "2.player")
    assert all(levels[identity] >= level for identity, level in _levels(first).items())
    assert found.kept == 0 and not (tmp_path / "2.player/pages/before.md").exists()


def test_everything_a_version_holds_can_be_kept(built: Built, tmp_path: Path) -> None:
    """Also a people and its race, which have no page, and an event known by a rumour."""
    folder = built.begin(tmp_path / "c", "150/1")
    _export(built, folder, tmp_path / "0.player")
    last = read_last(folder)
    assert last is not None and last.levels.keys() == set(map(Identity.parse, _levels(
        tmp_path / "0.player")))
    accounts = {identity: last.page(identity) for identity in last.levels}
    assert all(told.name and told.text.endswith("\n") for told in accounts.values())
    people = [told for told in accounts.values() if told.id.kind == "people"]
    assert people and {(told.kind, told.text) for told in people} == {("people", "A people.\n")}
    names = PlayerOverlays(tmp_path / "0.player", _shown(built.world)).names
    assert all(told.name == names[str(told.id)] for told in people)


def test_exports_and_previews_give_the_same_again(built: Built, tmp_path: Path) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    _export(built, folder, tmp_path / "0.player")
    _change(folder, home=[ids["i1"]])
    write(folder, 'day = "132/90"\nabout = "Mill"')
    run("campaign", "advance", folder, "132/99")
    (folder / "shown.jsonl").unlink()
    whole = _bytes(folder)
    shown = _export(built, folder, tmp_path / "a.player", preview=True)
    assert _bytes(folder) == whole and shown.kept > 5
    for name in ("b", "c"):
        assert _export(built, folder, tmp_path / f"{name}.player").kept == shown.kept
    a, b, c = (_bytes(tmp_path / f"{name}.player") for name in "abc")
    assert a == b == c
    a.pop("index.sqlite")
    assert _bytes(folder / "last.player") == a


def test_a_version_of_a_day_put_back_does_not_count(built: Built, tmp_path: Path) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    _export(built, folder, tmp_path / "0.player")
    _change(folder, home=[ids["i1"]])
    run("campaign", "advance", folder, "132/90")
    _export(built, folder, tmp_path / "1.player")
    kept = _rows(tmp_path / "1.player")
    _change(folder, home=[ids["h"]])
    run("campaign", "advance", folder, "132/110")
    _export(built, folder, tmp_path / "2.player")
    assert _rows(tmp_path / "2.player") != kept
    _change(folder, home=[ids["i1"]])
    run("campaign", "advance", folder, "132/111")
    _export(built, folder, tmp_path / "3.player")
    days = {row["day"]["day"] for row in _rows(tmp_path / "3.player") if row["source"] == "version"}
    assert days == {110}
    _change(folder, present={"year": 132, "day": 100, "precision": "day"})
    _export(built, folder, tmp_path / "4.player")
    assert not [row for row in _rows(tmp_path / "4.player") if row["source"] == "version"]
    # What a version of a later day had kept from a day before the present is still there.
    shutil.rmtree(folder / "last.player")
    shutil.copytree(tmp_path / "1.player", folder / "last.player")
    _change(folder, present={"year": 132, "day": 85, "precision": "day"})
    _export(built, folder, tmp_path / "5.player")
    old = [row for row in _rows(tmp_path / "5.player") if row["source"] == "version"]
    assert old and old == [row for row in kept if row["source"] == "version"]


def test_the_command_says_what_is_new(built: Built, tmp_path: Path,
                                      capsys: pytest.CaptureFixture[str]) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/96", place="i1"), built.ids

    def export(name: str, *more: str) -> list[str]:
        return said(capsys, "campaign", "export", folder, "--output", tmp_path / name, *more)[1:]

    assert export("0.player") == ["It holds 1 account of 1 thing the party was told of or saw."]
    write(folder, 'day = "132/97"\nabout = "Mill"')
    run("campaign", "advance", folder, "132/104")
    here = "It holds 2 accounts of 2 things the party was told of or saw."
    preview = export("1.player", "--preview")
    assert preview[0] == here and preview[1].startswith("New to the players since 132, day 96: ")
    assert ": 1 town, " in preview[1] and preview[2].startswith("The greatest of it: ")
    assert export("2.player") == preview
    assert export("3.player") == [here, "New to the players since 132, day 104: nothing."]
    _change(folder, home=[ids["h"]])
    assert export("4.player")[1].startswith("Of ")


def test_what_was_told_of_a_stay_that_is_put_right(built: Built, tmp_path: Path) -> None:
    """The party was not where the version said, or left it earlier."""
    ids = built.ids
    for name, (move, back) in {"elsewhere": ((), ("n1",)),
                               "earlier": (("132/110",), ("h", "--left", "132/95"))}.items():
        folder = built.begin(tmp_path / name, "132/81", place="i1")
        run("campaign", "advance", folder, "132/90")
        run("campaign", "place", folder, ids["n2"])
        if name == "earlier":
            run("campaign", "advance", folder, "132/101")
        first, second, third = (tmp_path / f"{name}{n}.player" for n in range(3))
        _export(built, folder, first)
        for day in move:
            run("campaign", "advance", folder, day)
        run("campaign", "place", folder, ids[back[0]], *back[1:])
        _export(built, folder, second)
        run("campaign", "advance", folder, "+1")
        _export(built, folder, third)
        told, = (row for row in _rows(first) if row["name"] == "Mill")
        for output in (second, third):
            assert told in _rows(output)
            page = (output / "pages" / f"{told['id'].replace('-', '/', 1)}.md").read_text(
                encoding="utf-8")
            assert told["text"] in page
            layer = PlayerOverlays(output, _shown(built.world)).overlays(132).layers["towns"]
            assert isinstance(layer, Points) and "Mill" in layer.names


def test_a_run_that_is_ended_leaves_a_whole_version(
        built: Built, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Twice in a row, at each step of keeping it."""
    folder = built.begin(tmp_path / "c", "132/81")
    _export(built, folder, tmp_path / "0.player")
    _change(folder, home=[built.ids["i1"]])
    steps = {"copyfile": shutil.copyfile, "rmtree": shutil.rmtree, "rename": Path.rename}

    def ended(n: int) -> None:
        """Keep a version and end the run at its ``n``th step."""
        left = n

        def step(name: str) -> Callable[..., Any]:
            def done(*given: Any, **more: Any) -> Any:
                nonlocal left
                left -= name != "copyfile" or given[0].name == "manifest.json"
                if left < 0:
                    raise KeyboardInterrupt
                return steps[name](*given, **more)
            return done

        with monkeypatch.context() as patch:
            patch.setattr(shutil, "copyfile", step("copyfile"))
            patch.setattr(shutil, "rmtree", step("rmtree"))
            patch.setattr(Path, "rename", step("rename"))
            with contextlib.suppress(KeyboardInterrupt):
                keep_last(folder, tmp_path / "1.player")

    assert _export(built, folder, tmp_path / "1.player").kept > 5
    for first, second in product(range(4), range(5)):
        shutil.rmtree(folder / "last.player")
        shutil.copytree(tmp_path / "0.player", folder / "last.player")
        ended(first)
        ended(second)
        last = read_last(folder)
        assert last is not None
        for name in last.files:
            assert (last.folder / name).is_file()
        keep_last(folder, tmp_path / "1.player")
        assert sorted(path.name for path in folder.glob("last.player*")) == ["last.player"]


def test_a_version_that_cannot_be_kept(built: Built, tmp_path: Path,
                                       monkeypatch: pytest.MonkeyPatch,
                                       capsys: pytest.CaptureFixture[str]) -> None:
    """As Windows refuses while another program has a file of the last one open."""
    folder = built.begin(tmp_path / "c", "132/81")
    _export(built, folder, tmp_path / "0.player")
    before, real = _bytes(folder / "last.player"), Path.rename
    _change(folder, home=[built.ids["i1"]])
    for name in ("last.player", "last.player.pending"):
        def rename(path: Path, target: Path, name: str = name) -> Path:
            if path.name == name:
                raise PermissionError("it is in use")
            return real(path, target)

        monkeypatch.setattr(Path, "rename", rename)
        run("campaign", "export", folder, "--output", tmp_path / f"{name}.out", fails=True)
        told = capsys.readouterr().err
        assert "the campaign does not count it as given" in told and "it is in use" in told
        monkeypatch.setattr(Path, "rename", real)
        assert _bytes(folder / "last.player") == before
        assert [path.name for path in folder.glob("last.player*")] == ["last.player"]
    assert _export(built, folder, tmp_path / "1.player").kept > 5


def test_a_broken_last_version(built: Built, tmp_path: Path,
                               capsys: pytest.CaptureFixture[str]) -> None:
    folder = built.begin(tmp_path / "c", "132/81")
    _export(built, folder, tmp_path / "0.player")
    last = folder / "last.player"
    with (last / "accounts.jsonl").open("a", encoding="utf-8") as stream:
        stream.write("\n")
    run("campaign", "export", folder, "--output", tmp_path / "2.player", fails=True)
    told = capsys.readouterr().err
    assert "accounts.jsonl is not the file its manifest.json names" in told
    assert not (tmp_path / "2.player").exists()
