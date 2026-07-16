from __future__ import annotations
import random
import time
from dataclasses import dataclass

from GA.config import GAConfig
from GA.evaluator import evaluate_chromosome
from GA.generator import Chromosome, SetCoverInstance
from GA.improver import repair_chromosome, prune_chromosome
from GA.initializer import create_initial_population
from GA.reproduction import reproduce
from GA.selection import tournament_select
from GA.stats import GenerationStats, build_generation_stats


@dataclass(slots=True)
class GARunResult:
    best_chromosome: Chromosome
    generations_run: int
    generation_stats: list[GenerationStats]


def get_best_chromosome(population: list[Chromosome]) -> Chromosome:
    return max(population, key=lambda chromosome: chromosome.fitness).copy()


def _evaluate_and_fix(
    chromosome: Chromosome,
    instance: SetCoverInstance,
    config: GAConfig,
    do_prune: bool = False,
) -> Chromosome:
    repair_chromosome(chromosome, instance)
    if do_prune:
        prune_chromosome(chromosome, instance)
    evaluate_chromosome(chromosome, instance, config)
    return chromosome


def _population_key(chromosome: Chromosome) -> tuple[int, ...]:
    return tuple(chromosome.genes)


def _random_chromosome(instance: SetCoverInstance) -> Chromosome:
    genes = [1 if random.random() < 0.5 else 0 for _ in range(instance.n)]
    return Chromosome(genes)


def run_generation(
    population: list[Chromosome],
    instance: SetCoverInstance,
    config: GAConfig,
) -> tuple[list[Chromosome], list[tuple[float, float]], list[float]]:
    pop_size = config.population_size

    elite_keep_count = max(1, int(pop_size * 0.05))      # 5% unchanged
    elite_mating_count = max(1, int(pop_size * 0.15))    # top 15% mating elites

    crossover_children_target = int(pop_size * 0.65)
    mutation_children_target = int(pop_size * 0.15)
    immigrant_target = int(pop_size * 0.15)

    sorted_population = sorted(population, key=lambda c: c.fitness, reverse=True)
    elites = sorted_population[:elite_mating_count]
    non_elites = sorted_population[elite_mating_count:] or sorted_population

    new_population: list[Chromosome] = []
    parent_fitness_pairs: list[tuple[float, float]] = []
    child_fitnesses: list[float] = []

    # 1) Keep 5% elites unchanged
    for chromosome in sorted_population[:elite_keep_count]:
        elite_copy = chromosome.copy()
        evaluate_chromosome(elite_copy, instance, config)
        new_population.append(elite_copy)

    # 2) 65% biased elite x non-elite crossover children
    while len(new_population) < elite_keep_count + crossover_children_target:
        parent1 = random.choice(elites)
        parent2 = random.choice(non_elites)

        p1_fitness = parent1.fitness
        p2_fitness = parent2.fitness

        child1, child2 = reproduce(
            parent1,
            parent2,
            instance,
            config,
            use_smart_crossover=True,
        )

        _evaluate_and_fix(child1, instance, config, do_prune=False)
        new_population.append(child1)
        parent_fitness_pairs.append((p1_fitness, p2_fitness))
        child_fitnesses.append(child1.fitness)

        if len(new_population) < elite_keep_count + crossover_children_target:
            _evaluate_and_fix(child2, instance, config, do_prune=False)
            new_population.append(child2)
            parent_fitness_pairs.append((p1_fitness, p2_fitness))
            child_fitnesses.append(child2.fitness)

    # 3) 15% mutation-only children from good parents
    while len(new_population) < elite_keep_count + crossover_children_target + mutation_children_target:
        parent1 = tournament_select(population, config.tournament_size)
        parent2 = tournament_select(population, config.tournament_size)

        p1_fitness = parent1.fitness
        p2_fitness = parent2.fitness

        original_mode = config.mode
        config.mode = "mutation_only"
        child1, child2 = reproduce(
            parent1,
            parent2,
            instance,
            config,
            use_smart_crossover=False,
        )
        config.mode = original_mode

        _evaluate_and_fix(child1, instance, config, do_prune=False)
        new_population.append(child1)
        parent_fitness_pairs.append((p1_fitness, p2_fitness))
        child_fitnesses.append(child1.fitness)

        if len(new_population) < elite_keep_count + crossover_children_target + mutation_children_target:
            _evaluate_and_fix(child2, instance, config, do_prune=False)
            new_population.append(child2)
            parent_fitness_pairs.append((p1_fitness, p2_fitness))
            child_fitnesses.append(child2.fitness)

    # 4) 15% fresh immigrants
    while len(new_population) < pop_size:
        immigrant = _random_chromosome(instance)
        _evaluate_and_fix(immigrant, instance, config, do_prune=False)
        new_population.append(immigrant)

    # 5) Improve only best 10% of the new generation
    sorted_indices = sorted(
        range(len(new_population)),
        key=lambda i: new_population[i].fitness,
        reverse=True,
    )
    improve_count = max(1, int(len(new_population) * 0.10))
    for idx in sorted_indices[:improve_count]:
        prune_chromosome(new_population[idx], instance)
        evaluate_chromosome(new_population[idx], instance, config)

    # 6) Remove duplicates, refill with immigrants if needed
    unique_population: list[Chromosome] = []
    seen: set[tuple[int, ...]] = set()

    for chromosome in sorted(new_population, key=lambda c: c.fitness, reverse=True):
        key = _population_key(chromosome)
        if key not in seen:
            seen.add(key)
            unique_population.append(chromosome)

    while len(unique_population) < pop_size:
        immigrant = _random_chromosome(instance)
        _evaluate_and_fix(immigrant, instance, config, do_prune=False)
        key = _population_key(immigrant)
        if key not in seen:
            seen.add(key)
            unique_population.append(immigrant)

    # Final truncation
    unique_population.sort(key=lambda c: c.fitness, reverse=True)
    unique_population = unique_population[:pop_size]

    return unique_population, parent_fitness_pairs, child_fitnesses


def run_ga(
    instance: SetCoverInstance,
    config: GAConfig,
    initial_population: list[Chromosome] | None = None,
) -> GARunResult:
    start_time = time.time()

    if initial_population is None:
        population = create_initial_population(instance, config)
    else:
        population = [chromosome.copy() for chromosome in initial_population]

    for chromosome in population:
        evaluate_chromosome(chromosome, instance, config)

    generation_stats: list[GenerationStats] = []
    best_overall = get_best_chromosome(population)

    initial_stats = build_generation_stats(
        generation=0,
        population=population,
        generation_time=0.0,
        cumulative_time=0.0,
        parent_fitness_pairs=[],
        child_fitnesses=[],
    )
    generation_stats.append(initial_stats)

    for generation_idx in range(1, config.max_generations + 1):
        generation_start = time.time()

        population, parent_fitness_pairs, child_fitnesses = run_generation(
            population,
            instance,
            config,
        )

        generation_time = time.time() - generation_start
        cumulative_time = time.time() - start_time

        stats = build_generation_stats(
            generation=generation_idx,
            population=population,
            generation_time=generation_time,
            cumulative_time=cumulative_time,
            parent_fitness_pairs=parent_fitness_pairs,
            child_fitnesses=child_fitnesses,
        )
        generation_stats.append(stats)

        best_current = get_best_chromosome(population)
        if best_current.fitness > best_overall.fitness:
            best_overall = best_current.copy()

    return GARunResult(
        best_chromosome=best_overall,
        generations_run=config.max_generations,
        generation_stats=generation_stats,
    )