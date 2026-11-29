from functools import lru_cache

import customtkinter
from PIL import Image

from Dev.PresentationLayer.constants import ASSETS_DIR


@lru_cache(maxsize=None)
def icon(name: str, size: int = 25) -> customtkinter.CTkImage:
    """Loads an icon from the Assets folder once and reuses it."""
    with Image.open(ASSETS_DIR / name) as image:
        return customtkinter.CTkImage(image.copy(), size=(size, size))
