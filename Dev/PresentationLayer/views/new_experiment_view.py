from __future__ import annotations

import customtkinter

from Dev.PresentationLayer.dialogs import confirm, show_error, show_info
from Dev.PresentationLayer.views.base import BaseView
from Dev.PresentationLayer.widgets.controls import LinkLabel


class NewExperimentView(BaseView):
    def __init__(self, master, ctx):
        super().__init__(master, ctx)

        card = customtkinter.CTkFrame(self)
        card.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        card.columnconfigure(0, weight=1)
        card.rowconfigure((0, 5), weight=1)

        customtkinter.CTkLabel(card, text="Create New Experiment",
                               font=customtkinter.CTkFont(weight="bold", size=20)).grid(
            row=1, column=0, padx=20, pady=(0, 10))

        self._name_entry = customtkinter.CTkEntry(card, placeholder_text="Experiment Name", width=300,
                                                  justify=customtkinter.CENTER)
        self._name_entry.grid(row=2, column=0, padx=20, pady=10)
        self._name_entry.bind("<Return>", lambda _event: self._create())

        customtkinter.CTkButton(card, text="Create", command=self._create).grid(row=3, column=0, padx=20, pady=10)

        self._continue_link = LinkLabel(card, "Continue from existing experiment?",
                                        lambda: self.ctx.navigate("experiments"))
        self._continue_link.grid(row=4, column=0, padx=20, pady=(10, 40))

    def on_experiment_state_changed(self) -> None:
        if self.ctx.has_experiments:
            self._continue_link.grid()
        else:
            self._continue_link.grid_remove()

    def _create(self) -> None:
        was_first = not self.ctx.has_experiments
        response = self.ctx.service.create_experiment(self._name_entry.get().strip())
        if not response.success:
            show_error("Experiment Error", response.error)
            return

        name = response.data.experiment_name
        self._name_entry.delete(0, "end")
        self.ctx.refresh_experiment_state()

        if was_first:
            if self._make_current(name):
                show_info("Experiment", f"Experiment {name} created and set as the current experiment!")
        elif confirm("Experiment", "Experiment created successfully!\nDo you want to start with this experiment?"):
            if self._make_current(name):
                show_info("Experiment", f"Current experiment is set to {name} successfully!")

    def _make_current(self, name: str) -> bool:
        response = self.ctx.service.set_current_experiment(name)
        if not response.success:
            show_error("Experiment Error", response.error)
            return False
        self.ctx.refresh_experiment_state()
        return True
