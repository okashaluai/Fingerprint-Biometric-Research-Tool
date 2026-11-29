from pathlib import Path

import customtkinter
from PIL import Image


class ImageWindow(customtkinter.CTkToplevel):
    """Shows an image inside the app, scaled down to fit the screen. Close with Esc."""

    SCREEN_FRACTION = 0.8

    def __init__(self, master, path: str):
        with Image.open(path) as source:
            image = source.copy()
        if image.mode not in ("L", "RGB", "RGBA"):
            image = image.convert("RGB")

        super().__init__(master)
        self.title(Path(path).name)

        width, height = image.size
        scale = min(
            master.winfo_screenwidth() * self.SCREEN_FRACTION / width,
            master.winfo_screenheight() * self.SCREEN_FRACTION / height,
            1.0,
        )
        size = (max(1, int(width * scale)), max(1, int(height * scale)))
        self._photo = customtkinter.CTkImage(image, size=size)  # keep a reference
        customtkinter.CTkLabel(self, text="", image=self._photo).pack(padx=10, pady=10)

        self.resizable(False, False)
        self.bind("<Escape>", lambda _event: self.destroy())
        self.after(100, self.focus_force)
