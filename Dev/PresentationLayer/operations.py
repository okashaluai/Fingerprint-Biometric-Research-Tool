"""Presentation rules for experiment operations: labels and what 'view' means for each type."""
from __future__ import annotations

import os
from typing import TYPE_CHECKING

from Dev.DTOs import OperationDTO
from Dev.Enums import OperationType as T
from Dev.PresentationLayer.dialogs import show_warning
from Dev.PresentationLayer.files import display_name, min_files, path_of

if TYPE_CHECKING:
    from Dev.PresentationLayer.context import AppContext

MATCHING_TYPES = frozenset({T.OneVsOneMatching, T.OneVsManyMatching, T.ManyVsManyMatching})

TYPE_LABELS = {
    T.IMG2TMP: "Image -> Template",
    T.TMP2IMG: "Template -> Image",
    T.IMG2POBJ: "Image -> Printing Object",
    T.IMGs2TMPs: "[Image] -> [Template]",
    T.TMPs2IMGs: "[Template] -> [Image]",
    T.IMGs2POBJs: "[Image] -> [Printing Object]",
    T.OneVsOneMatching: "One <=> One Matching",
    T.OneVsManyMatching: "One <=> Many Matching",
    T.ManyVsManyMatching: "Many <=> Many Matching",
}

# Which AssetViewer method opens the input / output of each conversion type.
_INPUT_VIEWER = {
    T.TMP2IMG: "template", T.TMPs2IMGs: "template",
    T.IMG2TMP: "image", T.IMGs2TMPs: "image", T.IMG2POBJ: "image", T.IMGs2POBJs: "image",
}
_OUTPUT_VIEWER = {
    T.TMP2IMG: "image", T.TMPs2IMGs: "image",
    T.IMG2TMP: "template", T.IMGs2TMPs: "template", T.IMG2POBJ: "stl", T.IMGs2POBJs: "stl",
}


def type_label(operation: OperationDTO) -> str:
    return TYPE_LABELS.get(operation.operation_type, str(operation.operation_type))


def input_text(operation: OperationDTO) -> str:
    if operation.operation_type in MATCHING_TYPES:
        first = display_name(path_of(operation.operation_input))
        second = display_name(path_of(operation.operation_optional_extra_input))
        return f"{first} <=> {second}"
    return f"Input: {display_name(path_of(operation.operation_input))}"


def output_text(operation: OperationDTO) -> str:
    if operation.operation_type in MATCHING_TYPES:
        return "Output: Scores.csv"
    output = path_of(operation.operation_output)
    if operation.operation_type == T.IMG2TMP:
        found = min_files(output) if os.path.isdir(output) else []
        output = found[0] if found else output
    return f"Output: {display_name(output)}"


def searchable_names(operation: OperationDTO) -> tuple[str, str]:
    return (
        display_name(path_of(operation.operation_input)),
        display_name(path_of(operation.operation_output)),
    )


def view_input(ctx: "AppContext", operation: OperationDTO) -> None:
    if operation.operation_type in MATCHING_TYPES:
        show_warning("Operations Error", "Viewing .xyt templates is not supported!")
        return
    getattr(ctx.viewer, _INPUT_VIEWER[operation.operation_type])(path_of(operation.operation_input))


def view_output(ctx: "AppContext", operation: OperationDTO) -> None:
    if operation.operation_type in MATCHING_TYPES:
        ctx.viewer.open_file(path_of(operation.operation_output))
        return
    getattr(ctx.viewer, _OUTPUT_VIEWER[operation.operation_type])(path_of(operation.operation_output))

