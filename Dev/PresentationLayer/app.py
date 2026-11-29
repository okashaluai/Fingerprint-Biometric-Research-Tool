from __future__ import annotations

import customtkinter
from tkinterdnd2 import TkinterDnD

from Dev.LogicLayer.Service.IService import IService
from Dev.PresentationLayer.constants import APP_NAME, NO_EXPERIMENT, WINDOW_SIZE
from Dev.PresentationLayer.context import AppContext
from Dev.PresentationLayer.dialogs import show_warning
from Dev.PresentationLayer.views.convert_view import ConvertView
from Dev.PresentationLayer.views.experiments_view import ExperimentsView
from Dev.PresentationLayer.views.match_view import MatchView
from Dev.PresentationLayer.views.new_experiment_view import NewExperimentView
from Dev.PresentationLayer.views.side_menu import SideMenu


class _DnDWindow(customtkinter.CTk, TkinterDnD.DnDWrapper):
    """CustomTkinter window with drag & drop support."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)


class App(_DnDWindow):
    """Main window: a side menu and one visible view at a time."""

    def __init__(self, service: IService):
        customtkinter.set_appearance_mode("Dark")
        customtkinter.set_default_color_theme("blue")
        super().__init__()

        self.ctx = AppContext(self, service)
        self._status: str | None = None

        self.minsize(*WINDOW_SIZE)
        self._center_window(*WINDOW_SIZE)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.side_menu = SideMenu(self, on_navigate=self.show_view)
        self.side_menu.grid(row=0, column=0, sticky="nsew")

        self.views = {
            "convert": ConvertView(self, self.ctx),
            "match": MatchView(self, self.ctx),
            "experiments": ExperimentsView(self, self.ctx),
            "new_experiment": NewExperimentView(self, self.ctx),
        }
        for view in self.views.values():
            view.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        self.show_view("new_experiment")
        self.ctx.refresh_experiment_state()
        if not self.ctx.has_experiments:
            show_warning("Warning", "No previous experiments, please create new experiment!")

    # ---- called by the context / side menu ------------------------------------------------------

    def show_view(self, name: str) -> None:
        view = self.views[name]
        view.tkraise()
        view.on_show()

    def on_experiment_state_changed(self) -> None:
        self.side_menu.set_experiments_available(self.ctx.has_experiments)
        for view in self.views.values():
            view.on_experiment_state_changed()
        self._update_title()

    def set_status(self, status: str | None) -> None:
        self._status = status
        self._update_title()

    # ---- internals ------------------------------------------------------------------------------

    def _update_title(self) -> None:
        title = f"{APP_NAME} - [ {self.ctx.current_experiment or NO_EXPERIMENT} ]"
        if self._status:
            title += f" - {self._status}"
        self.title(title)

    def _center_window(self, width: int, height: int) -> None:
        x = (self.winfo_screenwidth() - width) // 2
        y = (self.winfo_screenheight() - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")
