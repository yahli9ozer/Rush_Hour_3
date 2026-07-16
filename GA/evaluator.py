from __future__ import annotations

from GA.config import GAConfig
from GA.generator import Chromosome, SetCoverInstance


def compute_total_cost(genes: list[int], costs: list[float]) -> float:
    total_cost = 0.0

    for gene, cost in zip(genes, costs):
        if gene == 1:
            total_cost += cost

    return total_cost


def compute_covered_mask(genes: list[int], set_masks: list[int]) -> int:
    covered_mask = 0

    for gene, set_mask in zip(genes, set_masks):
        if gene == 1:
            covered_mask |= set_mask

    return covered_mask


def compute_missing_count(covered_mask: int, universe_mask: int) -> int:
    missing_mask = universe_mask & ~covered_mask
    return missing_mask.bit_count()


def evaluate_chromosome(
    chromosome: Chromosome,
    instance: SetCoverInstance,
    config: GAConfig,
) -> Chromosome:
    total_cost = 0.0
    covered_mask = 0
    selected_count = 0

    for gene, cost, set_mask in zip(
        chromosome.genes,
        instance.costs,
        instance.set_masks,
    ):
        if gene == 1:
            total_cost += cost
            covered_mask |= set_mask
            selected_count += 1

    missing_count = compute_missing_count(
        covered_mask,
        instance.universe_mask,
    )
    weighted_covered = covered_mask.bit_count()

    chromosome.total_cost = total_cost
    chromosome.covered_mask = covered_mask
    chromosome.missing_count = missing_count

    chromosome.fitness = config.fitness(
        chromosome.total_cost,
        chromosome.missing_count,
        weighted_covered,
        selected_count,
    )
    return chromosome