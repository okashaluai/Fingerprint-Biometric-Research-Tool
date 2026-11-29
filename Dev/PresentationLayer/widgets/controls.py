from __future__ import annotations

from typing import Callable

import customtkinter

from Dev.PresentationLayer.assets import icon
from Dev.PresentationLayer.constants import LINK_COLOR
from Dev.PresentationLayer.tooltip import ToolTip


class LinkLabel(customtkinter.CTkLabel):
    """A label that behaves like a hyperlink."""

    def __init__(self, master, text: str, command: Callable[[], None] | None = None, *, underline: bool = False,
                 **kwargs):
        super().__init__(master, text=text, cursor="hand2", text_color=LINK_COLOR,
                         font=customtkinter.CTkFont(underline=underline), **kwargs)
        self._command = command
        self.bind("<Button-1>", self._on_click)

    def _on_click(self, _event=None) -> None:
        if self._command is not None:
            self._command()


class IconButton(customtkinter.CTkLabel):
    """A clickable icon with a tooltip. The tooltip is cleaned up together with the widget."""

    def __init__(self, master, icon_name: str, tooltip: str, command: Callable[[], None], size: int = 25):
        super().__init__(master, text="", cursor="hand2", image=icon(icon_name, size))
        self._size = size
        self._tooltip_text = tooltip
        self.bind("<Button-1>", lambda _event: command())
        self._tooltip = ToolTip(self, msg=lambda: self._tooltip_text, delay=1.0)

    def set_icon(self, icon_name: str, tooltip: str) -> None:
        self.configure(image=icon(icon_name, self._size))
        self._tooltip_text = tooltip

    def destroy(self) -> None:
        self._tooltip.destroy()
        super().destroy()
