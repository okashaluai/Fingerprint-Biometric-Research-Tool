from __future__ import annotations

import queue
import sys
from threading import Thread
from typing import Any, Callable


class TaskRunner:
    """
    Runs blocking work on a background thread and delivers the result back on the Tk
    main thread. Widgets are never touched from the worker thread.
    """

    POLL_MS = 50

    def __init__(self, root) -> None:
        self._root = root
        self._results: queue.Queue = queue.Queue()
        self._pending = 0
        self._polling = False

    def run(self, work: Callable[[], Any], on_done: Callable[[Any, Exception | None], None]) -> None:
        self._pending += 1

        def target():
            try:
                self._results.put((on_done, work(), None))
            except Exception as error:  # reported to the UI, never swallowed
                self._results.put((on_done, None, error))

        Thread(target=target, daemon=True).start()
        if not self._polling:
            self._polling = True
            self._root.after(self.POLL_MS, self._drain)

    def _drain(self) -> None:
        while True:
            try:
                on_done, result, error = self._results.get_nowait()
            except queue.Empty:
                break
            self._pending -= 1
            try:
                on_done(result, error)
            except Exception:
                self._root.report_callback_exception(*sys.exc_info())

        if self._pending > 0:
            self._root.after(self.POLL_MS, self._drain)
        else:
            self._polling = False
