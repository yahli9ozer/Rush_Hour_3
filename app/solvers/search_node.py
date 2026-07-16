from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.core.board import Board
from app.core.move import Move


@dataclass
class SearchNode:
    board: Board
    parent: Optional["SearchNode"] = None
    move: Optional[Move] = None
    depth: int = 0
    path_cost: float = 0.0
    heuristic: float = 0.0

    @property
    def total_cost(self) -> float:
        return self.path_cost + self.heuristic

    def extract_moves(self) -> list[Move]:
        """
        Reconstruct the ordered move list from the root to this node.
        """
        moves: list[Move] = []
        current: Optional[SearchNode] = self

        while current is not None and current.move is not None:
            moves.append(current.move)
            current = current.parent

        moves.reverse()
        return moves

    def extract_boards(self) -> list[Board]:
        """
        Reconstruct the ordered board path from the root to this node.
        """
        boards: list[Board] = []
        current: Optional[SearchNode] = self

        while current is not None:
            boards.append(current.board)
            current = current.parent

        boards.reverse()
        return boards

    def state_key(self) -> str:
        """
        Return a stable key for visited-state checking.
        """
        return self.board.serialize()

    @classmethod
    def root(cls, board: Board) -> "SearchNode":
        return cls(
            board=board,
            parent=None,
            move=None,
            depth=0,
            path_cost=0.0,
            heuristic=0.0,
        )

    def child(
        self,
        board: Board,
        move: Move,
        step_cost: float = 1.0,
        heuristic: float = 0.0,
    ) -> "SearchNode":
        return SearchNode(
            board=board,
            parent=self,
            move=move,
            depth=self.depth + 1,
            path_cost=self.path_cost + step_cost,
            heuristic=heuristic,
        )

    def __repr__(self) -> str:
        return (
            f"SearchNode(depth={self.depth}, "
            f"path_cost={self.path_cost}, "
            f"heuristic={self.heuristic}, "
            f"move={self.move}, "
            f"state='{self.state_key()}')"
        )