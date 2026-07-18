import os
import sys
import pickle
from app.evolution.fitness import GEPHeuristicWrapper
from app.evolution.engine import build_tree_from_gep
from app.evolution.primitives import FUNCTIONS, TERMINALS
from app.core.board import Board
from app.solvers.bfs_solver import BFSSolver
from app.solvers.a_star_solver import AStarSolver
from app.solvers.heuristics import BlockingCars, AdvancedBlocking
from app.solvers.dummy_solver import DummySolver
from app.solvers.solver_base import SolverBase
from app.solvers.solver_result import SolverResult

# ==========================================
# AI Heuristic Loaders
# ==========================================
import os
import sys

def get_resource_path(relative_path):
    """
    Get absolute path to resource, works for normal development and for PyInstaller exe.
    """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except AttributeError:
        # Normal Python execution: use the root directory of the project
        # Since this file is in app/solvers/, we go up 3 levels to the root
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    return os.path.join(base_path, relative_path)

def _load_gep_heuristic():
    """Loads the GEP linear genome from disk and builds its tree."""
    filepath = get_resource_path("best_gep_genome.pkl")
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Missing '{filepath}'. Run the evolution training script first.")
    
    with open(filepath, "rb") as f:
        genome = pickle.load(f)
    
    tree = build_tree_from_gep(genome, FUNCTIONS, TERMINALS)
    return GEPHeuristicWrapper(tree)

def _load_classic_gp_heuristic():
    """Loads the Classic GP tree directly from disk."""
    filepath = get_resource_path("best_classic_gp_tree.pkl")
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Missing '{filepath}'. Run the evolution training script first.")
    
    with open(filepath, "rb") as f:
        tree = pickle.load(f)
        
    return GEPHeuristicWrapper(tree)


# ==========================================
# Solver Dispatcher
# ==========================================
class SolverDispatcher:
    
    # The registry maps solver names to their respective classes or factory functions.
    # Lambda functions are used to delay initialization until the solver is actually requested.
    _solver_registry: dict[str, callable] = {
        "Dummy": DummySolver,
        "BFS": BFSSolver,
        "A* (Blocking)": lambda: AStarSolver(BlockingCars()),
        "A* (Advanced Blocking)": lambda: AStarSolver(AdvancedBlocking()),
        "A* (GEP Linear AI)": lambda: AStarSolver(_load_gep_heuristic()),
        "A* (Classic GP Tree AI)": lambda: AStarSolver(_load_classic_gp_heuristic()),
    }

    @classmethod
    def available_solver_names(cls) -> list[str]:
        """Automatically returns all available solver names for the GUI dropdown (alphabetically sorted)."""
        return sorted(cls._solver_registry.keys())

    @classmethod
    def create_solver(cls, solver_name: str) -> SolverBase:
        """Factory method to return initialized solver instances."""
        if solver_name not in cls._solver_registry:
            raise ValueError(f"Unknown solver: {solver_name}")

        # Retrieves the class or lambda function from the registry and executes it
        solver_factory = cls._solver_registry[solver_name]
        return solver_factory()

    @classmethod
    def solve(cls, solver_name: str, board: Board) -> SolverResult:
        """Creates the solver and executes it on the given board."""
        solver = cls.create_solver(solver_name)
        
        # Ensure the solver's name is properly set so it displays correctly in the GUI statistics
        solver.name = solver_name 
        return solver.solve(board)

    @classmethod
    def register_solver(cls, solver_class: type[SolverBase]) -> None:
        """Allows dynamic registration of new solvers into the dispatcher."""
        cls._solver_registry[solver_class.name] = solver_class