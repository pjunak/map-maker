"""The desktop app's window: the World workspace, its shortcuts and its close guard."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from functools import partial
from pathlib import Path

from map_maker.terrain.application.overlay_views import OverlayOpener
from map_maker.terrain.ui_style import PAPER, configure_styles
from map_maker.terrain.world_ui import WorldWorkspace

# Shortcuts that also edit text leave these widgets to handle the key themselves.
_TEXT_WIDGETS = ("Entry", "TEntry", "Spinbox", "TSpinbox", "TCombobox", "Text")


class AppWindow:
    """Map Maker's main window, which hosts the World workspace."""

    def __init__(self, root: tk.Tk, *, world: Path | None = None, planet: Path | None = None,
                 overlays: OverlayOpener | None = None) -> None:
        self.root = root
        self._closed = False
        root.title("Map Maker")
        root.geometry("1440x900")
        root.minsize(1160, 760)
        root.configure(background=PAPER)
        configure_styles(root)
        self.world_workspace = WorldWorkspace(root, self._refresh_title, open_overlays=overlays)
        self.world_workspace.grid(row=0, column=0, sticky="nsew")
        root.rowconfigure(0, weight=1)
        root.columnconfigure(0, weight=1)
        self._bind_shortcuts()
        root.protocol("WM_DELETE_WINDOW", self._request_close)
        self._refresh_title()
        if world is not None:
            root.after_idle(partial(self.world_workspace.load_world, world))
        elif planet is not None:
            root.after_idle(partial(self.world_workspace.load_planet, planet))

    def _refresh_title(self) -> None:
        workspace = self.world_workspace
        name = workspace.path.name if workspace.path else workspace.values["name"].get()
        marker = "* " if workspace.unsaved else ""
        self.root.title(f"{marker}{name} — Map Maker")

    def _shortcut(self, action: Callable[[], None], *, editing: bool = False) -> str | None:
        focus = self.root.focus_get()
        if editing and focus is not None and focus.winfo_class() in _TEXT_WIDGETS:
            return None
        action()
        return "break"

    def _bind_shortcuts(self) -> None:
        workspace = self.world_workspace
        for sequence, action in (
            ("<Control-o>", workspace.choose_world),
            ("<Control-s>", workspace.save_current),
            ("<Control-Shift-S>", partial(workspace.save_current, save_as=True)),
            ("<Control-Return>", workspace.primary_action),
        ):
            self.root.bind(sequence, lambda _event, action=action: self._shortcut(action))
        for sequence, action in (
            ("<Control-z>", workspace.undo_current),
            ("<Control-y>", workspace.redo_current),
            ("<Control-Shift-Z>", workspace.redo_current),
            ("<f>", workspace.fit),
        ):
            self.root.bind(sequence, lambda _event, action=action: self._shortcut(
                action, editing=True))
        self.root.bind("<Escape>", lambda _event: self._escape())

    def _escape(self) -> str:
        self.world_workspace.escape()
        return "break"

    def _request_close(self) -> None:
        self.world_workspace.guard(self._close)

    def _close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self.world_workspace.close()
        self.root.destroy()


def run(*, world: Path | None = None, planet: Path | None = None,
        overlays: OverlayOpener | None = None) -> None:
    """Open the desktop app, on ``world`` or the planet build ``planet`` when given;
    ``overlays`` opens a history build of the planet shown (given by the command line,
    which knows history)."""

    root = tk.Tk()
    AppWindow(root, world=world, planet=planet, overlays=overlays)
    root.mainloop()
