from dataclasses import dataclass

from app.core.board import Board
from app.core.move import Move


@dataclass(frozen=True)
class PlaybackStep:
    step_index: int
    board: Board
    move: Move | None  # None for initial state