from collections import deque
import time

from app.core.board import Board
from app.core.path_builder import PathBuilder
from app.solvers.search_node import SearchNode
from app.solvers.solver_base import SolverBase
from app.solvers.solver_result import SolverResult

class BFSSolver(SolverBase):
    """
    Uninformed search algorithm (BFS) for the Rush Hour puzzle[cite: 54].
    Required for comparison against informed search algorithms[cite: 54].
    """
    name = "BFS (Uninformed)"

    def solve(self, initial_board: Board, timeout: float = 30.0) -> SolverResult:
        """
        Executes BFS search with a fixed maximum time limit[cite: 33].
        Returns a SolverResult containing statistics for the lab report[cite: 35, 41].
        """
        start_time = time.perf_counter()
        root = SearchNode.root(initial_board)

        # 1. Early exit if the board is already solved
        if initial_board.is_goal():
            return self._build_success_result(
                root, initial_board, time.perf_counter() - start_time, 
                expanded_nodes=0, generated_nodes=0, memory_estimate=1,
                message="Initial board is already solved."
            )

        # 2. Initialize search structures
        queue = deque([root])
        visited = {root.state_key()} # Efficient state tracking [cite: 50]
        
        # 3. Statistical counters [cite: 37, 39, 41]
        expanded_nodes = 0
        generated_nodes = 0
        total_depth_sum = 0
        max_depth = 0
        min_depth = 0 
        goal_node = None

        # 4. Search Loop
        while queue:
            current = queue.popleft()
            expanded_nodes += 1 # Tracking N (Nodes expanded) [cite: 37, 41]
            min_depth = current.depth # BFS expands level-by-level 

            # Requirement: Check if the time limit has been exceeded [cite: 33]
            if (time.perf_counter() - start_time) > timeout:
                return SolverResult(
                    solver_name=self.name,
                    success=False,
                    message="FAILED: Timeout reached", # Required "FAILED" status 
                    runtime_sec=time.perf_counter() - start_time,
                    expanded_nodes=expanded_nodes,
                    generated_nodes=generated_nodes,
                    min_depth=min_depth,
                    max_depth=max_depth,
                    avg_depth=total_depth_sum / generated_nodes if generated_nodes > 0 else 0
                )

            # 5. Node Expansion
            for move, next_board in current.board.get_successors():
                key = next_board.serialize()

                if key not in visited:
                    child = current.child(next_board, move)
                    visited.add(key)
                    queue.append(child)
                    
                    # Update Depth and Generation stats 
                    generated_nodes += 1
                    total_depth_sum += child.depth
                    max_depth = max(max_depth, child.depth)

                    # Optimization: Check goal during generation
                    if next_board.is_goal():
                        goal_node = child
                        break
            
            if goal_node:
                break

        # 6. Finalize Results
        runtime = time.perf_counter() - start_time
        avg_depth = total_depth_sum / generated_nodes if generated_nodes > 0 else 0
        memory = len(queue) + len(visited)

        if goal_node:
            result = self._build_success_result(
                goal_node, initial_board, runtime, expanded_nodes, generated_nodes, memory
            )
            # Assign depth metrics for the results table [cite: 41, 42]
            result.min_depth = min_depth
            result.max_depth = max_depth
            result.avg_depth = avg_depth
            return result

        return self._build_failure_result(runtime, expanded_nodes, generated_nodes, memory)

    def _build_success_result(self, goal_node, initial_board, runtime_sec, 
                              expanded_nodes, generated_nodes, memory_estimate, 
                              message="Solution found."):
        """Helper to package successful results for the BatchEvaluator."""
        moves = goal_node.extract_moves()
        return SolverResult(
            solver_name=self.name,
            success=True,
            moves=moves,
            playback_steps=PathBuilder.build_playback(initial_board, moves),
            runtime_sec=runtime_sec,
            expanded_nodes=expanded_nodes,
            generated_nodes=generated_nodes,
            memory_estimate=memory_estimate,
            message=message
        )

    def _build_failure_result(self, runtime_sec, expanded_nodes, generated_nodes, 
                              memory_estimate):
        """Helper to package failure results."""
        return SolverResult(
            solver_name=self.name,
            success=False,
            runtime_sec=runtime_sec,
            expanded_nodes=expanded_nodes,
            generated_nodes=generated_nodes,
            memory_estimate=memory_estimate,
            message="No solution found."
        )