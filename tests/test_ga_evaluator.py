import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from GA.config import build_config
from GA.evaluator import evaluate_chromosome
from GA.generator import Chromosome, SetCoverInstance
from GA.parser import parse_instance_file


def test_evaluate_chromosome_basic():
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

    genes = [0] * instance.n
    genes[90] = 1   # set 91 in file
    genes[213] = 1  # set 214 in file

    chromosome = Chromosome(genes=genes)
    evaluate_chromosome(chromosome, instance, config)

    print("\n--- CHROMOSOME EVALUATION ---")
    print("selected sets:", [i for i, g in enumerate(chromosome.genes) if g == 1][:10])
    print("total_cost:", chromosome.total_cost)
    print("covered count:", chromosome.covered_mask.bit_count())
    print("missing_count:", chromosome.missing_count)
    print("fitness:", chromosome.fitness)

    assert chromosome.total_cost == instance.costs[90] + instance.costs[213]
    assert chromosome.missing_count >= 0
    assert chromosome.covered_mask >= 0


if __name__ == "__main__":
    test_evaluate_chromosome_basic()