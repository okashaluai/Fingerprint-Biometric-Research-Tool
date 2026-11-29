import tkinter as tk

import customtkinter


class BusyDialog(customtkinter.CTkToplevel):
    """
    Small modal window shown while a background task runs. Because it grabs input,
    nothing else in the application can be clicked until `close()` is called, so the
    individual widgets never need to be disabled and re-enabled.
    """

    WIDTH, HEIGHT = 300, 100

    def __init__(self, master, text: str = "Processing..."):
        super().__init__(master)
        self._closed = False
        self.title("Please wait")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", lambda: None)  # cannot be dismissed manually
        self.transient(master)

        master.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - self.WIDTH) // 2
        y = master.winfo_rooty() + (master.winfo_height() - self.HEIGHT) // 2
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}+{max(x, 0)}+{max(y, 0)}")

        self.grid_columnconfigure(0, weight=1)
        customtkinter.CTkLabel(self, text=text, font=customtkinter.CTkFont(weight="bold")).grid(
            row=0, column=0, padx=20, pady=(20, 10))
        bar = customtkinter.CTkProgressBar(self, mode="indeterminate")
        bar.grid(row=1, column=0, padx=30, sticky="ew")
        bar.start()

        self.after(50, self._grab)  # the window must be mapped before it can grab input

    def _grab(self) -> None:
        if self._closed:
            return
        try:
            self.grab_set()
            self.focus_force()
        except tk.TclError:
            pass

    def close(self) -> None:
        self._closed = True
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()
