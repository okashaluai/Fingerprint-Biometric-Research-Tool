from __future__ import annotations

from typing import TYPE_CHECKING

import customtkinter

if TYPE_CHECKING:
    from Dev.PresentationLayer.context import AppContext


class BaseView(customtkinter.CTkFrame):
    """A full-size page in the main area. Subclasses override the hooks they care about."""

    def __init__(self, master, ctx: "AppContext"):
        super().__init__(master, corner_radius=0)
        self.ctx = ctx
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

    def on_show(self) -> None:
        """Called each time the view is brought to the front."""

    def on_experiment_state_changed(self) -> None:
        """Called after the experiments list or the current experiment changed."""
