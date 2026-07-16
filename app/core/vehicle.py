from dataclasses import dataclass

from app.core.constants import HORIZONTAL, VERTICAL


@dataclass(frozen=True)
class Vehicle:
    vehicle_id: str
    row: int
    col: int
    length: int
    orientation: str

    def cells(self) -> list[tuple[int, int]]:
        """
        Return all board cells occupied by this vehicle.
        """
        if self.orientation == HORIZONTAL:
            return [(self.row, self.col + i) for i in range(self.length)]
        elif self.orientation == VERTICAL:
            return [(self.row + i, self.col) for i in range(self.length)]
        else:
            raise ValueError(f"Invalid orientation: {self.orientation}")

    def moved(self, delta: int) -> "Vehicle":
        """
        Return a new vehicle moved by delta along its orientation.
        Positive = right/down
        Negative = left/up
        """
        if self.orientation == HORIZONTAL:
            return Vehicle(
                vehicle_id=self.vehicle_id,
                row=self.row,
                col=self.col + delta,
                length=self.length,
                orientation=self.orientation,
            )
        elif self.orientation == VERTICAL:
            return Vehicle(
                vehicle_id=self.vehicle_id,
                row=self.row + delta,
                col=self.col,
                length=self.length,
                orientation=self.orientation,
            )
        else:
            raise ValueError(f"Invalid orientation: {self.orientation}")

    def __str__(self) -> str:
        return (
            f"Vehicle(id={self.vehicle_id}, row={self.row}, col={self.col}, "
            f"length={self.length}, orientation={self.orientation})"
        )