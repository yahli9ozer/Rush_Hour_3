from pathlib import Path
import sys


class PuzzleRepository:
    DEFAULT_PUZZLE_FILE = "data/puzzles.txt"

    @staticmethod
    def resource_path(relative_path: str) -> Path:
        """
        Returns the correct path both in normal VS Code runs
        and inside a PyInstaller exe.
        """
        if hasattr(sys, "_MEIPASS"):
            return Path(sys._MEIPASS) / relative_path

        return Path(__file__).resolve().parents[2] / relative_path

    @staticmethod
    def load_all(file_path: str | Path | None = None) -> list[str]:
        if file_path is None:
            path = PuzzleRepository.resource_path(PuzzleRepository.DEFAULT_PUZZLE_FILE)
        else:
            path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Puzzle file not found: {path}")

        puzzles = []

        with path.open("r", encoding="utf-8") as f:
            for line in f:
                puzzle = line.strip()
                if not puzzle:
                    continue
                puzzles.append(puzzle)

        return puzzles

    @staticmethod
    def load_by_index(index: int, file_path: str | Path | None = None) -> str:
        puzzles = PuzzleRepository.load_all(file_path)

        if index < 0 or index >= len(puzzles):
            raise IndexError(f"Puzzle index out of range: {index}")

        return puzzles[index]