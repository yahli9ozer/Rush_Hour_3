from app.core.constants import BOARD_SIZE, TARGET_VEHICLE_ID

# ==========================================
# Functions (Mathematical Operators)
# ==========================================

def add(x, y):
    return x + y

def sub(x, y):
    return x - y

def mul(x, y):
    return x * y

def protected_div(x, y):
    """Division that returns 1 instead of crashing on divide by zero."""
    if y == 0:
        return 1.0
    return x / y

# ==========================================
# Terminals (Features)
# ==========================================

def distance_to_exit(board):
    """
    Returns the distance from the red car's right-most edge to the exit.
    """
    target = board.get_vehicle(TARGET_VEHICLE_ID)
    # The right edge of the target vehicle is at col + length.
    # The exit is at BOARD_SIZE.
    return BOARD_SIZE - (target.col + target.length)

def blocking_cars_count(board):
    """
    Returns the number of vehicles directly blocking the red car's path to the exit.
    """
    target = board.get_vehicle(TARGET_VEHICLE_ID)
    grid = board.occupancy_grid()
    
    count = 0
    # Scan the row directly to the right of the target vehicle
    for c in range(target.col + target.length, BOARD_SIZE):
        if grid[target.row][c] is not None:
            count += 1
            
    return count

def free_spaces_count(board):
    """
    Returns the total number of empty cells on the board.
    """
    grid = board.occupancy_grid()
    # Count cells that are None
    count = sum(1 for row in grid for cell in row if cell is None)
    return count

def secondary_blockers_count(board):
    """
    Counts how many vehicles or borders are blocking the mobility of the 
    direct blockers of the target car. This gives the algorithm "depth perception".
    """
    target = board.get_vehicle(TARGET_VEHICLE_ID)
    grid = board.occupancy_grid()
    
    secondary_count = 0
    direct_blockers = set()
    
    # 1. Identify direct blockers (cars in the target car's path)
    for c in range(target.col + target.length, BOARD_SIZE):
        vid = grid[target.row][c]
        if vid is not None:
            direct_blockers.add(vid)
            
    # 2. Check the mobility of these direct blockers
    for vid in direct_blockers:
        blocker = board.get_vehicle(vid)
        
        # Most direct blockers are vertical cars crossing the red car's horizontal path.
        # We check the cells immediately above and below them.
        
        # Check if blocked from moving UP (either board edge or another car)
        if blocker.row == 0 or grid[blocker.row - 1][blocker.col] is not None:
            secondary_count += 1
            
        # Check if blocked from moving DOWN
        bottom_edge = blocker.row + blocker.length
        if bottom_edge >= BOARD_SIZE or grid[bottom_edge][blocker.col] is not None:
            secondary_count += 1
            
    return secondary_count

# ==========================================
# Exports
# ==========================================

# Lists to easily pass to our GEP engine later
FUNCTIONS = [add, sub, mul, protected_div]
TERMINALS = [distance_to_exit, blocking_cars_count, free_spaces_count, secondary_blockers_count]