from __future__ import annotations

import os
from tkinter import filedialog
from typing import Callable

import customtkinter
from tkinterdnd2 import DND_FILES

from Dev.PresentationLayer.constants import tk_file_pattern
from Dev.PresentationLayer.dialogs import show_warning
from Dev.PresentationLayer.widgets.controls import LinkLabel


class DropZone(customtkinter.CTkFrame):
    """
    Lets the user pick a file or a directory by drag & drop or with a dialog.
    Shows the selection afterwards, with optional 'View' and a 'Reset' action.
    """

    def __init__(self, master, *, file_title: str, directory_title: str, extensions: tuple[str, ...] | None,
                 on_select: Callable[[str, bool], None], on_reset: Callable[[], None] | None = None,
                 on_view: Callable[[], None] | None = None, width: int = 240, height: int = 80):
        super().__init__(master, fg_color="transparent", bg_color="transparent")
        self._file_title = file_title
        self._directory_title = directory_title
        self._extensions = extensions
        self._on_select = on_select
        self._on_reset = on_reset
        self._on_view = on_view
        self._width = width
        self._height = height

        self.path: str | None = None
        self.is_dir = False

        self._empty = self._build_empty()
        self._selected = self._build_selected()
        self._show(self._empty)

    @property
    def has_selection(self) -> bool:
        return self.path is not None

    def reset(self) -> None:
        self.path = None
        self.is_dir = False
        self._show(self._empty)
        if self._on_reset is not None:
            self._on_reset()

    # ---- building -------------------------------------------------------------------------------

    def _new_card(self) -> customtkinter.CTkFrame:
        card = customtkinter.CTkFrame(self, width=self._width, height=self._height, corner_radius=20,
                                      border_width=2)
        card.columnconfigure(0, weight=1)
        return card

    def _build_empty(self) -> customtkinter.CTkFrame:
        card = self._new_card()
        w = self._width
        customtkinter.CTkLabel(card, text="Drag & drop files here...", width=w,
                               font=customtkinter.CTkFont(slant="italic")).grid(
            row=0, column=0, padx=10, pady=(20, 0), sticky="ew")
        customtkinter.CTkLabel(card, text="\nor\n", width=w).grid(row=1, column=0, padx=10, sticky="ew")
        LinkLabel(card, "Select File", self._choose_file, underline=True, width=w).grid(
            row=2, column=0, padx=10, sticky="ew")
        LinkLabel(card, "Select Directory", self._choose_directory, underline=True, width=w).grid(
            row=3, column=0, padx=10, pady=(0, 20), sticky="ew")
        self._enable_drop(card)
        return card

    def _build_selected(self) -> customtkinter.CTkFrame:
        card = self._new_card()
        w = self._width
        self._selected_label = customtkinter.CTkLabel(card, width=w, text="",
                                                      font=customtkinter.CTkFont(weight="bold", size=16))
        self._selected_label.grid(row=0, column=0, padx=10, pady=(20, 0), sticky="ew")
        next_row = 1
        if self._on_view is not None:
            LinkLabel(card, "View", self._on_view, width=w).grid(row=next_row, column=0, padx=10, pady=18,
                                                                  sticky="ew")
            next_row += 1
        LinkLabel(card, "Reset", self.reset, width=w).grid(row=next_row, column=0, padx=10, pady=(10, 20),
                                                           sticky="ew")
        self._enable_drop(card)
        return card

    def _enable_drop(self, widget) -> None:
        """Registers the widget and all its children as drop targets (children cover most of the card)."""
        try:
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<Drop>>", self._on_drop)
        except Exception:
            return  # drag & drop is optional; the dialogs still work
        for child in widget.winfo_children():
            self._enable_drop(child)

    def _show(self, card: customtkinter.CTkFrame) -> None:
        for other in (self._empty, self._selected):
            other.grid_remove()
        card.grid(row=0, column=0)

    # ---- selection ------------------------------------------------------------------------------

    def _on_drop(self, event) -> None:
        dropped = self.tk.splitlist(event.data)
        if dropped:
            self._accept(dropped[0])

    def _choose_file(self) -> None:
        patterns = tk_file_pattern(self._extensions) if self._extensions else "*.*"
        path = filedialog.askopenfilename(title=self._file_title, filetypes=[("Supported files", patterns)])
        if path:
            self._accept(path)

    def _choose_directory(self) -> None:
        path = filedialog.askdirectory(title=self._directory_title)
        if path:
            self._accept(path)

    def _accept(self, path: str) -> None:
        if os.path.isdir(path):
            is_dir = True
        elif os.path.isfile(path):
            is_dir = False
            if self._extensions and os.path.splitext(path)[1].lower() not in self._extensions:
                show_warning("Unsupported File", f"Supported file types: {', '.join(self._extensions)}")
                return
        else:
            return

        self.path = path
        self.is_dir = is_dir
        kind = "Directory" if is_dir else "File"
        self._selected_label.configure(text=f"Selected {kind}\n[ {os.path.basename(path)} ]")
        self._show(self._selected)
        self._on_select(path, is_dir)
