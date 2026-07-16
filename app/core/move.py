from dataclasses import dataclass


@dataclass(frozen=True)
class Move:
    vehicle_id: str
    delta: int
    direction: str

    def __str__(self) -> str:
        return f"{self.vehicle_id}{self.direction}{abs(self.delta)}"