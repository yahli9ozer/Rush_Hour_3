from __future__ import annotations

import random

from GA.generator import Chromosome


def tournament_select(
    population: list[Chromosome],
    tournament_size: int,
) -> Chromosome:
    candidates = random.sample(population, tournament_size)
    winner = max(candidates, key=lambda chromosome: chromosome.fitness)
    return winner.copy()