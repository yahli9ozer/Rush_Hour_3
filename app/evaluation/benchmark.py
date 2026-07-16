import time

class BatchEvaluator:
    """
    Minimalist engine to run multiple solvers across a puzzle set.
    No CSVs, no graphs, just pure execution.
    """
    def __init__(self, puzzles, solvers, timeout=30.0):
        self.puzzles = puzzles
        self.solvers = solvers
        self.timeout = timeout

    def run_all(self):
        """
        Runs every solver on every puzzle.
        Returns a list of dictionaries containing raw stats.
        """
        from app.parser.puzzle_parser import PuzzleParser
        all_results = []
        
        for p_idx, puzzle_str in enumerate(self.puzzles):
            puzzle_id = p_idx + 1
            board = PuzzleParser.parse(puzzle_str)
            
            # Category logic based on index
            category = 'BEGINNER' if puzzle_id <= 10 else 'INTERMEDIATE' if puzzle_id <= 25 else 'ADVANCED'

            for solver in self.solvers:
                start_t = time.time()
                
                # Execution to completion to gather full stats
                solution = solver.solve(board, timeout=999999.0) 
                
                duration_ms = (time.time() - start_t) * 1000
                is_timeout = duration_ms > (self.timeout * 1000)

                # Collecting the raw numbers only
                res_dict = {
                    'Problem': puzzle_id,
                    'Category': category,
                    'Solver': solver.name,
                    'Time_ms': round(duration_ms, 2),
                    'Success': 'Y' if (solution.success and not is_timeout) else 'N',
                    'N': solution.expanded_nodes, #
                    'd': len(solution.moves) if solution.moves else 0,
                    'avg_h': getattr(solution, 'avg_h', 0),
                    'min_d': getattr(solution, 'min_depth', 0),
                    'avg_d': getattr(solution, 'avg_depth', 0),
                    'max_d': getattr(solution, 'max_depth', 0)
                }
                all_results.append(res_dict)

        return all_results