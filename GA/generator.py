from __future__ import annotations

from dataclasses import dataclass


from dataclasses import dataclass, field

@dataclass(slots=True)
class SetCoverInstance:
    name: str
    m: int
    n: int
    costs: list[float]
    sets_to_elements: list[list[int]]
    set_masks: list[int]
    universe_mask: int
    element_frequencies: list[int] = field(default_factory=list)


@dataclass(slots=True)
class Chromosome:
    genes: list[int]
    total_cost: float = 0.0
    covered_mask: int = 0
    missing_count: int = 0
    fitness: float = 0.0

    def copy(self) -> "Chromosome":
        return Chromosome(
            genes=self.genes.copy(),
            total_cost=self.total_cost,
            covered_mask=self.covered_mask,
            missing_count=self.missing_count,
            fitness=self.fitness,
        )
   