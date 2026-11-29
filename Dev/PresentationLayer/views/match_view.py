from __future__ import annotations

from dataclasses import dataclass
from tkinter import filedialog

import customtkinter

from Dev.PresentationLayer.constants import XYT_EXTENSIONS
from Dev.PresentationLayer.dialogs import show_info
from Dev.PresentationLayer.views.base import BaseView
from Dev.PresentationLayer.widgets.drop_zone import DropZone
from Dev.PresentationLayer.widgets.panel_stack import PanelStack


@dataclass(frozen=True)
class Selection:
    path: str
    is_dir: bool


class MatchView(BaseView):
    def __init__(self, master, ctx):
        super().__init__(master, ctx)
        self._selected: list[Selection | None] = [None, None]

        page = customtkinter.CTkFrame(self)
        page.grid_columnconfigure((0, 3), weight=1)
        page.grid_rowconfigure((0, 4), weight=1)

        bold = customtkinter.CTkFont(size=16, weight="bold")
        self._zones = []
        for index, title in enumerate(("First Set", "Second Set")):
            customtkinter.CTkLabel(page, text=title, font=bold).grid(row=1, column=index + 1, padx=20, pady=5)
            zone = DropZone(
                page, file_title="Choose a template file", directory_title="Choose a templates directory",
                extensions=XYT_EXTENSIONS,
                on_select=lambda path, is_dir, i=index: self._set_selection(i, Selection(path, is_dir)),
                on_reset=lambda i=index: self._set_selection(i, None),
            )
            zone.grid(row=2, column=index + 1, padx=20, pady=5)
            self._zones.append(zone)

        self._match_button = customtkinter.CTkButton(page, text="Match Templates", state="disabled",
                                                     command=self._match)
        self._match_button.grid(row=3, column=1, columnspan=2, pady=(40, 5))

        # `PanelStack` uses grid cell (0, 0) of this view; padding keeps the original look.
        self._stack = PanelStack(page)
        page.grid_configure(padx=20, pady=20)

    def _set_selection(self, index: int, selection: Selection | None) -> None:
        self._selected[index] = selection
        ready = all(self._selected)
        self._match_button.configure(state="normal" if ready else "disabled")

    def _match(self) -> None:
        first, second = self._selected
        service = self.ctx.service

        if not first.is_dir and not second.is_dir:
            work = lambda: service.match_one_to_one(first.path, second.path)
        elif not first.is_dir and second.is_dir:
            work = lambda: service.match_one_to_many(first.path, second.path)
        elif first.is_dir and not second.is_dir:
            work = lambda: service.match_one_to_many(second.path, first.path)
        else:
            work = lambda: service.match_many_to_many(first.path, second.path)

        self.ctx.run_task(
            work,
            lambda results: self._stack.push(
                MatchResultsPanel(self, self.ctx, first, second, results, on_back=self._stack.pop)),
            error_title="Matching Error",
            status="Matching...",
        )


class MatchResultsPanel(customtkinter.CTkFrame):
    def __init__(self, master, ctx, first: Selection, second: Selection, results, on_back):
        super().__init__(master)
        self._ctx = ctx
        self._first, self._second, self._results = first, second, results
        self._one_to_one = not first.is_dir and not second.is_dir

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure((0, 2), weight=1)
        content = customtkinter.CTkFrame(self, fg_color="transparent")
        content.grid(row=1, column=0)

        customtkinter.CTkLabel(content, text="Matching Results",
                               font=customtkinter.CTkFont(size=20, weight="bold")).pack(padx=20, pady=5)
        text = f"Score: {results}" if self._one_to_one else "Export to view matching results."
        customtkinter.CTkLabel(content, text=text, font=customtkinter.CTkFont(size=16, weight="bold")).pack(pady=10)
        customtkinter.CTkButton(content, text="Export CSV", command=self._export).pack(pady=(40, 5))
        customtkinter.CTkButton(content, text="Back", command=on_back).pack(pady=5)

    def _export(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Export Matching Results", defaultextension=".csv", initialfile="MatchingScores.csv",
            filetypes=(("CSV files", "*.csv"), ("All Files", "*.*")))
        if not path:
            return

        service = self._ctx.service
        if self._one_to_one:
            work = lambda: service.export_matching_one_to_one_csv(
                self._first.path, self._second.path, self._results, path)
        else:
            work = lambda: service.export_matching_matrix_csv(self._results, path)

        self._ctx.run_task(
            work,
            lambda _: show_info("Export Successful", "Matching scores exported successfully!"),
            error_title="Export Error", status="Exporting...", require_experiment=False,
        )
