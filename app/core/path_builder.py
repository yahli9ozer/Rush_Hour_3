from app.core.board import Board
from app.core.move import Move
from app.core.state import PlaybackStep


class PathBuilder:
    @staticmethod
    def build_playback(initial_board: Board, moves: list[Move]) -> list[PlaybackStep]:
        steps: list[PlaybackStep] = [
            PlaybackStep(step_index=0, board=initial_board, move=None)
        ]

        current_board = initial_board

        for i, move in enumerate(moves, start=1):
            current_board = current_board.apply_move(move)
            steps.append(PlaybackStep(step_index=i, board=current_board, move=move))

        return steps