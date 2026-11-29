from CTkMessagebox import CTkMessagebox


def show_error(title: str, message: str) -> None:
    CTkMessagebox(icon="cancel", title=title, message=message)


def show_warning(title: str, message: str) -> None:
    CTkMessagebox(icon="warning", title=title, message=message)


def show_info(title: str, message: str) -> None:
    CTkMessagebox(icon="check", title=title, message=message)


def confirm(title: str, message: str) -> bool:
    """Blocks until the user answers; True means 'Yes'."""
    box = CTkMessagebox(title=title, message=message, icon="question", option_1="Yes", option_2="No")
    return box.get() == "Yes"
