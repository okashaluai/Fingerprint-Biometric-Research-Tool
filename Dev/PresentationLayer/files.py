"""Small filesystem helpers used by the views (no widgets in here)."""
from __future__ import annotations

import os
import re
import shutil
from pathlib import Path
from tkinter import filedialog
from typing import TYPE_CHECKING

from Dev.PresentationLayer.dialogs import show_info

if TYPE_CHECKING:
    from Dev.PresentationLayer.context import AppContext


def path_of(asset) -> str:
    """DTOs carry a `.path`; some operation fields are plain path strings."""
    return asset.path if hasattr(asset, "path") else str(asset)


def display_name(path: str) -> str:
    return Path(path).name or str(path)


def min_files(directory: str) -> list[str]:
    """All `.min` template files directly inside `directory`."""
    return sorted(
        os.path.join(directory, f) for f in os.listdir(directory) if f.lower().endswith(".min")
    )


def normalize_for_search(text: str) -> str:
    """Case-insensitive form with spaces and punctuation removed."""
    return re.sub(r"[\W_]+", "", text.casefold())


def export_asset(ctx: "AppContext", asset_path: str, *, title: str, initial_name: str) -> None:
    """
    Asks for a destination folder name and copies the asset into it.
    The stored asset is never modified: only the copy is rearranged.
    """
    dest = filedialog.asksaveasfilename(
        title=title, filetypes=(("All Files", "*.*"),), initialfile=initial_name
    )
    if not dest:
        return

    def work():
        os.makedirs(dest, exist_ok=True)
        response = ctx.service.export_asset(asset_path, dest)
        if response.success and os.path.isdir(asset_path):
            # The service copies a directory to <dest>/<dirname>; lift its content up one level.
            nested = os.path.join(dest, Path(os.path.normpath(asset_path)).name)
            for entry in os.listdir(nested):
                shutil.move(os.path.join(nested, entry), dest)
            os.rmdir(nested)
        return response

    ctx.run_task(
        work,
        lambda _: show_info("Export", "Exported successfully!"),
        error_title="Export Error",
        status="Exporting...",
        require_experiment=False,
    )
