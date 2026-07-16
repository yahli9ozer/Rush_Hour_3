import unittest

from app.parser.puzzle_parser import PuzzleParser


class TestPuzzleParser(unittest.TestCase):
    def test_parse_valid_puzzle(self):
        encoded = "AA...OP..Q.OPXXQ.OP..Q..B...CCB.RRR."
        board = PuzzleParser.parse(encoded)

        self.assertEqual(board.serialize(), encoded)
        self.assertIn("X", board.vehicles)
        self.assertEqual(board.vehicles["X"].row, 2)
        self.assertEqual(board.vehicles["X"].col, 1)
        self.assertEqual(board.vehicles["X"].length, 2)
        self.assertEqual(board.vehicles["X"].orientation, "H")

    def test_parse_invalid_length(self):
        encoded = "AA...OP..Q.OPXXQ.OP..Q..B...CCB.RRR"  # 35 chars

        with self.assertRaises(ValueError):
            PuzzleParser.parse(encoded)

    def test_parse_invalid_character(self):
        encoded = "AA...OP..Q.OPXXQ.OP..Q..B...CCB.RR1."

        with self.assertRaises(ValueError):
            PuzzleParser.parse(encoded)

    def test_parse_missing_target_vehicle(self):
        encoded = "AA...OP..Q.OP..Q.OP..Q..B...CCB.RRR."

        with self.assertRaises(ValueError):
            PuzzleParser.parse(encoded)

    def test_parse_non_contiguous_vehicle_should_fail(self):
        encoded = (
            "A.A..."  # row 0
            "......"  # row 1
            ".XX..."  # row 2
            "......"  # row 3
            "......"  # row 4
            "......"  # row 5
        )

        with self.assertRaises(ValueError):
            PuzzleParser.parse(encoded)


if __name__ == "__main__":
    unittest.main()