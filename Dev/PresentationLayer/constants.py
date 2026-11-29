from pathlib import Path

APP_NAME = "Fingerprint Biometrics Research Tool"
NO_EXPERIMENT = "NO EXPERIMENT"
WINDOW_SIZE = (900, 500)

ASSETS_DIR = Path(__file__).resolve().parent / "Assets"

LINK_COLOR = "#007FFF"
DATE_FORMAT = "%d/%m/%Y %H:%M:%S"

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".tif", ".tiff")
MIN_EXTENSIONS = (".min",)
XYT_EXTENSIONS = (".xyt",)


def tk_file_pattern(extensions: tuple[str, ...]) -> str:
    """Builds a Tk file-dialog pattern, e.g. '*.png *.jpg'."""
    return " ".join(f"*{ext}" for ext in extensions)
