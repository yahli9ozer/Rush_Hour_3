from abc import ABC, abstractmethod

from app.core.board import Board
from app.solvers.solver_result import SolverResult


class SolverBase(ABC):
    name = "BaseSolver"

    @abstractmethod
    def solve(self, initial_board: Board) -> SolverResult:
        """
        Solve the given board and return a standardized SolverResult.
        """
        raise NotImplementedError