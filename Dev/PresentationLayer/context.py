from __future__ import annotations

from typing import Any, Callable

from Dev.LogicLayer.Service.IService import IService
from Dev.PresentationLayer.dialogs import show_error
from Dev.PresentationLayer.tasks import TaskRunner
from Dev.PresentationLayer.viewers import AssetViewer
from Dev.PresentationLayer.widgets.busy_dialog import BusyDialog


class AppContext:
    """
    What every view needs from the application: the service, navigation, the current
    experiment, a viewer and a way to run long operations without freezing the window.
    Passed explicitly to views, so there are no module-level globals.
    """

    def __init__(self, root, service: IService) -> None:
        self.root = root
        self.service = service
        self.viewer = AssetViewer(self)
        self.current_experiment: str | None = None
        self.has_experiments = False
        self._tasks = TaskRunner(root)
        self._busy: BusyDialog | None = None

    # ---- navigation and experiment state --------------------------------------------------------

    def navigate(self, view_name: str) -> None:
        self.root.show_view(view_name)

    def refresh_experiment_state(self) -> None:
        """Re-reads experiments from the service and lets the window update itself."""
        experiments = self.service.get_experiments()
        if experiments.success:
            self.has_experiments = bool(experiments.data)
        else:
            show_error("Error", experiments.error)

        self.current_experiment = self._read_current_experiment()[0]
        self.root.on_experiment_state_changed()

    def _read_current_experiment(self) -> tuple[str | None, str | None]:
        """Returns (name, error). Both are None when simply no experiment is selected."""
        response = self.service.get_current_experiment()
        if not response.success:
            return None, response.error
        name = response.data.experiment_name if response.data else None
        return (name or None), None

    # ---- background tasks -----------------------------------------------------------------------

    def run_task(self, work: Callable[[], Any], on_success: Callable[[Any], None], *, error_title: str,
                 status: str = "Processing...", require_experiment: bool = True) -> None:
        """
        Runs `work` (which must return a `Response`) off the UI thread while a modal 'busy'
        dialog is shown. `on_success` receives `response.data`; failures are shown as an error
        dialog titled `error_title`.
        """
        if self._busy is not None:
            return

        if require_experiment:
            name, error = self._read_current_experiment()
            if error:
                show_error("Experiment Error", error)
                return
            if not name:
                show_error("Experiment Error", "No experiment is set, please choose one!")
                return

        self._busy = BusyDialog(self.root, status)
        self.root.set_status(status)

        def finished(response, exception) -> None:
            self._busy.close()
            self._busy = None
            self.root.set_status(None)
            if exception is not None:
                show_error(error_title, str(exception))
            elif not response.success:
                show_error(error_title, response.error)
            else:
                on_success(response.data)

        self._tasks.run(work, finished)
