import time
import sys
import os
import random
import pickle

from app.evolution.engine import EvolutionEngine
from app.evolution.classic_gp_engine import ClassicGPEngine
from app.solvers.a_star_solver import AStarSolver
from app.evolution.fitness import GEPHeuristicWrapper
from app.evolution.dataset import get_datasets

def evaluate_on_test_set(tree, boards_to_test, original_indices, algorithm_name="Unknown"):
    """
    Runs the A* algorithm using the generated heuristic tree on the test boards.
    Prints progress during the run and returns summary stats + detailed results.
    """
    if tree is None:
        return 0, float('inf'), []
        
    heuristic = GEPHeuristicWrapper(tree)
    solver = AStarSolver(heuristic)
    
    success_count = 0
    total_expanded = 0
    detailed_results = []
    
    print(f"\n--- Evaluating {algorithm_name} on Test Set ---")
    
    for board, orig_idx in zip(boards_to_test, original_indices):
        # Slightly increased timeout to 15.0 for the test set 
        # to give hard boards a fair chance to be solved.
        result = solver.solve(board, timeout=15.0)
        
        if result.success:
            success_count += 1
            total_expanded += result.expanded_nodes
            print(f"Board #{orig_idx:02d} (Original): Solved! Expanded {result.expanded_nodes} nodes.")
            detailed_results.append((orig_idx, "Solved", result.expanded_nodes))
        else:
            print(f"Board #{orig_idx:02d} (Original): Failed/Timeout.")
            detailed_results.append((orig_idx, "Failed", "N/A"))
            
    avg_expanded = (total_expanded / success_count) if success_count > 0 else float('inf')
    return success_count, avg_expanded, detailed_results, len(boards_to_test)

def main():
    print("=========================================")
    print("  GP vs GEP Comparative Benchmark (FULL)")
    print("=========================================\n")
    
    # 1. Load data
    print("Loading datasets from data/puzzles.txt...")
    train_temp, test_temp = get_datasets(train_size=10) 
    all_boards = train_temp + test_temp
    
    # Attach original 1-based index to each board so we know exactly which is which
    all_boards_with_indices = list(enumerate(all_boards, start=1))
    
    # Shuffle with a fixed seed for total reproducibility
    random.seed(42)
    random.shuffle(all_boards_with_indices)
    
    # Split: 10 for training (mixed difficulties), the rest for testing
    train_with_indices = all_boards_with_indices[:10]
    test_with_indices = all_boards_with_indices[10:]
    
    train_boards = [b for idx, b in train_with_indices]
    train_indices = [idx for idx, b in train_with_indices]
    
    # We will test on 10 random unseen boards for a robust average
    test_subset_with_indices = test_with_indices[:10]
    boards_to_test = [b for idx, b in test_subset_with_indices]
    test_indices = [idx for idx, b in test_subset_with_indices]
    
    print(f"Randomized Train set size: {len(train_boards)} boards")
    print(f"Training on original board numbers: {sorted(train_indices)}")
    print(f"Testing on original board numbers:  {sorted(test_indices)}\n")
    
    # Full Laboratory Parameters
    POP_SIZE = 30
    GENERATIONS = 15
    
    # ==========================================
    # 1. Classic GP (Genetic Programming) Run
    # ==========================================
    print("\n>>> Starting Classic GP Run...")
    gp_engine = ClassicGPEngine(
        test_boards=train_boards, 
        pop_size=POP_SIZE, 
        generations=GENERATIONS,
        mutation_rate=0.1
    )
    
    start_time_gp = time.time()
    _, best_gp_tree = gp_engine.run()
    end_time_gp = time.time()
    
    gp_train_time = end_time_gp - start_time_gp
    gp_tree_size = best_gp_tree.size() if best_gp_tree else 0
    
    gp_success, gp_avg_nodes, gp_details, num_tested = evaluate_on_test_set(
        best_gp_tree, boards_to_test, test_indices, "Classic GP"
    )

    # ==========================================
    # 2. GEP (Gene Expression Programming) Run
    # ==========================================
    print("\n>>> Starting GEP Run...")
    gep_engine = EvolutionEngine(
        test_boards=train_boards, 
        pop_size=POP_SIZE, 
        generations=GENERATIONS,
        mutation_rate=0.1
    )
    
    start_time_gep = time.time()
    best_gep_genome, best_gep_tree = gep_engine.run()
    end_time_gep = time.time()
    
    gep_train_time = end_time_gep - start_time_gep
    gep_tree_size = best_gep_tree.get_size() if hasattr(best_gep_tree, 'get_size') else len(best_gep_genome)
    
    gep_success, gep_avg_nodes, gep_details, _ = evaluate_on_test_set(
        best_gep_tree, boards_to_test, test_indices, "GEP"
    )

    # ==========================================
    # Print Detailed Board-by-Board Results
    # ==========================================
    print("\n\n===========================================================")
    print("               DETAILED TEST BOARDS RESULTS                ")
    print("===========================================================")
    print(f"{'Orig Board #':<12} | {'GEP (Nodes)':<22} | {'Classic GP (Nodes)':<22}")
    print("-" * 61)
    for i in range(num_tested):
        orig_idx = test_indices[i]
        gep_res = f"{gep_details[i][1]} ({gep_details[i][2]})" if gep_details and len(gep_details) > i else "N/A"
        gp_res = f"{gp_details[i][1]} ({gp_details[i][2]})" if gp_details and len(gp_details) > i else "N/A"
        print(f"Board {orig_idx:<6} | {gep_res:<22} | {gp_res:<22}")

    # ==========================================
    # Print Final Summary Comparison Table
    # ==========================================
    print("\n\n===========================================================")
    print("                 FINAL BENCHMARK SUMMARY                   ")
    print("===========================================================")
    print(f"{'Metric':<30} | {'GEP (Linear)':<15} | {'Classic GP (Tree)':<15}")
    print("-" * 65)
    print(f"{'1. Training Time (seconds)':<30} | {gep_train_time:<15.2f} | {gp_train_time:<15.2f}")
    print(f"{'2. Final Tree Complexity':<30} | {gep_tree_size:<15} | {gp_tree_size:<15}")
    print(f"{'3. Test Set Success Rate':<30} | {gep_success}/{num_tested:<12} | {gp_success}/{num_tested:<12}")
    print(f"{'4. Avg Expanded Nodes (Test)':<30} | {gep_avg_nodes:<15.2f} | {gp_avg_nodes:<15.2f}")
    print("===========================================================\n")


    # ==========================================
    # Save Models for GUI Usage
    # ==========================================
    print("\nSaving best heuristic models for GUI...")
    
    # Save the classic GP tree
    with open("best_classic_gp.pkl", "wb") as f:
        pickle.dump(best_gp_tree, f)
        
    # Save the GEP genome (genomes are safer to serialize than trees)
    with open("best_gep_genome.pkl", "wb") as f:
        pickle.dump(best_gep_genome, f)
        
    print("Success! Saved 'best_classic_gp.pkl' and 'best_gep_genome.pkl'.")
    print("You can now load these files directly into the GUI solver.")

if __name__ == "__main__":
    main()