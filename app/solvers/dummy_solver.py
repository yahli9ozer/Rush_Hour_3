import time

from app.core.board import Board
from app.solvers.solver_base import SolverBase
from app.solvers.solver_result import SolverResult


class DummySolver(SolverBase):
    name = "Dummy"

    def solve(self, initial_board: Board) -> SolverResult:
        start = time.perf_counter()

        end = time.perf_counter()

        return SolverResult(
            solver_name=self.name,
            success=False,
            moves=[],
            playback_steps=[],
            runtime_sec=end - start,
            expanded_nodes=0,
            generated_nodes=0,
            memory_estimate=None,
            message="Dummy solver does not search yet."
        )