from __future__ import annotations

import random

from GA.config import GAConfig
from GA.evaluator import evaluate_chromosome
from GA.generator import Chromosome, SetCoverInstance
from GA.greedy import build_greedy_chromosome

def create_random_chromosome(n: int) -> Chromosome:
    genes = [random.randint(0, 1) for _ in range(n)]
    return Chromosome(genes=genes)


def create_greedy_variant(
    instance: SetCoverInstance,
    flip_count: int = 3,
) -> Chromosome:
    chromosome = build_greedy_chromosome(instance, use_squared_score=True)

    for _ in range(flip_count):
        idx = random.randint(0, instance.n - 1)
        chromosome.genes[idx] = 1 - chromosome.genes[idx]

    return chromosome


def create_initial_population(
    instance: SetCoverInstance,
    config: GAConfig,
) -> list[Chromosome]:
    population: list[Chromosome] = []

    greedy_count = max(1, config.population_size // 5)
    greedy_variant_count = max(1, config.population_size // 4)

    for _ in range(greedy_count):
        chromosome = build_greedy_chromosome(instance, use_squared_score=True)
        evaluate_chromosome(chromosome, instance, config)
        population.append(chromosome)

    for _ in range(greedy_variant_count):
        chromosome = create_greedy_variant(instance, flip_count=3)
        evaluate_chromosome(chromosome, instance, config)
        population.append(chromosome)

    while len(population) < config.population_size:
        chromosome = create_random_chromosome(instance.n)
        evaluate_chromosome(chromosome, instance, config)
        population.append(chromosome)

    return population


def clone_population(population: list[Chromosome]) -> list[Chromosome]:
    return [chromosome.copy() for chromosome in population]