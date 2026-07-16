import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from GA.config import build_config
from GA.engine import run_ga
from GA.generator import SetCoverInstance
from GA.parser import parse_instance_file


def test_run_ga():
    parsed = parse_instance_file("scp41.txt")

    instance = SetCoverInstance(
        name=parsed["name"],
        m=parsed["m"],
        n=parsed["n"],
        costs=parsed["costs"],
        sets_to_elements=parsed["sets_to_elements"],
        set_masks=parsed["set_masks"],
        universe_mask=parsed["universe_mask"],
    )

    config = build_config(instance.n, instance.costs)
    config.population_size = 205
    config.max_generations = 10

    result = run_ga(instance, config)

    print("\n--- GA RESULT ---")
    print("generations_run:", result.generations_run)
    print("best fitness:", result.best_chromosome.fitness)
    print("best missing count:", result.best_chromosome.missing_count)
    print("best total cost:", result.best_chromosome.total_cost)
    print("selected sets:", sum(result.best_chromosome.genes))
    print("history:", result.best_fitness_history)

    assert result.generations_run == 10
    assert len(result.best_fitness_history) == 10
    assert result.best_chromosome.missing_count >= 0


if __name__ == "__main__":
    test_run_ga()