"""Drawn lakes in the Geology step: their kind and their form (ADR-0184).

A lake is an outline of its shore. The planet reads the outline straight on the source
map (``resolve_lakes`` takes the polygon of its points), so the editor draws it so.
"""

from __future__ import annotations

import tkinter as tk
from dataclasses import replace
from tkinter import ttk
from typing import cast

from map_maker.terrain.application.world_lakes import MIN_LAKE_NODES, LakeLimit
from map_maker.terrain.application.world_rivers import RiverLimits
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_structures import MAX_LAKE_VERTICES, DrawnLake
from map_maker.terrain.ui_components import hint
from map_maker.terrain.ui_style import GAP, MAP_LAKE
from map_maker.terrain.world_structures_ui import Checked, Structure, StructureForm, StructureKind

ALWAYS_FULL = "Always full (fantastic: water from nowhere)"
LAKE_RULES = (
    "Only the shore is drawn: the planet wears the outline down into a basin, cuts its bed "
    "below its lowest rim and lets the climate fill it, or keeps it full when it is always "
    "full. A river may end in it, or run through it entering and leaving once; where no "
    "drawn river leaves it, the planet picks an outlet for the first river ending in it."
)
DRAFTING = (
    "Click at least three corners of its shore on the map, then Apply changes. It must lie "
    "on land, not cross itself and not overlap another lake."
)


def limits_text(limits: RiverLimits) -> str:
    """The smallest lake the chosen build size builds, in square kilometres."""
    return (
        f"At the chosen build size ({limits.nodes:,} nodes, a point every "
        f"{limits.spacing_km:,.0f} km) a lake is built when its outline holds at least "
        f"{MIN_LAKE_NODES} points of the mesh: about {limits.lakes.least_km2:,.0f} km². A "
        "smaller lake is not refused: the build skips it (no basin, no water) and says so, "
        "and a river ending in it is not enforced."
    )


def skipped(limit: LakeLimit, limits: RiverLimits) -> str:
    """A lake the chosen size would skip: why, and the size that would build it."""
    return (
        f"Skipped at {limits.nodes:,} nodes: it covers about {limit.area_km2:,.0f} km², less "
        f"than {limits.lakes.least_km2:,.0f} km²; {limit.needs}."
    )


def _rivers(checked: Checked, lake_id: str) -> str:
    """The drawn rivers that end in a lake or run through it, in words."""
    courses = checked.courses
    if courses is None:
        return ""
    names = {r.id: r.name for r in checked.recipe.rivers}
    ending = [names[r] for r, lake in courses.ends_in.items() if lake == lake_id]
    through = [names[r] for r, lakes in courses.through.items() if lake_id in lakes]
    return "".join(
        f" {label}: {', '.join(sorted(found))}." for label, found in
        (("Rivers ending in it", ending), ("Rivers through it", through)) if found
    )


def _facts(checked: Checked, lake_id: str) -> str:
    """A lake's area and the rivers it meets, as the world accepted them."""
    courses = checked.courses
    shape = None if courses is None else next(
        (s for s in courses.lakes.shapes if s.id == lake_id), None
    )
    area = "" if shape is None else f"Its outline covers about {shape.area_km2:,.0f} km²."
    return (area + _rivers(checked, lake_id)).strip()


def _label(checked: Checked, item: Structure) -> str:
    """A lake's line in the list: always full, and whether the size builds it."""
    full = " · always full" if cast(DrawnLake, item).always_full else ""
    skip = "" if checked.limits.lakes.lakes.get(item.id) is None else " · skipped at this size"
    return f"{item.name}{full}{skip}"


class LakeForm(StructureForm):
    """A lake's name, whether it is always full, its standing at the chosen size and the rules."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, "Lake")
        self.always_full = tk.BooleanVar(self, value=False)
        self.always_full_input = ttk.Checkbutton(
            self.body, text=ALWAYS_FULL, variable=self.always_full
        )
        self.always_full_input.pack(anchor="w", pady=(GAP, 0))
        self.facts = tk.StringVar(self)
        self.standing = tk.StringVar(self)
        self.limits = tk.StringVar(self)
        hint(self.body, textvariable=self.facts, style="Body.TLabel").pack_configure(pady=(GAP, 0))
        self.standing_label = hint(self.body, textvariable=self.standing, style="Warning.TLabel")
        self.limits_label = hint(self.body, textvariable=self.limits)
        hint(self.body, LAKE_RULES).pack_configure(pady=(GAP, 0))

    def snapshot(self) -> tuple[str, ...]:
        return (*super().snapshot(), str(self.always_full.get()))

    def load(self, item: Structure | None, name: str) -> None:
        super().load(item, name)
        self.always_full.set(item is not None and cast(DrawnLake, item).always_full)

    def read(
        self, id_: str, vertices: tuple[Point2D, ...], current: Structure | None
    ) -> DrawnLake:
        return DrawnLake(id_, self.name.get().strip(), vertices, self.always_full.get())

    def show(self, checked: Checked, item: Structure | None) -> None:
        limits = checked.limits
        if item is None:
            facts, standing = DRAFTING, ""
        else:
            facts = _facts(checked, item.id)
            limit = limits.lakes.lakes.get(item.id)
            standing = "" if limit is None else skipped(limit, limits)
        self.facts.set(facts)
        self.standing.set(checked.refusal or standing)
        self.limits.set(limits_text(limits))
        if self.standing.get():
            self.standing_label.pack(fill="x", pady=(2, 0), before=self.limits_label)
        else:
            self.standing_label.pack_forget()

    def set_busy(self, busy: bool) -> None:
        super().set_busy(busy)
        self.always_full_input["state"] = "disabled" if busy else "normal"


def _store(recipe: WorldGeologyRecipe, items: tuple[Structure, ...]) -> WorldGeologyRecipe:
    return replace(recipe, lakes=tuple(cast(DrawnLake, i) for i in items))


LAKES = StructureKind(
    key="lake",
    noun="Lake",
    group="Lakes · drawn as their shore",
    closed=True,
    great_circles=False,
    joins=False,
    max_points=MAX_LAKE_VERTICES,
    colour=MAP_LAKE,
    items=lambda recipe: recipe.lakes,
    store=_store,
    form=LakeForm,
    label=_label,
    limit=lambda checked, id_: checked.limits.lakes.lakes.get(id_),
    draft_status=(
        "Click the corners of the lake's shore on the map, at least three. Enter: finish · "
        "Backspace: remove the last corner · Escape: cancel. An outline may cross the map's "
        "left/right edge."
    ),
)
