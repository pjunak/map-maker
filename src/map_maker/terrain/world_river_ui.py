"""Drawn rivers in the Geology step: their kind and their form (ADR-0183)."""

from __future__ import annotations

import tkinter as tk
from dataclasses import replace
from typing import cast

from map_maker.terrain.application.world_rivers import RiverLimit, RiverLimits
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_structures import (
    MAX_RIVER_VERTICES,
    DrawnRiver,
    river_outlets,
)
from map_maker.terrain.ui_components import hint
from map_maker.terrain.ui_style import GAP, MAP_RIVER
from map_maker.terrain.world_structures_ui import Checked, Structure, StructureForm, StructureKind

CAPTURE_WARNING = (
    "A river drawn against the land's natural drainage becomes a main river: it gathers the "
    "land it crosses and cuts off the rivers that drained it. Where it crosses a range it "
    "cuts a gorge through it. The build's report gives the numbers."
)
DRAFTING = (
    "Click its points on the map from the source to the mouth, then Apply changes. End it in "
    "the sea, inside a drawn lake, or on another river to make a tributary."
)


def limits_text(limits: RiverLimits) -> str:
    """The spacing rule at the chosen build size, in kilometres."""
    return (
        f"At the chosen build size ({limits.nodes:,} nodes, a point every "
        f"{limits.spacing_km:,.0f} km) a river is enforced when it is at least "
        f"{limits.apart_km:,.0f} km long and lies at least {limits.apart_km:,.0f} km from "
        f"every earlier river (trunks come before their tributaries), except within "
        f"{limits.except_km:,.0f} km of a confluence or the coast, and the lake it ends in, "
        "if any, is built. A river the size cannot enforce is not refused: the build drains "
        "it as the land does and says so."
    )


def not_enforced(limit: RiverLimit, nodes: int) -> str:
    """A river the chosen size would not enforce: why, and the size that would."""
    return f"Not enforced at {nodes:,} nodes: {limit.reason}; {limit.needs}."


def _name(items: tuple[Structure, ...], id_: str) -> str:
    return next((i.name for i in items if i.id == id_), id_)


def river_end(checked: Checked, river_id: str, *, short: bool = False) -> str:
    """What a river ends in, and the lakes it runs through, from where its line lies.

    Without accepted courses (a refusal) it reads only the rivers it ends on.
    """
    recipe, courses = checked.recipe, checked.courses
    lake = None
    through: tuple[str, ...] = ()
    if courses is not None and river_id in courses.ends_on:
        outlet = courses.ends_on[river_id]
        lake = courses.ends_in.get(river_id)
        through = courses.through.get(river_id, ())
    else:
        outlet = river_outlets(recipe.rivers, recipe.world.frame).get(river_id)
    if lake is not None:
        name = _name(recipe.lakes, lake)
        end, text = f"ends in {name}", f"Ends in {name}."
    elif outlet is None:
        end, text = "to the sea", "Ends in the sea."
    else:
        name = _name(recipe.rivers, outlet)
        end, text = f"ends on {name}", f"Ends on {name}: a tributary of it."
    if short:
        return end
    if through:
        text += " Runs through " + ", ".join(_name(recipe.lakes, k) for k in through) + "."
    return text


def _label(checked: Checked, item: Structure) -> str:
    """A river's line in the list: what it ends in and whether the size enforces it."""
    limit = checked.limits.rivers.get(item.id)
    return (
        f"{item.name} · {river_end(checked, item.id, short=True)}"
        + ("" if limit is None else " · not enforced at this size")
    )


class RiverForm(StructureForm):
    """A river's name, what it ends in, its standing at the chosen size and the rules."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, "River")
        self.ends = tk.StringVar(self)
        self.standing = tk.StringVar(self)
        self.limits = tk.StringVar(self)
        hint(self.body, textvariable=self.ends, style="Body.TLabel").pack_configure(pady=(GAP, 0))
        self.standing_label = hint(self.body, textvariable=self.standing, style="Warning.TLabel")
        self.limits_label = hint(self.body, textvariable=self.limits)
        hint(self.body, CAPTURE_WARNING).pack_configure(pady=(GAP, 0))

    def read(
        self, id_: str, vertices: tuple[Point2D, ...], current: Structure | None
    ) -> DrawnRiver:
        return DrawnRiver(id_, self.name.get().strip(), vertices)

    def show(self, checked: Checked, item: Structure | None) -> None:
        limits = checked.limits
        if item is None:
            ends, standing = DRAFTING, ""
        else:
            ends = river_end(checked, item.id)
            limit = limits.rivers.get(item.id)
            standing = "" if limit is None else not_enforced(limit, limits.nodes)
        self.ends.set(ends)
        self.standing.set(checked.refusal or standing)
        self.limits.set(limits_text(limits))
        if self.standing.get():
            self.standing_label.pack(fill="x", pady=(2, 0), before=self.limits_label)
        else:
            self.standing_label.pack_forget()


def _store(recipe: WorldGeologyRecipe, items: tuple[Structure, ...]) -> WorldGeologyRecipe:
    return replace(recipe, rivers=tuple(cast(DrawnRiver, i) for i in items))


RIVERS = StructureKind(
    key="river",
    noun="River",
    group="Rivers · drawn from source to mouth",
    closed=False,
    great_circles=True,
    joins=True,
    max_points=MAX_RIVER_VERTICES,
    colour=MAP_RIVER,
    items=lambda recipe: recipe.rivers,
    store=_store,
    form=RiverForm,
    label=_label,
    limit=lambda checked, id_: checked.limits.rivers.get(id_),
    draft_status=(
        "Click the river's points from its source to its mouth: let the last leg run into "
        "the sea, end it inside a drawn lake, or end it on another river to make a "
        "tributary. Enter: finish · Backspace: remove the last point · Escape: cancel."
    ),
)
