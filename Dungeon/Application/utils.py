import os
import sys
import datetime
import platform
from pathlib import Path


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def app_root() -> Path:
    """Folder for player files (save, leaderboard, logs, .env).

    Source checkout: the repository root. PyInstaller build: the folder holding the .exe
    (never the temporary unpack dir, which is deleted on exit).
    """
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent.parent


def data_dir() -> Path:
    """Folder holding the bundled JSON game data."""
    if is_frozen() and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "data"
    return Path(__file__).resolve().parent.parent / "data"


def style_text(t: object, s: str) -> str:
    return f"[{s}]{t}[/{s}]"


def current_time() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %T")


def clear_screen() -> int:
    return os.system("cls" if platform.system() == "Windows" else "clear")
