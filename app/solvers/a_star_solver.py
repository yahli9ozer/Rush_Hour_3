import heapq
import time
from app.core.board import Board
from app.solvers.solver_base import SolverBase
from app.solvers.solver_result import SolverResult
from app.solvers.search_node import SearchNode
from app.core.path_builder import PathBuilder

class AStarSolver(SolverBase):
    def __init__(self, heuristic_func):
        self.heuristic = heuristic_func
        self.name = f"A* ({self.heuristic.__class__.__name__})"

    def solve(self, initial_board: Board, timeout: float = 30.0) -> SolverResult:
        """
        Solves the puzzle using A* search.
        Calculates Min depth from the Frontier (open_list) to show real cutoff depth.
        """
        start_time = time.perf_counter()
        
        h_start = self.heuristic.estimate(initial_board)
        root = SearchNode.root(initial_board)
        
        # open_list: (f, g, tie_breaker, node)
        count = 0  
        open_list = [(h_start, 0, count, root)]
        visited = {initial_board.serialize(): 0}
        
        expanded_nodes = 0
        generated_nodes = 1
        total_h_sum = h_start
        h_activations = 1
        total_depth_sum = 0
        max_depth = 0 

        while open_list:
            # 1. Check time limit
            if (time.perf_counter() - start_time) > timeout:
                return self._create_result(
                    success=False, message="FAILED: Timeout reached",
                    runtime=time.perf_counter() - start_time,
                    expanded=expanded_nodes, generated=generated_nodes,
                    total_h=total_h_sum, h_count=h_activations,
                    total_d=total_depth_sum, max_d=max_depth,
                    open_list=open_list, visited=visited
                )

            f, g, _, current_node = heapq.heappop(open_list)
            expanded_nodes += 1
            total_depth_sum += current_node.depth

            # 2. Goal Test
            if current_node.board.is_goal():
                end_time = time.perf_counter()
                path_moves = current_node.extract_moves()
                playback_steps = PathBuilder.build_playback(initial_board, path_moves)
                
                return self._create_result(
                    success=True, message="Solution found.",
                    runtime=end_time - start_time,
                    expanded=expanded_nodes, generated=generated_nodes,
                    total_h=total_h_sum, h_count=h_activations,
                    total_d=total_depth_sum, max_d=max_depth,
                    open_list=open_list, visited=visited,
                    moves=path_moves, steps=playback_steps
                )
        
            # 3. Node Expansion (Successors)
            for move, next_board in current_node.board.get_successors():
                state_key = next_board.serialize()
                new_g = g + 1 
                
                if state_key not in visited or new_g < visited[state_key]:
                    visited[state_key] = new_g
                    generated_nodes += 1
                    count += 1
                    
                    h_val = self.heuristic.estimate(next_board)
                    total_h_sum += h_val
                    h_activations += 1
                    
                    child_node = current_node.child(next_board, move)
                    
                    # Update max depth for every generated node (shows how deep the look-ahead reached)
                    if child_node.depth > max_depth:
                        max_depth = child_node.depth
                    
                    new_f = new_g + h_val
                    heapq.heappush(open_list, (new_f, new_g, count, child_node))

        # 4. Search space exhausted
        return self._create_result(
            success=False, message="No solution found.",
            runtime=time.perf_counter() - start_time,
            expanded=expanded_nodes, generated=generated_nodes,
            total_h=total_h_sum, h_count=h_activations,
            total_d=total_depth_sum, max_d=max_depth,
            open_list=open_list, visited=visited
        )

    def _create_result(self, success, message, runtime, expanded, generated, 
                       total_h, h_count, total_d, max_d, open_list, visited,
                       moves=None, steps=None):
        """Helper function to build SolverResult and calculate minimum depth from the Frontier."""
        
        # Calculate actual Min depth: the shallowest depth in the open list (the Frontier).
        # This represents the minimum depth where a cutoff occurred.
        if open_list:
            # The g-value (depth) is located at index 1 of the heap tuple.
            actual_min_d = min(item[1] for item in open_list)
        else:
            actual_min_d = 0

        res = SolverResult(
            solver_name=self.name,
            success=success,
            moves=moves or [],
            playback_steps=steps or [],
            runtime_sec=runtime,
            expanded_nodes=expanded,
            generated_nodes=generated,
            memory_estimate=(len(open_list) + len(visited)),
            message=message
        )
        
        res.avg_h = total_h / h_count if h_count > 0 else 0
        res.max_depth = max_d
        res.min_depth = actual_min_d
        res.avg_depth = total_d / expanded if expanded > 0 else 0
        return res