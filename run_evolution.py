from __future__ import annotations

from pathlib import Path

from app.evolution.dataset import get_datasets
from app.evolution.engine import EvolutionEngine
from app.evolution.fitness import GEPHeuristicWrapper
from app.solvers.a_star_solver import AStarSolver


def main() -> None:
    print("=========================================")
    print("🧠 Starting GEP Evolution Training")
    print("=========================================\n")

    print("Loading datasets from data/puzzles.txt...")

    try:
        train_boards, test_boards = get_datasets(
            train_size=10
        )

    except Exception as error:
        print(
            f"Error loading datasets: {error}"
        )
        return

    print(
        f"Train set size: {len(train_boards)} boards"
    )

    print(
        f"Test set size: {len(test_boards)} boards\n"
    )

    engine = EvolutionEngine(
        test_boards=train_boards,
        pop_size=30,
        generations=15,
        mutation_rate=0.1,
    )

    best_genome, best_tree = engine.run()

    print("\n=========================================")
    print("Evolution Finished!")
    print("=========================================\n")

    data_dir = Path("data")
    data_dir.mkdir(
        exist_ok=True
    )

    gene_names = [
        gene.__name__
        for gene in best_genome
    ]

    brain_string = ",".join(
        gene_names
    )

    save_path = data_dir / "best_brain.txt"

    with open(
        save_path,
        "w",
        encoding="utf-8",
    ) as file:
        file.write(
            brain_string
        )

    print(
        f"✅ Best brain saved successfully to {save_path}\n"
    )

    print(
        "Testing the BEST heuristic on the unseen test set...\n"
    )

    heuristic = GEPHeuristicWrapper(
        best_tree
    )

    solver = AStarSolver(
        heuristic
    )

    success_count = 0
    total_expanded = 0

    boards_to_test = test_boards[:10]

    for index, board in enumerate(
        boards_to_test
    ):
        result = solver.solve(
            board,
            timeout=10.0,
        )

        if result.success:
            success_count += 1
            total_expanded += result.expanded_nodes

            print(
                f"Test Board {index + 1}: Solved! "
                f"Expanded {result.expanded_nodes} nodes."
            )

        else:
            print(
                f"Test Board {index + 1}: "
                f"Failed (Timeout or max nodes reached)."
            )

    print(
        f"\nFinal Validation Results: "
        f"Solved {success_count}/{len(boards_to_test)}"
    )

    if success_count > 0:
        average_expanded = total_expanded / success_count

        print(
            f"Average nodes expanded per solved board: "
            f"{average_expanded:.2f}"
        )


if __name__ == "__main__":
    main()