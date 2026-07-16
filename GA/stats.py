from __future__ import annotations

import random
from dataclasses import dataclass

from GA.generator import Chromosome

JACCARD_SAMPLE_PAIRS = 300


@dataclass(slots=True)
class GenerationStats:
    generation: int
    best_fitness: float
    average_fitness: float
    worst_fitness: float
    diversity: float
    jaccard_diversity: float
    crossover_effectiveness: float
    generation_time: float
    cumulative_time: float
    fitness_values: list[float]
    selection_pressure: float

def compute_selection_pressure(
    population: list[Chromosome],
    parent_fitness_pairs: list[tuple[float, float]],
) -> float:
    if not population or not parent_fitness_pairs:
        return 0.0

    average_population_fitness = compute_average_fitness(population)

    parent_fitnesses: list[float] = []
    for f1, f2 in parent_fitness_pairs:
        parent_fitnesses.append(f1)
        parent_fitnesses.append(f2)

    if not parent_fitnesses:
        return 0.0

    average_parent_fitness = sum(parent_fitnesses) / len(parent_fitnesses)
    return average_parent_fitness - average_population_fitness

def get_fitness_values(population: list[Chromosome]) -> list[float]:
    return [chromosome.fitness for chromosome in population]


def compute_best_fitness(population: list[Chromosome]) -> float:
    return max(chromosome.fitness for chromosome in population)


def compute_average_fitness(population: list[Chromosome]) -> float:
    if not population:
        return 0.0
    return sum(chromosome.fitness for chromosome in population) / len(population)


def compute_worst_fitness(population: list[Chromosome]) -> float:
    return min(chromosome.fitness for chromosome in population)


def hamming_distance_ratio(genes1: list[int], genes2: list[int]) -> float:
    if len(genes1) != len(genes2):
        raise ValueError("Chromosomes must have the same length")

    if not genes1:
        return 0.0

    different = 0
    for a, b in zip(genes1, genes2):
        if a != b:
            different += 1

    return different / len(genes1)


def compute_diversity(population: list[Chromosome]) -> float:
    if not population:
        return 0.0

    best = max(population, key=lambda chromosome: chromosome.fitness)

    total = 0.0
    for chromosome in population:
        total += hamming_distance_ratio(best.genes, chromosome.genes)

    return total / len(population)


def selected_set_indices(chromosome: Chromosome) -> set[int]:
    return {i for i, gene in enumerate(chromosome.genes) if gene == 1}


def jaccard_distance(set1: set[int], set2: set[int]) -> float:
    union_size = len(set1 | set2)
    if union_size == 0:
        return 0.0

    intersection_size = len(set1 & set2)
    return 1.0 - (intersection_size / union_size)


def compute_jaccard_diversity(
    population: list[Chromosome],
    sample_pairs: int = JACCARD_SAMPLE_PAIRS,
) -> float:
    """
    Random-sampled average pairwise Jaccard distance across the population.

    0.0 means chromosomes are structurally very similar in selected sets.
    Larger values mean more structural diversity.
    """
    n = len(population)
    if n < 2:
        return 0.0

    selected_sets = [selected_set_indices(chromosome) for chromosome in population]

    total_possible_pairs = n * (n - 1) // 2

    # If population is small enough, compute exact value
    if total_possible_pairs <= sample_pairs:
        total = 0.0
        pair_count = 0

        for i in range(n):
            for j in range(i + 1, n):
                total += jaccard_distance(selected_sets[i], selected_sets[j])
                pair_count += 1

        if pair_count == 0:
            return 0.0

        return total / pair_count

    # Otherwise, estimate with random sampled pairs
    total = 0.0
    pair_count = 0

    for _ in range(sample_pairs):
        i, j = random.sample(range(n), 2)
        total += jaccard_distance(selected_sets[i], selected_sets[j])
        pair_count += 1

    if pair_count == 0:
        return 0.0

    return total / pair_count


def compute_crossover_effectiveness(
    parent_fitness_pairs: list[tuple[float, float]],
    child_fitnesses: list[float],
) -> float:
    if not parent_fitness_pairs or not child_fitnesses:
        return 0.0

    count = min(len(parent_fitness_pairs), len(child_fitnesses))
    total_gain = 0.0

    for i in range(count):
        parent1_fitness, parent2_fitness = parent_fitness_pairs[i]
        parent_average = (parent1_fitness + parent2_fitness) / 2.0
        total_gain += child_fitnesses[i] - parent_average

    return total_gain / count


def build_generation_stats(
    generation: int,
    population: list[Chromosome],
    generation_time: float,
    cumulative_time: float,
    parent_fitness_pairs: list[tuple[float, float]] | None = None,
    child_fitnesses: list[float] | None = None,
) -> GenerationStats:
    fitness_values = get_fitness_values(population)

    return GenerationStats(
        generation=generation,
        best_fitness=compute_best_fitness(population),
        average_fitness=compute_average_fitness(population),
        worst_fitness=compute_worst_fitness(population),
        diversity=compute_diversity(population),
        jaccard_diversity=compute_jaccard_diversity(population),
        crossover_effectiveness=compute_crossover_effectiveness(
            parent_fitness_pairs or [],
            child_fitnesses or [],
        ),
        generation_time=generation_time,
        cumulative_time=cumulative_time,
        fitness_values=fitness_values,
        selection_pressure=compute_selection_pressure(
                    population,
                    parent_fitness_pairs or [],
                ),
    )