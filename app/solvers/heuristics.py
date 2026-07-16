from abc import ABC, abstractmethod

class Heuristic(ABC):
    def __init__(self):
        self.total_h_value = 0
        self.calls_count = 0

    @abstractmethod
    def estimate(self, board) -> int:
        pass

    def get_average(self) -> float:
        return self.total_h_value / self.calls_count if self.calls_count > 0 else 0

class BlockingCars(Heuristic):
    """Informed Heuristic: Blocking Cars.
Counts the number of vehicles directly blocking the target car 'X' on row 3."""
    def estimate(self, board) -> int:
        
        grid = board.occupancy_grid()
        target_row = grid[2]  # assuming target car is always in row 3

        #find the rightmost position of the target car
        x_indeces = [i for i, cell in enumerate(target_row) if cell == 'X']
        if not x_indeces:
            return 0  # target car not found, should not happen in valid boards
        rightmost_x = max(x_indeces)
        # count blocking cars to the right of the target car
        blocking_cars = set()
        for i in range(rightmost_x + 1, len(target_row)):
            if target_row[i] is not None and target_row[i] != '.':
                blocking_cars.add(target_row[i])
        h_val = len(blocking_cars)

        #update for statistics
        self.total_h_value += h_val
        self.calls_count += 1

        return h_val

class AdvancedBlocking(Heuristic):
    """
    Informed Heuristic: Blocked-Blocker.
    Counts vehicles blocking 'X' on row 3, adding a penalty if those
    blocking vehicles are themselves trapped vertically.
    """
    def estimate(self, board) -> int:
        grid = board.occupancy_grid()  # Using your Board's grid method
        row_3 = grid[2]                # Index 2 is the 3rd row (exit path)
        
        # 1. Locate the target vehicle 'X'
        x_indices = [i for i, char in enumerate(row_3) if char == 'X']
        if not x_indices:
            return 0
        
        rightmost_x = max(x_indices)
        blocking_vehicles = set()
        
        # 2. Identify direct blockers in front of 'X'
        for i in range(rightmost_x + 1, 6):
            if row_3[i] is not None and row_3[i] != '.':
                blocking_vehicles.add(row_3[i])
        
        # Initial h value is the count of direct blockers
        h_val = len(blocking_vehicles)
        
        # 3. Check 'Blockers of Blockers' (vertical mobility)
        for vid in blocking_vehicles:
            vehicle = board.get_vehicle(vid)
            
            can_move_up = False
            can_move_down = False
            
            # Check if there is an empty cell directly above the vehicle
            if vehicle.row > 0:
                cell_above = grid[vehicle.row - 1][vehicle.col]
                if cell_above is None or cell_above == '.':
                    can_move_up = True
            
            # Check if there is an empty cell directly below the vehicle
            if vehicle.row + vehicle.length < 6:
                cell_below = grid[vehicle.row + vehicle.length][vehicle.col]
                if cell_below is None or cell_below == '.':
                    can_move_down = True
            
            # Penalty: If the blocker is stuck from both ends, it's 'harder' to solve.
            # We add 1 to the heuristic because at least one other move is required 
            # to clear the path for THIS blocker.
            if not can_move_up and not can_move_down:
                h_val += 1
        
        # Update statistics for the final report
        self.total_h_value += h_val
        self.calls_count += 1
        
        return h_val