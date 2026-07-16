from dataclasses import dataclass, field

from app.core.move import Move
from app.core.state import PlaybackStep


@dataclass
class SolverResult:
    solver_name: str
    success: bool
    moves: list[Move] = field(default_factory=list)
    playback_steps: list[PlaybackStep] = field(default_factory=list)
    runtime_sec: float = 0.0
    expanded_nodes: int = 0
    generated_nodes: int = 0
    memory_estimate: int | None = None
    min_depth: int = 0 
    max_depth: int = 0
    avg_depth: float = 0.0
    message: str = ""
    min_depth: int = 0,
    avg_depth: float = 0.0,
    max_depth: int = 0,
    avg_h : float = 0.0
    @property
    def solution_length(self) -> int:
        return len(self.moves)