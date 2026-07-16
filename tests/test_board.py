import unittest

from app.core.move import Move
from app.parser.puzzle_parser import PuzzleParser


class TestBoard(unittest.TestCase):
    def setUp(self):
        self.encoded = "AA...OP..Q.OPXXQ.OP..Q..B...CCB.RRR."
        self.board = PuzzleParser.parse(self.encoded)

    def test_serialize_round_trip(self):
        self.assertEqual(self.board.serialize(), self.encoded)

    def test_goal_false_initially(self):
        self.assertFalse(self.board.is_goal())

    def test_legal_moves_exist(self):
        moves = self.board.get_legal_moves()
        move_strings = {str(m) for m in moves}

        expected = {
            "AR1",
            "AR2",
            "AR3",
            "OD1",
            "QU1",
            "QD1",
            "CL1",
            "CL2",
            "CL3",
            "RL1",
            "RR1",
        }

        self.assertEqual(move_strings, expected)

    def test_apply_legal_move(self):
        next_board = self.board.apply_move(Move("A", 1, "R"))

        expected = (
            ".AA..O"
            "P..Q.O"
            "PXXQ.O"
            "P..Q.."
            "B...CC"
            "B.RRR."
        )

        self.assertEqual(next_board.serialize(), expected)

    def test_apply_illegal_move_should_fail(self):
        with self.assertRaises(ValueError):
            self.board.apply_move(Move("X", 1, "R"))

    def test_successors_match_legal_moves_count(self):
        moves = self.board.get_legal_moves()
        successors = self.board.get_successors()

        self.assertEqual(len(successors), len(moves))

    def test_successor_boards_are_unique(self):
        successors = self.board.get_successors()
        serialized = [board.serialize() for _, board in successors]

        self.assertEqual(len(serialized), len(set(serialized)))

    def test_target_edge_is_not_goal_yet(self):
        edge_board = PuzzleParser.parse(
            "......"
            "......"
            "....XX"
            "......"
            "......"
            "......"
        )
        self.assertFalse(edge_board.is_goal())
        self.assertIn("XR1", {str(m) for m in edge_board.get_legal_moves()})

    def test_exit_move_solves_board(self):
        edge_board = PuzzleParser.parse(
            "......"
            "......"
            "....XX"
            "......"
            "......"
            "......"
        )

        solved_board = edge_board.apply_move(Move("X", 1, "R"))

        self.assertTrue(solved_board.is_goal())
        self.assertEqual(solved_board.get_legal_moves(), [])


if __name__ == "__main__":
    unittest.main()