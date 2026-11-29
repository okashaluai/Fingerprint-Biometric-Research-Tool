class PanelStack:
    """
    Keeps a base page and any number of panels pushed on top of it in the same grid cell.
    `pop()` removes the top panel and reveals the one below it. Panels must share the base page's master.
    """

    def __init__(self, base) -> None:
        self._base = base
        self._panels: list = []
        self._place(base)

    @staticmethod
    def _place(widget) -> None:
        widget.grid(row=0, column=0, sticky="nsew")

    def push(self, panel) -> None:
        self._place(panel)
        panel.tkraise()
        self._panels.append(panel)

    def pop(self) -> None:
        if self._panels:
            self._panels.pop().destroy()
        (self._panels[-1] if self._panels else self._base).tkraise()

    def reset(self) -> None:
        while self._panels:
            self._panels.pop().destroy()
        self._base.tkraise()
