from pathlib import Path


class PuzzleRepository:
    @staticmethod
    def load_all(file_path: str = "data/puzzles.txt") -> list[str]:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Puzzle file not found: {file_path}")

        puzzles = []

        with path.open("r", encoding="utf-8") as f:
            for line in f:
                puzzle = line.strip()
                if not puzzle:
                    continue
                puzzles.append(puzzle)

        return puzzles

    @staticmethod
    def load_by_index(index: int, file_path: str = "data/puzzles.txt") -> str:
        puzzles = PuzzleRepository.load_all(file_path)

        if index < 0 or index >= len(puzzles):
            raise IndexError(f"Puzzle index out of range: {index}")

        return puzzles[index]