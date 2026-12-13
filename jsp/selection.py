# """Selection operator: tournament selection."""
# from __future__ import annotations

# import random
# from typing import Optional

# # Operation-based chromosome: each job id appears once per operation of that
# # job, e.g. [0, 1, 0, 2, 1, 2]. Any permutation decodes to a valid schedule.
# Chromosome = list[int]


# def tournament_selection(
#     population: list[Chromosome],
#     fitnesses: list[int],
#     k: int = 3,
#     rng: Optional[random.Random] = None,
# ) -> Chromosome:
#     """Pick k random individuals and return a copy of the best one.

#     fitnesses[i] is the makespan of population[i] (lower is better).
#     """
#     rng = rng or random.Random()
#     if len(population) != len(fitnesses):
#         raise ValueError("population and fitnesses must have the same length")
#     if not 1 <= k <= len(population):
#         raise ValueError("k must be between 1 and the population size")

#     contenders = rng.sample(range(len(population)), k)
#     winner = min(contenders, key=lambda i: fitnesses[i])
#     return population[winner][:]

from __future__ import annotations
import random
from typing import Optional
from jsp.genetic_algorithm import Chromosome


def tournament_selection(
    population: list[Chromosome],
    k: int = 3,
    rng: Optional[random.Random] = None,
) -> Chromosome:
    if not population:
        raise ValueError("population cannot be empty")
    if not 1 <= k <= len(population):
        raise ValueError("k must be between 1 and the population size")

    rng = rng or random.Random()
    contenders = rng.sample(population, k)
    winner = max(contenders, key=lambda ind: ind.fitness)
    return winner.clone()


def roulette_wheel_selection(
    population: list[Chromosome],
    rng: Optional[random.Random] = None,
) -> Chromosome:
    if not population:
        raise ValueError("population cannot be empty")

    rng = rng or random.Random()
    total_fitness = sum(ind.fitness for ind in population)

    if total_fitness <= 0:
        return rng.choice(population).clone()

    r = rng.uniform(0.0, total_fitness)
    cumulative = 0.0
    for ind in population:
        cumulative += ind.fitness
        if cumulative >= r:
            return ind.clone()

    return population[-1].clone()


def rank_selection(
    population: list[Chromosome],
    rng: Optional[random.Random] = None,
) -> Chromosome:
    if not population:
        raise ValueError("population cannot be empty")

    rng = rng or random.Random()
    sorted_pop = sorted(population, key=lambda ind: ind.fitness)
    n = len(sorted_pop)
    total_rank = n * (n + 1) / 2.0

    r = rng.uniform(0.0, total_rank)
    cumulative = 0.0
    for rank, ind in enumerate(sorted_pop, start=1):
        cumulative += rank
        if cumulative >= r:
            return ind.clone()
    return sorted_pop[-1].clone()