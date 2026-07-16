import os
from app.evolution.dataset import get_datasets
from app.evolution.engine import EvolutionEngine
from app.solvers.a_star_solver import AStarSolver
from app.evolution.fitness import GEPHeuristicWrapper

def main():
    print("=========================================")
    print("🧠 Starting GEP Evolution Training")
    print("=========================================\n")

    # 1. Load data using your existing PuzzleRepository and PuzzleParser
    print("Loading datasets from data/puzzles.txt...")
    try:
        # Taking 5 boards for training, the remaining 35 for testing
        train_boards, test_boards = get_datasets(train_size=10)
    except Exception as e:
        print(f"Error loading datasets: {e}")
        return
    
    print(f"Train set size: {len(train_boards)} boards")
    print(f"Test set size: {len(test_boards)} boards\n")
    
    # 2. Run the Evolution Engine
    # pop_size=30 and generations=15 is a good baseline for relatively quick training
    engine = EvolutionEngine(
        test_boards=train_boards, 
        pop_size=30, 
        generations=15, 
        mutation_rate=0.1
    )
    
    # NOTE: Ensure engine.run() returns BOTH best_genome (list) and best_tree (TreeNode)
    best_genome, best_tree = engine.run()
    
    print("\n=========================================")
    print("Evolution Finished!")
    print("=========================================\n")
    
    # 3. Save the Evolved Brain to Disk
    # Create the data directory if it doesn't exist
    os.makedirs("data", exist_ok=True)
    
    # Extract function/terminal names from the genome list
    gene_names = [gene.__name__ for gene in best_genome]
    brain_string = ",".join(gene_names)
    
    save_path = "data/best_brain.txt"
    with open(save_path, "w") as f:
        f.write(brain_string)
        
    print(f"✅ Best brain saved successfully to {save_path}\n")
    
    # 4. Test Phase (Validation against unseen boards)
    print("Testing the BEST heuristic on the unseen test set...\n")
    
    heuristic = GEPHeuristicWrapper(best_tree)
    solver = AStarSolver(heuristic)
    
    success_count = 0
    total_expanded = 0
    
    # Test on a small subset (e.g., first 10 test boards) so we don't wait forever
    boards_to_test = test_boards[:10]
    
    for i, board in enumerate(boards_to_test):
        # We give a slightly generous timeout for validation
        result = solver.solve(board, timeout=10.0)
        
        if result.success:
            success_count += 1
            total_expanded += result.expanded_nodes
            print(f"Test Board {i+1}: Solved! Expanded {result.expanded_nodes} nodes.")
        else:
            print(f"Test Board {i+1}: Failed (Timeout or max nodes reached).")
            
    print(f"\nFinal Validation Results: Solved {success_count}/{len(boards_to_test)}")
    if success_count > 0:
        print(f"Average nodes expanded per solved board: {total_expanded / success_count:.2f}")

if __name__ == "__main__":
    main()