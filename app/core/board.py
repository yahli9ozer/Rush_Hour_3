from dataclasses import dataclass
from typing import Optional

from app.core.constants import (
    BOARD_SIZE,
    TARGET_VEHICLE_ID,
)
from app.core.move import Move
from app.core.vehicle import Vehicle


@dataclass(frozen=True)
class Board:
    vehicles: dict[str, Vehicle]

    def __post_init__(self) -> None:
        if TARGET_VEHICLE_ID not in self.vehicles:
            raise ValueError("Target vehicle 'X' is missing.")

        self._validate_board()

    def _validate_board(self) -> None:
        grid = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

        for vehicle in self.vehicles.values():
            for row, col in vehicle.cells():
                if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
                    raise ValueError(
                        f"Vehicle {vehicle.vehicle_id} is out of bounds at ({row}, {col})."
                    )

                if grid[row][col] is not None:
                    raise ValueError(
                        f"Overlap detected at ({row}, {col}) "
                        f"between {grid[row][col]} and {vehicle.vehicle_id}."
                    )

                grid[row][col] = vehicle.vehicle_id

    def get_vehicle(self, vehicle_id: str) -> Vehicle:
        return self.vehicles[vehicle_id]

    def occupancy_grid(self) -> list[list[Optional[str]]]:
        grid: list[list[Optional[str]]] = [
            [None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)
        ]

        for vehicle in self.vehicles.values():
            for row, col in vehicle.cells():
                grid[row][col] = vehicle.vehicle_id

        return grid

    def is_target_at_exit_edge(self) -> bool:
        target = self.vehicles[TARGET_VEHICLE_ID]
        return (
            target.orientation == "H"
            and target.row == 2
            and (target.col + target.length - 1) == (BOARD_SIZE - 1)
        )

    def is_goal(self) -> bool:
        return self.is_target_at_exit_edge()

    def to_string_rows(self) -> list[str]:
        grid = self.occupancy_grid()
        rows = []

        for r in range(BOARD_SIZE):
            chars = []
            for c in range(BOARD_SIZE):
                chars.append(grid[r][c] if grid[r][c] is not None else ".")
            rows.append("".join(chars))

        return rows

    def serialize(self) -> str:
        return "".join(self.to_string_rows())

    def get_legal_moves(self) -> list[Move]:
        grid = self.occupancy_grid()
        moves: list[Move] = []

        for vehicle in self.vehicles.values():
            if vehicle.orientation == "H":
                step = 1
                while True:
                    new_col = vehicle.col - step
                    if new_col < 0:
                        break
                    if grid[vehicle.row][new_col] is not None:
                        break
                    moves.append(Move(vehicle.vehicle_id, -step, "L"))
                    step += 1

                step = 1
                while True:
                    new_col = vehicle.col + vehicle.length - 1 + step
                    if new_col >= BOARD_SIZE:
                        break
                    if grid[vehicle.row][new_col] is not None:
                        break
                    moves.append(Move(vehicle.vehicle_id, step, "R"))
                    step += 1

            else:  # vertical
                step = 1
                while True:
                    new_row = vehicle.row - step
                    if new_row < 0:
                        break
                    if grid[new_row][vehicle.col] is not None:
                        break
                    moves.append(Move(vehicle.vehicle_id, -step, "U"))
                    step += 1

                step = 1
                while True:
                    new_row = vehicle.row + vehicle.length - 1 + step
                    if new_row >= BOARD_SIZE:
                        break
                    if grid[new_row][vehicle.col] is not None:
                        break
                    moves.append(Move(vehicle.vehicle_id, step, "D"))
                    step += 1

        return moves

    def apply_move(self, move: Move) -> "Board":
        if move.vehicle_id not in self.vehicles:
            raise ValueError(f"Unknown vehicle ID: {move.vehicle_id}")

        legal_moves = set(self.get_legal_moves())
        if move not in legal_moves:
            raise ValueError(f"Illegal move: {move}")

        new_vehicles = dict(self.vehicles)
        new_vehicles[move.vehicle_id] = new_vehicles[move.vehicle_id].moved(move.delta)
        return Board(new_vehicles)

    def get_successors(self) -> list[tuple[Move, "Board"]]:
        successors = []
        for move in self.get_legal_moves():
            successors.append((move, self.apply_move(move)))
        return successors

    def __str__(self) -> str:
        return "\n".join(self.to_string_rows())