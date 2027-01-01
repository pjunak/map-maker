"""Preview a completed build's proposed coast before saving a separate source map."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import TYPE_CHECKING

from PIL import ImageTk

from map_maker.terrain.application.coast import (
    CoastPreview,
    CoastSettings,
    preview_coast,
    save_coast,
)
from map_maker.terrain.ui_style import GAP

if TYPE_CHECKING:
    from map_maker.terrain.world_ui import WorldWorkspace


class CoastDialog(tk.Toplevel):
    def __init__(self, workspace: WorldWorkspace, build: Path) -> None:
        super().__init__(workspace)
        self.workspace = workspace
        self.build = build
        self.title("Improve coast")
        self.transient(workspace.winfo_toplevel())
        self.resizable(False, False)
        self.preview: CoastPreview | None = None
        self.photo: ImageTk.PhotoImage | None = None
        self.strength = tk.DoubleVar(self, 1.0)
        self.inlets = tk.BooleanVar(self, True)
        self.islands = tk.BooleanVar(self, True)
        self.headlands = tk.BooleanVar(self, True)
        self.ice = tk.BooleanVar(self, True)
        body = ttk.Frame(self, padding=16)
        body.pack(fill="both")
        ttk.Label(body, text=f"Improve coast  /  {build.name}", style="Header.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            body,
            text="0 keeps the drawing. 1 targets Earth. 2 widens river mouths into funnel bays.",
        ).pack(anchor="w", pady=GAP)
        row = ttk.Frame(body)
        row.pack(fill="x")
        ttk.Label(row, text="Strength").pack(side="left")
        tk.Scale(
            row,
            from_=0,
            to=2,
            resolution=0.05,
            orient="horizontal",
            length=250,
            variable=self.strength,
        ).pack(side="left", padx=GAP)
        for label, variable in (
            ("Inlets", self.inlets),
            ("Headlands and coves", self.headlands),
            ("Islands", self.islands),
            ("Former ice", self.ice),
        ):
            ttk.Checkbutton(row, text=label, variable=variable).pack(side="left", padx=GAP)
        self.map = ttk.Label(body)
        self.map.pack(pady=GAP)
        self.info = tk.StringVar(self, "Preview to see new sea in cyan and new land in orange.")
        ttk.Label(body, textvariable=self.info, wraplength=850).pack(anchor="w")
        actions = ttk.Frame(body)
        actions.pack(fill="x", pady=(GAP, 0))
        ttk.Button(actions, text="Preview", command=self.calculate).pack(side="left")
        self.save_button = ttk.Button(
            actions,
            text="Save new SVG…",
            command=self.save,
            style="Accent.TButton",
            state="disabled",
        )
        self.save_button.pack(side="right")
        ttk.Button(actions, text="Close", command=self.destroy).pack(side="right", padx=GAP)
        for var in (self.strength, self.inlets, self.headlands, self.islands, self.ice):
            var.trace_add("write", self.invalidate)
        self.grab_set()

    def invalidate(self, *_: str) -> None:
        self.preview = None
        self.map.configure(image="")
        self.save_button.configure(state="disabled")
        self.info.set("Preview to see new sea in cyan and new land in orange.")

    def calculate(self) -> None:
        settings = CoastSettings(
            self.strength.get(),
            self.inlets.get(),
            self.islands.get(),
            self.ice.get(),
            self.headlands.get(),
        )
        self.invalidate()
        self.grab_release()
        self.withdraw()

        def done(preview: CoastPreview) -> None:
            self.preview = preview
            self.photo = ImageTk.PhotoImage(preview.picture, master=self)
            self.map.configure(image=self.photo)
            self.info.set("Cyan shows new sea. Orange shows new land.\n" + preview.summary)
            self.save_button.configure(state="normal")
            self.deiconify()
            self.grab_set()

        def failed(error: Exception) -> None:
            self.deiconify()
            self.grab_set()
            messagebox.showerror("Could not preview coast", str(error), parent=self)

        self.workspace.jobs.start(
            "Improving coast",
            lambda report, token: preview_coast(self.build, settings, report, token),
            done,
            failed=failed,
            cancelled=self.destroy,
        )

    def save(self) -> None:
        if self.preview is None:
            return
        selected = filedialog.asksaveasfilename(
            parent=self,
            title="Save a new source map",
            defaultextension=".svg",
            filetypes=[("SVG source map", "*.svg")],
        )
        if selected:
            try:
                saved = save_coast(self.preview, Path(selected))
            except (OSError, ValueError) as error:
                messagebox.showerror("Could not save coast", str(error), parent=self)
                return
            self.workspace.status.set(
                "Nothing changed: the SVG is the drawing of this build."
                if len(saved) == 1
                else f"To adopt the coast, open {saved[1].name}"
                + (f", then {saved[2].name} in its Geology step." if len(saved) > 2 else ".")
            )
            self.destroy()
