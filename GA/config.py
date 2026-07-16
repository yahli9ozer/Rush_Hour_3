from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class GAConfig:
    population_size: int
    max_generations: int
    tournament_size: int
    crossover_rate: float
    mutation_rate: float
    missing_penalty: float
    coverage_bonus: float
    size_penalty: float
    mode: str = "both"

    def validate(self) -> None:
        if self.population_size <= 1:
            raise ValueError("population_size must be > 1")
        if self.max_generations <= 0:
            raise ValueError("max_generations must be positive")
        if self.tournament_size <= 0:
            raise ValueError("tournament_size must be positive")
        if self.tournament_size > self.population_size:
            raise ValueError("tournament_size cannot exceed population_size")
        if not (0.0 <= self.crossover_rate <= 1.0):
            raise ValueError("crossover_rate must be between 0 and 1")
        if not (0.0 <= self.mutation_rate <= 1.0):
            raise ValueError("mutation_rate must be between 0 and 1")
        if self.missing_penalty <= 0:
            raise ValueError("missing_penalty must be positive")
        if self.coverage_bonus < 0:
            raise ValueError("coverage_bonus must be >= 0")
        if self.size_penalty < 0:
            raise ValueError("size_penalty must be >= 0")
        if self.mode not in {"crossover_only", "mutation_only", "both"}:
            raise ValueError("mode must be 'crossover_only', 'mutation_only', or 'both'")

    def fitness(
        self,
        total_cost: float,
        missing_count: int,
        weighted_covered: float,
        selected_count: int,
    ) -> float:
        return (
            -total_cost
            - self.missing_penalty * missing_count
            + self.coverage_bonus * weighted_covered
            - self.size_penalty * selected_count
        )


def resolve_missing_penalty(costs: list[float]) -> float:
    if not costs:
        return 1.0
    avg_cost = sum(costs) / len(costs)
    return avg_cost * 3.0


def build_config(n: int, costs: list[float],population :int,generation:int,tournament:int,cross:float,mutation:float) -> GAConfig:
    config = GAConfig(
        population_size=population,
        max_generations=generation,
        tournament_size=tournament,
        crossover_rate=cross,
        mutation_rate=mutation,
        missing_penalty=resolve_missing_penalty(costs),
        coverage_bonus=100,
        size_penalty=0.1,
        mode="both",
    )
    config.validate()
    return config