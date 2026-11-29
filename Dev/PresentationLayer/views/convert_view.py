from __future__ import annotations

import os
from typing import Callable

import customtkinter

from Dev.DTOs import ImageDTO, TemplateDTO
from Dev.PresentationLayer.constants import IMAGE_EXTENSIONS, MIN_EXTENSIONS
from Dev.PresentationLayer.dialogs import show_info
from Dev.PresentationLayer.views.base import BaseView
from Dev.PresentationLayer.widgets.asset_panel import AssetPanel
from Dev.PresentationLayer.widgets.drop_zone import DropZone
from Dev.PresentationLayer.widgets.panel_stack import PanelStack

# How each kind of result is titled, viewed and exported.
_RESULT_KINDS = {
    "image": dict(title="Image", viewer="image", export_title="Export Images", export_name="Exported Images"),
    "template": dict(title="Template", viewer="template", export_title="Export Templates",
                     export_name="Exported Templates"),
    "stl": dict(title="Printing Object", viewer="stl", export_title="Export STLs", export_name="Exported STLs"),
}


class ImportPage(customtkinter.CTkFrame):
    """A drop zone plus action buttons that are enabled only while something is selected."""

    def __init__(self, master, *, file_title: str, directory_title: str, extensions: tuple[str, ...],
                 on_view: Callable[[], None], actions: list[tuple[str, Callable[[], None]]]):
        super().__init__(master, fg_color="transparent", bg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure((0, 2), weight=1)
        content = customtkinter.CTkFrame(self, fg_color="transparent")
        content.grid(row=1, column=0)

        self.drop_zone = DropZone(
            content, file_title=file_title, directory_title=directory_title, extensions=extensions,
            on_select=lambda *_: self._set_actions_enabled(True),
            on_reset=lambda: self._set_actions_enabled(False),
            on_view=on_view,
        )
        self.drop_zone.pack(padx=20, pady=5)

        self._buttons = []
        for text, command in actions:
            button = customtkinter.CTkButton(content, text=text, command=command, state="disabled")
            button.pack(padx=20, pady=5)
            self._buttons.append(button)

    @property
    def path(self) -> str | None:
        return self.drop_zone.path

    @property
    def is_dir(self) -> bool:
        return self.drop_zone.is_dir

    def _set_actions_enabled(self, enabled: bool) -> None:
        for button in self._buttons:
            button.configure(state="normal" if enabled else "disabled")


class _ConvertTab:
    """Shared behaviour of the two tabs: a stack of result panels on top of an import page."""

    def __init__(self, ctx, frame):
        self.ctx = ctx
        self.frame = frame
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)

    def _make_stack(self, import_page: ImportPage) -> None:
        self.page = import_page
        self.stack = PanelStack(import_page)

    def _result_panel(self, kind: str, path: str, extra_actions=()) -> AssetPanel:
        cfg = _RESULT_KINDS[kind]
        view = getattr(self.ctx.viewer, cfg["viewer"])
        return AssetPanel(
            self.frame, self.ctx, title=cfg["title"], path=path, on_view=lambda: view(path),
            export_title=cfg["export_title"], export_name=cfg["export_name"],
            on_back=self.stack.pop, extra_actions=extra_actions,
        )

    def _show_result(self, kind: str, path: str, extra_actions=()) -> None:
        self.stack.push(self._result_panel(kind, path, extra_actions))

    def _convert_to_printing_object(self, image_path: str) -> None:
        dto = ImageDTO(path=image_path, is_dir=os.path.isdir(image_path))

        def done(result) -> None:
            self._show_result("stl", result.path)
            if dto.is_dir:
                total = len(os.listdir(image_path))
                show_info("Convert Status",
                          f"Successfully converted {result.converted_successfully_count} out of {total} images!")

        self.ctx.run_task(lambda: self.ctx.service.convert_image_to_printing_object(dto), done,
                          error_title="Image Converter Error", status="Converting...")


class TemplateTab(_ConvertTab):
    def __init__(self, ctx, frame):
        super().__init__(ctx, frame)
        self._make_stack(ImportPage(
            frame, file_title="Choose a template file", directory_title="Choose a templates directory",
            extensions=MIN_EXTENSIONS, on_view=lambda: ctx.viewer.template(self.page.path),
            actions=[("Convert to Image", self._to_image)],
        ))

    def _to_image(self) -> None:
        dto = TemplateDTO(path=self.page.path, is_dir=self.page.is_dir)
        self.ctx.run_task(
            lambda: self.ctx.service.convert_template_to_image(dto),
            lambda result: self._show_result(
                "image", result.path,
                extra_actions=[("Convert to 3D Object", lambda: self._convert_to_printing_object(result.path))]),
            error_title="Template Converter Error", status="Converting...",
        )


class ImageTab(_ConvertTab):
    def __init__(self, ctx, frame):
        super().__init__(ctx, frame)
        self._make_stack(ImportPage(
            frame, file_title="Choose an image file", directory_title="Choose an images directory",
            extensions=IMAGE_EXTENSIONS, on_view=lambda: ctx.viewer.image(self.page.path),
            actions=[("Convert to Template", self._to_template),
                     ("Convert to 3D Object", lambda: self._convert_to_printing_object(self.page.path))],
        ))

    def _to_template(self) -> None:
        dto = ImageDTO(path=self.page.path, is_dir=self.page.is_dir)
        self.ctx.run_task(
            lambda: self.ctx.service.convert_image_to_template(dto),
            lambda result: self._show_result("template", result.path),
            error_title="Image Converter Error", status="Converting...",
        )


class ConvertView(BaseView):
    def __init__(self, master, ctx):
        super().__init__(master, ctx)
        tabs = customtkinter.CTkTabview(self)
        tabs.grid(row=0, column=0, padx=20, pady=(10, 20), sticky="nsew")
        self.template_tab = TemplateTab(ctx, tabs.add("Template"))
        self.image_tab = ImageTab(ctx, tabs.add("Image"))
