from __future__ import annotations

import sys
from pathlib import Path

from app.gui.app_window import AppWindow


def project_root() -> Path:
    """
    Return the project root in both normal Python mode
    and PyInstaller exe mode.
    """
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)

    return Path(__file__).resolve().parent


def main() -> None:
    """
    Initialize and run the main application window.
    Evolution and heuristic loading are now handled dynamically via the GUI solvers.
    """
    app = AppWindow()
    app.mainloop()


if __name__ == "__main__":
    main()