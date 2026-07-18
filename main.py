from __future__ import annotations

import sys
from pathlib import Path

from app.gui.app_window import AppWindow
from run_evolution import main as run_evolution_main


def project_root() -> Path:
    """
    Return the project root in both normal Python mode
    and PyInstaller exe mode.
    """
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)

    return Path(__file__).resolve().parent


def brain_file_path() -> Path:
    return project_root() / "data" / "best_brain.txt"


def ensure_evolved_brain_exists() -> None:
    brain_path = brain_file_path()

    if brain_path.exists():
        print(
            f"[Startup] Existing evolved brain found: {brain_path}"
        )
        return

    print("[Startup] No evolved brain found.")
    print("[Startup] Running run_evolution.py first...")

    run_evolution_main()

    if not brain_path.exists():
        raise RuntimeError(
            f"Evolution finished, but brain file was not created: {brain_path}"
        )

    print(
        f"[Startup] Evolution completed. Brain file created: {brain_path}"
    )


def main() -> None:
    ensure_evolved_brain_exists()

    app = AppWindow()
    app.mainloop()


if __name__ == "__main__":
    main()