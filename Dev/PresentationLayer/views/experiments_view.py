from __future__ import annotations

import customtkinter

from Dev.DTOs import ExperimentDTO, OperationDTO
from Dev.PresentationLayer import operations
from Dev.PresentationLayer.constants import DATE_FORMAT
from Dev.PresentationLayer.dialogs import confirm, show_error, show_info, show_warning
from Dev.PresentationLayer.files import normalize_for_search
from Dev.PresentationLayer.views.base import BaseView
from Dev.PresentationLayer.widgets.controls import IconButton, LinkLabel


class ExperimentsView(BaseView):
    def __init__(self, master, ctx):
        super().__init__(master, ctx)
        self._experiments: list[ExperimentDTO] = []
        self._rows: list[ExperimentRow] = []

        card = customtkinter.CTkFrame(self)
        card.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)

        self._search = customtkinter.CTkEntry(card, placeholder_text="Search experiment name")
        self._search.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        self._search.bind("<KeyRelease>", lambda _event: self._render())

        self._list = customtkinter.CTkScrollableFrame(
            card, label_text="Experiments", label_font=customtkinter.CTkFont(weight="bold", size=16))
        self._list.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self._list.columnconfigure(0, weight=1)

    def on_show(self) -> None:
        self.reload()

    def reload(self) -> None:
        response = self.ctx.service.get_experiments()
        if not response.success:
            show_error("Experiments Error", response.error)
            return
        self._experiments = list(response.data)
        self._render()

    def _render(self) -> None:
        for row in self._rows:
            row.destroy()
        self._rows.clear()

        keyword = normalize_for_search(self._search.get())
        visible = [e for e in self._experiments if keyword in normalize_for_search(e.experiment_name)]
        for index, experiment in enumerate(visible):
            row = ExperimentRow(self._list, self.ctx, experiment,
                                is_current=experiment.experiment_name == self.ctx.current_experiment,
                                on_changed=self.reload)
            row.grid(row=index, column=0, sticky="ew", padx=20, pady=(0, 20))
            self._rows.append(row)


class ExperimentRow(customtkinter.CTkFrame):
    """One experiment: continue / rename (with its operations) / delete."""

    def __init__(self, master, ctx, experiment: ExperimentDTO, *, is_current: bool, on_changed):
        super().__init__(master, corner_radius=10, border_width=2,
                         border_color="#007FFF" if is_current else None)
        self.ctx = ctx
        self.experiment = experiment
        self._on_changed = on_changed
        self._editing = False
        self._operations_panel: OperationsPanel | None = None
        self.columnconfigure(0, weight=1)

        self._name_label = customtkinter.CTkLabel(self, text=experiment.experiment_name, anchor="w")
        self._name_label.grid(row=0, column=0, sticky="ew", padx=(20, 10), pady=10)
        self._name_entry = customtkinter.CTkEntry(self)  # shown only while editing
        self._name_entry.bind("<Return>", lambda _event: self._toggle_edit())

        customtkinter.CTkLabel(self, text=experiment.experiment_datetime.strftime(DATE_FORMAT)).grid(
            row=0, column=1, padx=(20, 10), pady=10)
        IconButton(self, "arrows.png", "Continue Experiment", self._continue).grid(row=0, column=2, padx=(20, 10))
        self._edit_button = IconButton(self, "pen.png", "Edit Experiment", self._toggle_edit)
        self._edit_button.grid(row=0, column=3, padx=10)
        IconButton(self, "icons8-remove-80.png", "Delete Experiment", self._delete).grid(
            row=0, column=4, padx=(10, 25), pady=10)

    # ---- actions --------------------------------------------------------------------------------

    def _continue(self) -> None:
        name = self.experiment.experiment_name
        response = self.ctx.service.set_current_experiment(name)
        if not response.success:
            show_error("Experiments Error", response.error)
            return
        self.ctx.refresh_experiment_state()
        self._on_changed()
        show_info("Experiment", f"Current experiment is set to {name} !")

    def _toggle_edit(self) -> None:
        if self._editing:
            self._finish_edit()
        else:
            self._start_edit()

    def _start_edit(self) -> None:
        self._editing = True
        self._name_label.grid_remove()
        self._name_entry.delete(0, "end")
        self._name_entry.insert(0, self.experiment.experiment_name)
        self._name_entry.grid(row=0, column=0, sticky="ew", padx=(20, 10), pady=10)
        self._edit_button.set_icon("save.png", "Save")

        if self._operations_panel is None:
            self._operations_panel = OperationsPanel(self, self.ctx, self.experiment)
        self._operations_panel.grid(row=1, column=0, columnspan=5, sticky="ew", padx=20, pady=(0, 20))

    def _finish_edit(self) -> None:
        self._editing = False
        new_name = self._name_entry.get().strip()
        self._name_entry.grid_remove()
        self._name_label.grid()
        self._edit_button.set_icon("pen.png", "Edit Experiment")
        self._operations_panel.grid_remove()

        old_name = self.experiment.experiment_name
        if not new_name or new_name == old_name:
            return
        response = self.ctx.service.rename_experiment(experiment_name=old_name, new_experiment_name=new_name)
        if response.success:
            self.ctx.refresh_experiment_state()
            self._on_changed()
            show_info("Experiment", "Experiment name changed successfully!")
        else:
            show_error("Experiments Error", response.error)

    def _delete(self) -> None:
        if not confirm("Experiment", "Experiment will be deleted, are you sure you want to continue?"):
            return
        name = self.experiment.experiment_name
        response = self.ctx.service.delete_experiment(name)
        if not response.success:
            show_error("Experiments Error", response.error)
            return

        self.ctx.refresh_experiment_state()
        self._on_changed()
        if self.ctx.has_experiments:
            show_info("Experiment", f"Experiment {name} deleted successfully!")
        else:
            self.ctx.navigate("new_experiment")
            show_warning("Experiment", "You deleted the last experiment, please create new one to continue!")


class OperationsPanel(customtkinter.CTkFrame):
    """Searchable list of an experiment's operations, newest first."""

    def __init__(self, master, ctx, experiment: ExperimentDTO):
        super().__init__(master, fg_color="transparent")
        self.ctx = ctx
        self.experiment = experiment
        self._operations = sorted(experiment.operations, key=lambda o: o.operation_datetime, reverse=True)
        self._rows: list[OperationRow] = []
        self.columnconfigure(0, weight=1)

        self._search = customtkinter.CTkEntry(self, placeholder_text="Search file or directory names")
        self._search.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        self._search.bind("<KeyRelease>", lambda _event: self._render())

        self._list = customtkinter.CTkScrollableFrame(
            self, label_text="Operations", label_font=customtkinter.CTkFont(weight="bold", size=16))
        self._list.grid(row=1, column=0, sticky="ew")
        self._list.columnconfigure(0, weight=1)
        self._render()

    def _render(self) -> None:
        for row in self._rows:
            row.destroy()
        self._rows.clear()

        keyword = normalize_for_search(self._search.get())
        matching = [o for o in self._operations
                    if any(keyword in normalize_for_search(name) for name in operations.searchable_names(o))]
        for index, operation in enumerate(matching):
            row = OperationRow(self._list, self.ctx, operation, on_delete=self._delete)
            row.grid(row=index, column=0, sticky="ew", padx=5, pady=(0, 10))
            self._rows.append(row)

    def _delete(self, operation: OperationDTO) -> None:
        response = self.ctx.service.delete_operation(self.experiment.experiment_name, operation.operation_id)
        if not response.success:
            show_error("Operations Error", response.error)
            return
        self._operations.remove(operation)
        if operation in self.experiment.operations:
            self.experiment.operations.remove(operation)
        self._render()
        show_info("Operation", "Operation deleted successfully!")


class OperationRow(customtkinter.CTkFrame):
    """Two lines: type and date on top, clickable input and output below."""

    def __init__(self, master, ctx, operation: OperationDTO, on_delete):
        super().__init__(master, corner_radius=10, fg_color="transparent")
        self.columnconfigure((0, 1), weight=1, uniform="operation")

        bold = customtkinter.CTkFont(weight="bold")
        customtkinter.CTkLabel(self, text=operations.type_label(operation), font=bold, anchor="w").grid(
            row=0, column=0, sticky="ew", padx=10)
        customtkinter.CTkLabel(self, text=operation.operation_datetime.strftime(DATE_FORMAT), anchor="w").grid(
            row=0, column=1, sticky="ew", padx=10)

        input_link = LinkLabel(self, operations.input_text(operation),
                               lambda: operations.view_input(ctx, operation), anchor="w", wraplength=200)
        input_link.grid(row=1, column=0, sticky="ew", padx=10)
        output_link = LinkLabel(self, operations.output_text(operation),
                                lambda: operations.view_output(ctx, operation), anchor="w", wraplength=200)
        output_link.grid(row=1, column=1, sticky="ew", padx=10)

        IconButton(self, "icons8-remove-80.png", "Delete Operation", lambda: on_delete(operation)).grid(
            row=0, column=2, rowspan=2, padx=(10, 15), pady=5)
