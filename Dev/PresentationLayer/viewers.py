from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from Dev.DTOs import TemplateDTO
from Dev.PresentationLayer.dialogs import show_error, show_warning
from Dev.PresentationLayer.files import min_files
from Dev.PresentationLayer.widgets.image_window import ImageWindow

if TYPE_CHECKING:
    from Dev.PresentationLayer.context import AppContext

_DIRS_UNSUPPORTED = "Viewing directories is not supported!"


def open_with_default_app(path: str) -> None:
    """Opens a file with the OS default application; raises RuntimeError if none can."""
    if sys.platform.startswith("win"):
        os.startfile(path)
        return
    opener = "open" if sys.platform == "darwin" else "xdg-open"
    if shutil.which(opener) is None:
        raise RuntimeError(f"'{opener}' is not available. The file is at:\n{path}")
    process = subprocess.Popen([opener, path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        # A failing opener exits at once; a working one keeps running, so never wait for it.
        if process.wait(timeout=2) != 0:
            raise RuntimeError(f"No application is registered to open this file. The file is at:\n{path}")
    except subprocess.TimeoutExpired:
        pass


class AssetViewer:
    """Opens images, templates (as minutiae maps) and STL models; reports problems with dialogs."""

    def __init__(self, ctx: "AppContext") -> None:
        self._ctx = ctx

    def image(self, path: str) -> None:
        if os.path.isdir(path):
            show_warning("Operations Error", _DIRS_UNSUPPORTED)
            return
        try:
            ImageWindow(self._ctx.root, path)  # built in: does not depend on an OS image viewer
        except Exception as error:
            show_error("Unable to view image", str(error))

    def template(self, path: str) -> None:
        if os.path.isdir(path):
            found = min_files(path)
            if len(found) != 1:
                show_warning("Operations Error", _DIRS_UNSUPPORTED)
                return
            path = found[0]
        elif Path(path).suffix.lower() != ".min":
            show_warning("Operations Error", f"Viewing {Path(path).suffix or 'this'} format is not supported!")
            return

        response = self._ctx.service.convert_template_to_min_map_image(TemplateDTO(path=path, is_dir=False))
        if response.success:
            self.image(response.data.path)
        else:
            show_error("Unable to view template", response.error)

    def stl(self, path: str) -> None:
        if os.path.isdir(path):
            show_warning("Operations Error", _DIRS_UNSUPPORTED)
            return
        try:
            import open3d as o3d  # heavy import, only needed when a model is opened

            mesh = o3d.io.read_triangle_mesh(path)
            mesh.compute_vertex_normals()
            size = 800
            o3d.visualization.draw_geometries(
                [mesh], window_name="Converted STL", width=size, height=size,
                left=(self._ctx.root.winfo_screenwidth() - size) // 2,
                top=(self._ctx.root.winfo_screenheight() - size) // 2,
            )
        except Exception as error:
            show_error("Unable to view 3D object", str(error))

    def open_file(self, path: str) -> None:
        try:
            open_with_default_app(path)
        except Exception as error:
            show_error("Unable to open file", str(error))
