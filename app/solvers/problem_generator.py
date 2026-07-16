import random
import heapq
from itertools import count
from typing import Tuple

from app.core.board import Board
from app.core.vehicle import Vehicle
from app.core.constants import BOARD_SIZE, TARGET_VEHICLE_ID, HORIZONTAL, VERTICAL
from app.solvers.bfs_solver import BFSSolver

class ProblemGenerator:
    def __init__(self):
        self.solver = BFSSolver()

    def generate(self, desired_depth: int, max_attempts: int = 200) -> Tuple[str, int]:
        """
        'Jolt' Fast-Strike generator. 
        Sacrifices smart heuristics for pure computational speed.
        Returns a tuple: (serialized_board_string, actual_depth_achieved)
        """
        print(f"\n⚡ --- Jolt Fast-Strike Generator: Target {desired_depth} Moves --- ⚡")
        tie_breaker = count()
        best_overall_board = None
        best_overall_depth = -1

        for attempt in range(max_attempts):
            print(f"  [Attempt {attempt+1}] Throwing Jolt Seed...", end="\r")
            
            goal_board = self._create_jolt_seed(attempt)
            # Pure BFS: Search depth is based on distance from the goal (backwards)
            pq = [(-0, next(tie_breaker), 0, goal_board)]
            visited = {goal_board.serialize()}
            
            states_explored = 0
            max_states_in_attempt = 3000 # Performance-optimized threshold

            while pq and states_explored < max_states_in_attempt:
                _, _, back_depth, curr_board = heapq.heappop(pq)
                states_explored += 1

                if states_explored % 50 == 0:
                    print(f"  [Attempt {attempt+1}] Scanned: {states_explored}/{max_states_in_attempt} | Best: {best_overall_depth}  ", end="\r")

                if states_explored % 300 == 0:
                    # Quick 0.5s verification. If a board is quality, it solves quickly.
                    result = self.solver.solve(curr_board, timeout=0.5)
                    
                    if result.success:
                        true_depth = len(result.playback_steps) - 1
                        
                        if true_depth > best_overall_depth:
                            best_overall_depth = true_depth
                            best_overall_board = curr_board
                            print(f"\n    ⭐ New Deepest: {true_depth} (Attempt {attempt+1}, State {states_explored})")
                            
                            # Extend exploration for promising deep branches
                            max_states_in_attempt += 1500 

                        if true_depth >= desired_depth:
                            steps_to_skip = true_depth - desired_depth
                            target_step = result.playback_steps[steps_to_skip]
                            final_board = self._extract_board_from_step(target_step)
                            print(f"\n✅ SUCCESS! Jolt generated exactly {desired_depth} moves.")
                            return final_board.serialize(), desired_depth

                successors = list(curr_board.get_successors())
                
                if not successors and states_explored == 1:
                    break # Skip dead-end seeds immediately
                
                random.shuffle(successors) 
                
                for _, next_board in successors:
                    ser = next_board.serialize()
                    if ser not in visited:
                        visited.add(ser)
                        # Push to priority queue based on depth (Reverse BFS)
                        heapq.heappush(pq, (-(back_depth + 1), next(tie_breaker), back_depth + 1, next_board))

        print(f"\n⚠️ Search ended. Returning best found: {best_overall_depth} moves.")
        if best_overall_board:
            return best_overall_board.serialize(), best_overall_depth
        return "Failed", 0


    def _create_jolt_seed(self, attempt_num: int) -> Board:
        """
        Creates a 'Solved' board state with strategic blocking.
        This serves as the root for the reverse search.
        """
        vehicles_dict = {}
        occupied = set()
        car_ids = [chr(i) for i in range(ord('A'), ord('L'))]
        truck_ids = [chr(i) for i in range(ord('O'), ord('U'))]
        random.shuffle(car_ids)
        random.shuffle(truck_ids)

        def add_v(r, c, length, orientation, vid=None):
            cells = [(r+i, c) for i in range(length)] if orientation == VERTICAL else [(r, c+i) for i in range(length)]
            
            # Rigorous check for board bounds and overlaps
            if any(row < 0 or row >= BOARD_SIZE or col < 0 or col >= BOARD_SIZE or (row, col) in occupied for row, col in cells):
                return False
            if not vid:
                pool = car_ids if length == 2 else truck_ids
                if not pool: return False
                vid = pool.pop()
            vehicles_dict[vid] = Vehicle(vid, r, c, length, orientation)
            occupied.update(cells)
            return True

        # --- 1. Target Vehicle (X) - Must be placed first! ---
        # Placed at (2, 4) and (2, 5). This represents the solved state.
        add_v(2, 4, 2, HORIZONTAL, TARGET_VEHICLE_ID)

        # --- 2. Strategic Blocking Chains (No overlaps) ---
        # Blocker A: Vertical truck on the left (prepares future blockage)
        add_v(0, 0, 3, VERTICAL) 
        
        # Blocker B: Horizontal vehicle below the red target car
        add_v(3, 4, 2, HORIZONTAL) 
        
        # Blocker C: Vertical truck in Column 3 (Adjacent to target car path)
        add_v(0, 3, 3, VERTICAL)

        # Blocker D: Horizontal vehicle in Row 0
        add_v(0, 1, 2, HORIZONTAL)

        # --- 3. Peripheral Fortifications ---
        add_v(4, 0, 2, HORIZONTAL) # Bottom-left corner
        add_v(1, 1, 2, VERTICAL)   # Center-left
        add_v(4, 2, 2, VERTICAL)   # Blocks lower passage

        # --- 4. Cautious Random Filling ---
        # Goal: Reach 11 total vehicles without 'suffocating' the board
        target_count = 11
        attempts = 0
        while len(vehicles_dict) < target_count and attempts < 150:
            attempts += 1
            r, c = random.randint(0, 5), random.randint(0, 5)
            
            # Crucial: Do not block Row 2 to the left of the target car.
            # This is the 'retreat path' needed for deep complexity!
            if r == 2: continue 
            
            l = random.choice([2, 3])
            o = random.choice([HORIZONTAL, VERTICAL])
            add_v(r, c, l, o)

        return Board(vehicles=vehicles_dict)

    def _extract_board_from_step(self, step):
        """Helper to extract the Board object from various step representations."""
        for attr in ['board', 'state', '_board', '_state']:
            if hasattr(step, attr): return getattr(step, attr)
        return step