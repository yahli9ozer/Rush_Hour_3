from __future__ import annotations

import time
from dataclasses import dataclass

from GA.config import GAConfig
from GA.evaluator import evaluate_chromosome
from GA.generator import Chromosome, SetCoverInstance
from GA.improver import prune_chromosome


@dataclass(slots=True)
class GreedyStep:
    step: int
    chosen_set_index_0_based: int
    chosen_set_number_1_based: int
    total_cost: float
    missing_count: int
    fitness: float
    cumulative_time: float


@dataclass(slots=True)
class GreedyRunResult:
    best_chromosome: Chromosome
    steps: list[GreedyStep]
    total_runtime: float


def build_greedy_chromosome(
    instance: SetCoverInstance,
    use_squared_score: bool = False,
) -> Chromosome:
    genes = [0] * instance.n
    covered_mask = 0

    while covered_mask != instance.universe_mask:
        missing_mask = instance.universe_mask & ~covered_mask

        best_set_idx = -1
        best_score = -1.0

        for set_idx in range(instance.n):
            if genes[set_idx] == 1:
                continue

            new_coverage_mask = instance.set_masks[set_idx] & missing_mask
            newly_covered_count = new_coverage_mask.bit_count()

            if newly_covered_count == 0:
                continue

            cost = instance.costs[set_idx]

            if use_squared_score:
                score = (newly_covered_count ** 2) / cost
            else:
                score = newly_covered_count / cost

            if score > best_score:
                best_score = score
                best_set_idx = set_idx

        if best_set_idx == -1:
            break

        genes[best_set_idx] = 1
        covered_mask |= instance.set_masks[best_set_idx]

    chromosome = Chromosome(genes=genes)
    prune_chromosome(chromosome, instance)
    return chromosome


def run_greedy(
    instance: SetCoverInstance,
    config: GAConfig,
    use_squared_score: bool = False,
) -> GreedyRunResult:
    start_time = time.time()

    genes = [0] * instance.n
    covered_mask = 0
    steps: list[GreedyStep] = []
    step_number = 0

    while covered_mask != instance.universe_mask:
        missing_mask = instance.universe_mask & ~covered_mask

        best_set_idx = -1
        best_score = -1.0

        for set_idx in range(instance.n):
            if genes[set_idx] == 1:
                continue

            new_coverage_mask = instance.set_masks[set_idx] & missing_mask
            newly_covered_count = new_coverage_mask.bit_count()

            if newly_covered_count == 0:
                continue

            cost = instance.costs[set_idx]

            if use_squared_score:
                score = (newly_covered_count ** 2) / cost
            else:
                score = newly_covered_count / cost

            if score > best_score:
                best_score = score
                best_set_idx = set_idx

        if best_set_idx == -1:
            break

        genes[best_set_idx] = 1
        covered_mask |= instance.set_masks[best_set_idx]

        chromosome = Chromosome(genes=genes.copy())
        evaluate_chromosome(chromosome, instance, config)

        step_number += 1
        steps.append(
            GreedyStep(
                step=step_number,
                chosen_set_index_0_based=best_set_idx,
                chosen_set_number_1_based=best_set_idx + 1,
                total_cost=chromosome.total_cost,
                missing_count=chromosome.missing_count,
                fitness=chromosome.fitness,
                cumulative_time=time.time() - start_time,
            )
        )

    best_chromosome = Chromosome(genes=genes)
    prune_chromosome(best_chromosome, instance)
    evaluate_chromosome(best_chromosome, instance, config)

    return GreedyRunResult(
        best_chromosome=best_chromosome,
        steps=steps,
        total_runtime=time.time() - start_time,
    )