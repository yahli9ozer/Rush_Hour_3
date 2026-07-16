import os
from app.evolution.primitives import FUNCTIONS, TERMINALS
from app.evolution.trees import build_tree_from_gep
from app.evolution.fitness import GEPHeuristicWrapper

class EvolvedHeuristic:
    """
    Loads a saved GEP genome from disk, rebuilds the expression tree, 
    and acts as a standard heuristic for the A* Solver.
    """
    def __init__(self, filepath="data/best_brain.txt"):
        self.filepath = filepath
        self.tree_wrapper = self._load_and_build(filepath)

    def estimate(self, board) -> float:
        # If no brain file was found, fallback to 0 (acts like BFS)
        if not self.tree_wrapper:
            return 0.0
            
        return self.tree_wrapper.estimate(board)

    def _load_and_build(self, filepath):
        if not os.path.exists(filepath):
            print(f"Warning: Evolved brain file not found at {filepath}")
            return None
            
        # Create a dictionary to map string names back to actual python functions
        # e.g., "distance_to_exit" -> <function distance_to_exit>
        all_primitives = FUNCTIONS + TERMINALS
        gene_map = {func.__name__: func for func in all_primitives}
        
        with open(filepath, "r") as f:
            content = f.read().strip()
            
        if not content:
            return None
            
        # Reconstruct the genome list
        gene_names = content.split(",")
        genome = [gene_map[name] for name in gene_names if name in gene_map]
        
        # Build the tree using our GEP parser
        tree = build_tree_from_gep(genome, FUNCTIONS, TERMINALS)
        
        # Wrap it so it handles negative values correctly (h(n) >= 0)
        return GEPHeuristicWrapper(tree)