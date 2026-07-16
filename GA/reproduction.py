from __future__ import annotations

import random

from GA.config import GAConfig
from GA.generator import Chromosome, SetCoverInstance
from GA.improver import (
    improve_chromosome,
    prune_chromosome,
    compute_covered_mask_from_genes,
    repair_chromosome,
)


def simple_midpoint_crossover(
    parent1: Chromosome,
    parent2: Chromosome,
) -> tuple[Chromosome, Chromosome]:
    """
    Cheap uniform crossover:
    - if both parents agree on a gene, both children keep that gene
    - if parents differ, each child randomly chooses between the two bits

    This is usually more diverse than midpoint crossover for Set Cover,
    because gene positions do not carry meaningful adjacency.
    """
    n = len(parent1.genes)

    if n != len(parent2.genes):
        raise ValueError("Parents must have the same chromosome length")

    if n == 0:
        return parent1.copy(), parent2.copy()

    child1_genes: list[int] = [0] * n
    child2_genes: list[int] = [0] * n

    for i in range(n):
        g1 = parent1.genes[i]
        g2 = parent2.genes[i]

        if g1 == g2:
            child1_genes[i] = g1
            child2_genes[i] = g1
        else:
            child1_genes[i] = g1 if random.random() < 0.5 else g2
            child2_genes[i] = g1 if random.random() < 0.5 else g2

    return Chromosome(child1_genes), Chromosome(child2_genes)


def _candidate_union_indices(parent1: Chromosome, parent2: Chromosome) -> list[int]:
    return [
        i
        for i, (g1, g2) in enumerate(zip(parent1.genes, parent2.genes))
        if g1 == 1 or g2 == 1
    ]


def _candidate_intersection_indices(parent1: Chromosome, parent2: Chromosome) -> list[int]:
    return [
        i
        for i, (g1, g2) in enumerate(zip(parent1.genes, parent2.genes))
        if g1 == 1 and g2 == 1
    ]


def _rarity_score_for_set(
    set_idx: int,
    missing_mask: int,
    instance: SetCoverInstance,
) -> float:
    new_coverage_mask = instance.set_masks[set_idx] & missing_mask
    if new_coverage_mask == 0:
        return -1.0

    rarity_weighted_gain = 0.0
    freq = instance.element_frequencies

    for e in instance.sets_to_elements[set_idx]:
        if new_coverage_mask & (1 << e):
            rarity_weighted_gain += 1.0 / max(1, freq[e])

    cost = instance.costs[set_idx]
    return rarity_weighted_gain / cost


def _build_intersection_union_child(
    parent1: Chromosome,
    parent2: Chromosome,
    instance: SetCoverInstance,
) -> Chromosome:
    n = len(parent1.genes)

    if n != len(parent2.genes):
        raise ValueError("Parents must have the same chromosome length")

    child_genes = [0] * n

    # Step 1: keep sets selected in both parents
    intersection_indices = _candidate_intersection_indices(parent1, parent2)
    for idx in intersection_indices:
        child_genes[idx] = 1

    covered_mask = compute_covered_mask_from_genes(child_genes, instance.set_masks)

    # Step 2: fill missing coverage from the union of parent-selected sets
    union_indices = _candidate_union_indices(parent1, parent2)

    while covered_mask != instance.universe_mask:
        missing_mask = instance.universe_mask & ~covered_mask

        best_set_idx = -1
        best_score = -1.0

        for set_idx in union_indices:
            if child_genes[set_idx] == 1:
                continue

            score = _rarity_score_for_set(set_idx, missing_mask, instance)

            if score > best_score:
                best_score = score
                best_set_idx = set_idx
            elif score == best_score and best_set_idx != -1 and random.random() < 0.5:
                best_set_idx = set_idx

        if best_set_idx == -1:
            break

        child_genes[best_set_idx] = 1
        covered_mask |= instance.set_masks[best_set_idx]

    child = Chromosome(child_genes)

    # Step 3: if parent union was not enough, finish with normal repair
    repair_chromosome(child, instance)

    # Step 4: cleanup
    prune_chromosome(child, instance)

    return child


def smart_union_crossover(
    parent1: Chromosome,
    parent2: Chromosome,
    instance: SetCoverInstance,
) -> tuple[Chromosome, Chromosome]:
    """
    Improved smart crossover:
    - start from parent intersection
    - fill from parent union
    - repair/prune at the end

    Child 1 and child 2 use the same structure, but tie-breaking randomness
    lets them differ.
    """
    child1 = _build_intersection_union_child(parent1, parent2, instance)
    child2 = _build_intersection_union_child(parent2, parent1, instance)
    return child1, child2

import random

from GA.generator import Chromosome


def mutate(
    chromosome: Chromosome,
    mutation_rate: float,
) -> None:
    """
    Cheap mutation:
    - with probability mutation_rate
    - pick exactly one random gene
    - flip it

    Cost: O(1)
    """
    if random.random() >= mutation_rate:
        return

    if not chromosome.genes:
        return

    idx = random.randrange(len(chromosome.genes))
    chromosome.genes[idx] = 1 - chromosome.genes[idx]

def _light_improve_if_needed(
    chromosome: Chromosome,
    instance: SetCoverInstance,
) -> None:
    covered_mask = compute_covered_mask_from_genes(chromosome.genes, instance.set_masks)

    if covered_mask == instance.universe_mask:
        prune_chromosome(chromosome, instance)
    else:
        improve_chromosome(chromosome, instance)


def reproduce(
    parent1: Chromosome,
    parent2: Chromosome,
    instance: SetCoverInstance,
    config: GAConfig,
    use_smart_crossover: bool = False,
) -> tuple[Chromosome, Chromosome]:
    mode = config.mode

    if mode == "crossover_only":
        if random.random() < config.crossover_rate:
            if use_smart_crossover:
                child1, child2 = smart_union_crossover(parent1, parent2, instance)
            else:
                child1, child2 = simple_midpoint_crossover(parent1, parent2)
        else:
            child1, child2 = parent1.copy(), parent2.copy()
        return child1, child2

    if mode == "mutation_only":
        child1, child2 = parent1.copy(), parent2.copy()
        mutate(child1, config.mutation_rate)
        mutate(child2, config.mutation_rate)
        return child1, child2

    if mode == "both":
        effective_crossover_rate = config.crossover_rate * 0.1

        if random.random() < effective_crossover_rate:
            if use_smart_crossover:
                child1, child2 = smart_union_crossover(parent1, parent2, instance)
            else:
                child1, child2 = simple_midpoint_crossover(parent1, parent2)
        else:
            child1, child2 = parent1.copy(), parent2.copy()

        mutate(child1, config.mutation_rate)
        mutate(child2, config.mutation_rate)

        return child1, child2

    raise ValueError(f"Unknown GA mode: {mode}")