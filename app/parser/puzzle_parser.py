from collections import defaultdict

from app.core.board import Board
from app.core.constants import (
    BOARD_SIZE,
    EMPTY_CELL,
    TARGET_VEHICLE_ID,
    VALID_LENGTHS,
    VALID_ORIENTATIONS,
)
from app.core.vehicle import Vehicle


class PuzzleParser:
    @staticmethod
    def parse(encoded: str) -> Board:
        """
        Parse the official 36-character Rush Hour encoding into a Board.
        """
        encoded = encoded.strip()

        PuzzleParser._validate_basic_format(encoded)

        positions_by_vehicle = PuzzleParser._collect_vehicle_positions(encoded)
        vehicles = {}

        for vehicle_id, positions in positions_by_vehicle.items():
            vehicle = PuzzleParser._build_vehicle(vehicle_id, positions)
            vehicles[vehicle_id] = vehicle

        if TARGET_VEHICLE_ID not in vehicles:
            raise ValueError("Target vehicle 'X' is missing from the encoding.")

        return Board(vehicles)

    @staticmethod
    def _validate_basic_format(encoded: str) -> None:
        if len(encoded) != BOARD_SIZE * BOARD_SIZE:
            raise ValueError(
                f"Encoding must be exactly {BOARD_SIZE * BOARD_SIZE} characters long."
            )

        for ch in encoded:
            if not (ch == EMPTY_CELL or ch.isalpha()):
                raise ValueError(f"Invalid character in puzzle encoding: '{ch}'")

    @staticmethod
    def _collect_vehicle_positions(encoded: str) -> dict[str, list[tuple[int, int]]]:
        positions_by_vehicle = defaultdict(list)

        for index, ch in enumerate(encoded):
            if ch == EMPTY_CELL:
                continue

            row = index // BOARD_SIZE
            col = index % BOARD_SIZE
            positions_by_vehicle[ch].append((row, col))

        return dict(positions_by_vehicle)

    @staticmethod
    def _build_vehicle(vehicle_id: str, positions: list[tuple[int, int]]) -> Vehicle:
        if len(positions) not in VALID_LENGTHS:
            raise ValueError(
                f"Vehicle {vehicle_id} has invalid length {len(positions)}. "
                f"Expected one of {VALID_LENGTHS}."
            )

        rows = sorted({r for r, _ in positions})
        cols = sorted({c for _, c in positions})

        if len(rows) == 1:
            orientation = "H"
            expected = [(rows[0], c) for c in range(min(cols), min(cols) + len(positions))]
            if sorted(positions) != expected:
                raise ValueError(f"Vehicle {vehicle_id} is not contiguous horizontally.")
            row = rows[0]
            col = min(cols)

        elif len(cols) == 1:
            orientation = "V"
            expected = [(r, cols[0]) for r in range(min(rows), min(rows) + len(positions))]
            if sorted(positions) != expected:
                raise ValueError(f"Vehicle {vehicle_id} is not contiguous vertically.")
            row = min(rows)
            col = cols[0]

        else:
            raise ValueError(
                f"Vehicle {vehicle_id} is invalid: cells are neither in one row nor one column."
            )

        if orientation not in VALID_ORIENTATIONS:
            raise ValueError(f"Vehicle {vehicle_id} has invalid orientation {orientation}.")

        return Vehicle(
            vehicle_id=vehicle_id,
            row=row,
            col=col,
            length=len(positions),
            orientation=orientation,
        )