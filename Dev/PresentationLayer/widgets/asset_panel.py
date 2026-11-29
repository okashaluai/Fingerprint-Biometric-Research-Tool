from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Callable, Sequence

import customtkinter

from Dev.PresentationLayer.files import export_asset
from Dev.PresentationLayer.widgets.controls import LinkLabel

if TYPE_CHECKING:
    from Dev.PresentationLayer.context import AppContext


class AssetPanel(customtkinter.CTkFrame):
    """Result page for one produced asset: name, View, Export, optional extra actions, Back."""

    def __init__(self, master, ctx: "AppContext", *, title: str, path: str, on_view: Callable[[], None],
                 export_title: str, export_name: str, on_back: Callable[[], None],
                 extra_actions: Sequence[tuple[str, Callable[[], None]]] = ()):
        super().__init__(master, fg_color="transparent", bg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure((0, 2), weight=1)

        content = customtkinter.CTkFrame(self, fg_color="transparent")
        content.grid(row=1, column=0)

        customtkinter.CTkLabel(content, text=title, font=customtkinter.CTkFont(size=20, weight="bold")).pack(
            pady=(0, 20))
        customtkinter.CTkLabel(content, text=f"[ {Path(path).name} ]", font=customtkinter.CTkFont(size=14)).pack(
            pady=(20, 5))
        LinkLabel(content, "View", on_view).pack(pady=(5, 20))

        customtkinter.CTkButton(
            content, text="Export",
            command=lambda: export_asset(ctx, path, title=export_title, initial_name=export_name),
        ).pack(pady=5)
        for text, command in extra_actions:
            customtkinter.CTkButton(content, text=text, command=command).pack(pady=5)
        customtkinter.CTkButton(content, text="Back", command=on_back).pack(pady=5)
