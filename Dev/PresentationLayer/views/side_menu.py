from __future__ import annotations

from typing import Callable

import customtkinter

from Dev.PresentationLayer.assets import icon

# (view name, button text, icon file)
NAV_ITEMS = (
    ("convert", "Convert Assets", "file.png"),
    ("match", "Match Templates", "compare.png"),
    ("experiments", "Experiments", "chemistry.png"),
    ("new_experiment", "New Experiment", "add.png"),
)
# Everything except "New Experiment" needs at least one experiment to exist.
NEEDS_EXPERIMENT = {"convert", "match", "experiments"}


class SideMenu(customtkinter.CTkFrame):
    def __init__(self, master, on_navigate: Callable[[str], None]):
        super().__init__(master, corner_radius=0)
        self.grid_rowconfigure(5, weight=1)
        bold = customtkinter.CTkFont(weight="bold")

        customtkinter.CTkLabel(self, text="Menu", font=customtkinter.CTkFont(size=20, weight="bold")).grid(
            row=0, column=0, padx=20, pady=(20, 10))

        self._buttons: dict[str, customtkinter.CTkButton] = {}
        for row, (name, text, icon_name) in enumerate(NAV_ITEMS, start=1):
            button = customtkinter.CTkButton(
                self, text=text, font=bold, image=icon(icon_name), anchor="w",
                command=lambda target=name: on_navigate(target),
            )
            button.grid(row=row, column=0, padx=20, pady=10, sticky="ew")
            self._buttons[name] = button

        self._appearance_switch = customtkinter.CTkSwitch(
            self, text="Dark Mode", font=bold, command=self._toggle_appearance)
        self._appearance_switch.grid(row=6, column=0, padx=20, pady=10)
        self._appearance_switch.select()

    def set_experiments_available(self, available: bool) -> None:
        state = "normal" if available else "disabled"
        for name in NEEDS_EXPERIMENT:
            self._buttons[name].configure(state=state)

    def _toggle_appearance(self) -> None:
        customtkinter.set_appearance_mode("Dark" if self._appearance_switch.get() else "Light")
