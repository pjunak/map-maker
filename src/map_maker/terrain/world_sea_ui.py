"""Sea profile controls shared by the ocean default and every province's sea part."""

import tkinter as tk
from math import isfinite
from tkinter import ttk
from typing import cast

from map_maker.terrain.domain.sea_floor import (
    SEA_NUMBERS,
    SEA_SETTING_DEFAULTS,
    SEA_SETTING_TEXT,
    SEA_SETTINGS,
    SeaProfile,
    SeaSetting,
)
from map_maker.terrain.ui_components import WrappingLabel

OFF = "Off: claims no water"
OFF_HELP = "The province's outline governs land only; the ocean default keeps its water."
SEA_BY_LABEL: dict[str, SeaSetting] = {SEA_SETTING_TEXT[s][0]: s for s in SEA_SETTINGS}


def _number(value: float) -> str:
    return f"{value:g}"


def defaults_text(setting: SeaSetting) -> str:
    """What blank numbers mean for ``setting``."""
    defaults = SEA_SETTING_DEFAULTS[setting]
    floor = (
        "no floor target" if defaults.floor_depth_m is None
        else f"floor {_number(defaults.floor_depth_m)} m"
    )
    relief = (
        "relief by spreading rate" if defaults.relief_m is None
        else f"relief {_number(defaults.relief_m)} m"
    )
    return (
        f"Blank numbers: {floor}, {relief}, transition {_number(defaults.transition_km)} km; "
        "shelf width and slope length stay procedural."
    )


class WorldSeaForm(ttk.Frame):
    """A sea profile's setting and its five optional numbers.

    With ``allow_off`` (a province's sea part) the setting list starts with "off": the
    province claims no water and ``read`` returns None.
    """

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, padding=6)
        self.columnconfigure(1, weight=1)
        self.choice = tk.StringVar(self, value=SEA_SETTING_TEXT["automatic"][0])
        self.meaning = tk.StringVar(self)
        self.blank = tk.StringVar(self)
        self.values = {key: tk.StringVar(self) for key, *_ in SEA_NUMBERS}
        self._busy = False
        self._allow_off = False
        ttk.Label(self, text="Sea setting").grid(row=0, column=0, sticky="w")
        self.selection = ttk.Combobox(self, textvariable=self.choice, state="readonly", width=23)
        self.selection.grid(row=0, column=1, sticky="ew", pady=3)
        self.choice.trace_add("write", self._traced)
        WrappingLabel(self, textvariable=self.meaning, style="Help.TLabel").grid(
            row=1, column=0, columnspan=2, sticky="ew"
        )
        self.entries: list[ttk.Entry] = []
        for row, (key, label, unit, low, high) in enumerate(SEA_NUMBERS, 2):
            ttk.Label(self, text=f"{label} ({unit}, {low:,g}-{high:,g})").grid(
                row=row, column=0, sticky="w", padx=(0, 8)
            )
            entry = ttk.Entry(self, textvariable=self.values[key], width=10)
            entry.grid(row=row, column=1, sticky="ew", pady=3)
            self.entries.append(entry)
        row = len(SEA_NUMBERS) + 2
        WrappingLabel(self, textvariable=self.blank, style="Help.TLabel").grid(
            row=row, column=0, columnspan=2, sticky="ew"
        )
        self.preset_button = ttk.Button(self, text="Use starting values", command=self.preset)
        self.preset_button.grid(row=row + 1, column=0, columnspan=2, sticky="ew", pady=4)
        self.load(SeaProfile(), allow_off=False)

    @property
    def off(self) -> bool:
        return self._allow_off and self.choice.get() == OFF

    @property
    def setting(self) -> SeaSetting | None:
        return None if self.off else SEA_BY_LABEL.get(self.choice.get())

    def snapshot(self) -> tuple[str, ...]:
        return (self.choice.get(), *(v.get() for v in self.values.values()))

    def load(self, profile: SeaProfile | None, *, allow_off: bool) -> None:
        """Show ``profile``; None (only with ``allow_off``) is a province claiming no water."""
        if profile is None and not allow_off:
            raise ValueError("The ocean default always has a sea profile.")
        self._allow_off = allow_off
        self.selection.configure(
            values=(*((OFF,) if allow_off else ()), *(SEA_SETTING_TEXT[s][0] for s in SEA_SETTINGS))
        )
        self.choice.set(OFF if profile is None else SEA_SETTING_TEXT[profile.setting][0])
        for key, value in self.values.items():
            number = None if profile is None else cast(float | None, getattr(profile, key))
            value.set("" if number is None else _number(number))
        self._chosen()

    def read(self) -> SeaProfile | None:
        """The profile in the form; None when off. Raises ValueError with the domain's messages."""
        setting = self.setting
        if setting is None:
            if self.off:
                return None
            raise ValueError("Unknown sea setting.")
        numbers: list[float | None] = []
        for key, label, unit, low, high in SEA_NUMBERS:
            text = self.values[key].get().strip().replace(",", "")
            try:
                number = float(text) if text else None
            except ValueError:
                number = float("nan")
            if number is not None and not isfinite(number):
                raise ValueError(f"{label} must be blank or {low:,g}-{high:,g} {unit}.")
            numbers.append(number)
        return SeaProfile(setting, *numbers)

    def preset(self) -> None:
        """Fill the setting's defaults; numbers it has no default for are left blank."""
        setting = self.setting
        if self._busy or setting is None:
            return
        defaults = SEA_SETTING_DEFAULTS[setting]
        filled = {
            "floor_depth_m": defaults.floor_depth_m,
            "shelf_width_km": None,
            "slope_length_km": None,
            "relief_m": defaults.relief_m,
            "transition_km": defaults.transition_km,
        }
        for key, value in self.values.items():
            number = filled[key]
            value.set("" if number is None else _number(number))

    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        self.selection.configure(state="disabled" if busy else "readonly")
        state = "disabled" if busy or self.off else "normal"
        for entry in self.entries:
            entry.configure(state=state)
        self.preset_button.configure(state=state)

    def _traced(self, *_args: str) -> None:
        self._chosen()

    def _chosen(self) -> None:
        setting = self.setting
        if setting is None:
            self.meaning.set(OFF_HELP if self.off else "")
            self.blank.set("")
        else:
            self.meaning.set(SEA_SETTING_TEXT[setting][1])
            self.blank.set(defaults_text(setting))
        self.set_busy(self._busy)
