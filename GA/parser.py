from __future__ import annotations

from pathlib import Path


GA_DIR = Path(__file__).resolve().parent
FILES_DIR = GA_DIR / "files"


def read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _tokenize_integers(text: str) -> list[int]:
    try:
        return [int(token) for token in text.split()]
    except ValueError as exc:
        raise ValueError("File contains a non-integer token") from exc


def build_universe_mask(m: int) -> int:
    return (1 << m) - 1


def invert_elements_to_sets(
    m: int,
    n: int,
    elements_to_sets: list[list[int]],
) -> list[list[int]]:
    sets_to_elements = [[] for _ in range(n)]

    for element_idx, covering_sets in enumerate(elements_to_sets):
        for set_idx in covering_sets:
            sets_to_elements[set_idx].append(element_idx)

    return sets_to_elements


def build_set_mask(elements: list[int]) -> int:
    mask = 0
    for element_idx in elements:
        mask |= 1 << element_idx
    return mask


def build_set_masks(sets_to_elements: list[list[int]]) -> list[int]:
    return [build_set_mask(elements) for elements in sets_to_elements]


def _resolve_instance_path(file_name: str) -> Path:
    file_path = (FILES_DIR / file_name).resolve()

    if not str(file_path).startswith(str(FILES_DIR.resolve())):
        raise ValueError("File path must stay inside GA/files")

    if not file_path.exists():
        raise FileNotFoundError(f"Instance file not found: {file_path}")

    if not file_path.is_file():
        raise ValueError(f"Path is not a file: {file_path}")

    return file_path


def parse_instance_text(text: str, instance_name: str = "") -> dict:
    """
    Parse an OR-Library SCP instance and return fully processed data.

    Returns:
    {
        "name": str,
        "m": int,
        "n": int,
        "costs": list[float],
        "sets_to_elements": list[list[int]],
        "set_masks": list[int],
        "universe_mask": int,
    }
    """
    numbers = _tokenize_integers(text)

    if len(numbers) < 2:
        raise ValueError("File is too short to contain m and n")

    cursor = 0

    m = numbers[cursor]
    cursor += 1

    n = numbers[cursor]
    cursor += 1

    if m <= 0 or n <= 0:
        raise ValueError("m and n must be positive")

    if len(numbers) < cursor + n:
        raise ValueError("File ended before all set costs were read")

    costs = [float(x) for x in numbers[cursor: cursor + n]]
    cursor += n

    elements_to_sets: list[list[int]] = []

    for element_idx in range(m):
        if cursor >= len(numbers):
            raise ValueError(
                f"File ended before reading coverage count for element {element_idx + 1}"
            )

        k = numbers[cursor]
        cursor += 1

        if len(numbers) < cursor + k:
            raise ValueError(
                f"File ended before reading all covering sets for element {element_idx + 1}"
            )

        covering_sets_1_based = numbers[cursor: cursor + k]
        cursor += k

        covering_sets_0_based = [set_id - 1 for set_id in covering_sets_1_based]
        elements_to_sets.append(covering_sets_0_based)

    if cursor != len(numbers):
        extra_count = len(numbers) - cursor
        raise ValueError(
            f"Parsing finished, but {extra_count} extra integer(s) remained in the file"
        )

    sets_to_elements = invert_elements_to_sets(m, n, elements_to_sets)
    set_masks = build_set_masks(sets_to_elements)
    universe_mask = build_universe_mask(m)

    return {
        "name": instance_name,
        "m": m,
        "n": n,
        "costs": costs,
        "sets_to_elements": sets_to_elements,
        "set_masks": set_masks,
        "universe_mask": universe_mask,
    }


def parse_instance_file(file_name: str) -> dict:
    file_path = _resolve_instance_path(file_name)
    text = read_text_file(file_path)
    return parse_instance_text(text, instance_name=file_path.stem)

