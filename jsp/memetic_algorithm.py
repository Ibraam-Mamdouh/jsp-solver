
# import random

# from jsp.genetic_algorithm import (
#     Chromosome,
#     create_initial_population
# )
# from jsp.selection import tournament_selection
# from jsp.crossover import jox_crossover
# from jsp.mutation import swap_mutation
# from jsp.local_search import local_search


# def memetic_algorithm(
#     instance,
#     pop_size=45,
#     generations=100,
#     crossover_rate=0.8,
#     mutation_rate=0.1,
#     local_search_iterations=15):
    
#     population = create_initial_population(
#         instance,
#         pop_size=pop_size
#     )

#     population.sort(key=lambda x: x.makespan)

#     for generation in range(generations):

#         new_population = []

#         new_population.append(population[0].clone())

#         while len(new_population) < pop_size:

#             #selection
#             genes_population = [individual.genes for individual in population]
#             fitnesses = [individual.makespan for individual in population]

#             parent1 = tournament_selection(
#                 genes_population,
#                 fitnesses
#             )

#             parent2 = tournament_selection(
#                 genes_population,
#                 fitnesses
#             )

#             #crossover
#             if random.random() < crossover_rate:
#                 child1_genes, child2_genes = jox_crossover(
#                     parent1,
#                     parent2
#                 )
#             else:
#                 child1_genes = parent1[:]
#                 child2_genes = parent2[:]

#             #mutation
#             for child_genes in [child1_genes, child2_genes]:

#                 child_genes = swap_mutation(
#                     child_genes,
#                     mutation_rate
#                 )

#                 child = Chromosome(
#                     genes=child_genes,
#                     instance=instance
#                 )

#                 child.evaluate()

#                 #pplying local search
#                 child = local_search(
#                     child,
#                     max_iterations=local_search_iterations
#                 )

#                 new_population.append(child)

#                 if len(new_population) == pop_size:
#                     break

#         new_population.sort(key=lambda x: x.makespan)
#         population = new_population

#     best_solution = min(population, key=lambda x: x.makespan)

#     return best_solution

from __future__ import annotations
import random
import time
from dataclasses import dataclass
from typing import List, Optional
from jsp.models import JSPInstance
from jsp.schedule import Schedule
from jsp.genetic_algorithm import Chromosome, create_initial_population
from jsp.selection import tournament_selection, roulette_wheel_selection, rank_selection
from jsp.crossover import jox_crossover
from jsp.mutation import swap_mutation, inversion_mutation
from jsp.local_search import local_search


@dataclass
class MAResult:
    best_chromosome: Chromosome
    best_schedule: Schedule
    best_makespan: int
    best_utilization: float
    generations_run: int
    execution_time_sec: float
    best_makespan_history: List[int]
    avg_makespan_history: List[float]
    best_fitness_history: List[float]

def run_ma(
    instance: JSPInstance,
    pop_size: int = 45,
    max_generations: int = 100,
    crossover_rate: float = 0.8,
    mutation_rate: float = 0.1,
    elitism_count: int = 2,
    stagnation_limit: int = 40,
    local_search_iterations: int = 15,
    local_search_prob: float = 1.0,         
    selection_method: str = "tournament", 
    tournament_k: int = 3,
    mutation_method: str = "swap",    
    include_spt: bool = True,
    seed: Optional[int] = None,
) -> MAResult:
    if pop_size < 2:
        raise ValueError("pop_size must be at least 2")
    if not 0 <= elitism_count < pop_size:
        raise ValueError("elitism_count must be between 0 and pop_size - 1")

    start_time = time.perf_counter()
    rng = random.Random(seed)
    if seed is not None:
        random.seed(seed)
    population = create_initial_population(
        instance=instance,
        pop_size=pop_size,
        include_spt=include_spt,
    )
    population = [
        local_search(ind, max_iterations=local_search_iterations)
        for ind in population
    ]

    best_overall = min(population, key=lambda ind: ind.makespan).clone()
    best_overall.evaluate()

    best_makespan_history: List[int] = [best_overall.makespan]
    avg_makespan_history: List[float] = [sum(ind.makespan for ind in population) / pop_size]
    best_fitness_history: List[float] = [best_overall.fitness]

    stagnant_generations = 0
    generations_run = 0

    def _select_parent(pop: List[Chromosome]) -> Chromosome:
        if selection_method == "tournament":
            return tournament_selection(pop, k=tournament_k, rng=rng)
        elif selection_method == "roulette":
            return roulette_wheel_selection(pop, rng=rng)
        elif selection_method == "rank":
            return rank_selection(pop, rng=rng)
        else:
            raise ValueError(f"Unknown selection_method: {selection_method}")

    def _mutate_child(ind: Chromosome) -> Chromosome:
        if mutation_method == "swap":
            return swap_mutation(ind, mutation_rate=mutation_rate, rng=rng)
        elif mutation_method == "inversion":
            return inversion_mutation(ind, mutation_rate=mutation_rate, rng=rng)
        else:
            raise ValueError(f"Unknown mutation_method: {mutation_method}")

    for gen in range(1, max_generations + 1):
        generations_run = gen

        sorted_pop = sorted(population, key=lambda ind: ind.makespan)

        next_population: List[Chromosome] = []
        for i in range(elitism_count):
            elite = sorted_pop[i].clone()
            elite.evaluate()
            next_population.append(elite)

        while len(next_population) < pop_size:
            parent1 = _select_parent(population)
            parent2 = _select_parent(population)

            child1, child2 = jox_crossover(
                parent1, parent2, crossover_rate=crossover_rate, rng=rng
            )

            for child in (child1, child2):
                child = _mutate_child(child)
                if rng.random() < local_search_prob:
                    child = local_search(
                        child, max_iterations=local_search_iterations
                    )

                next_population.append(child)
                if len(next_population) == pop_size:
                    break

        population = next_population

        gen_best = min(population, key=lambda ind: ind.makespan)
        gen_avg = sum(ind.makespan for ind in population) / pop_size

        if gen_best.makespan < best_overall.makespan:
            best_overall = gen_best.clone()
            best_overall.evaluate()
            stagnant_generations = 0
        else:
            stagnant_generations += 1

        best_makespan_history.append(best_overall.makespan)
        avg_makespan_history.append(gen_avg)
        best_fitness_history.append(best_overall.fitness)

        if stagnation_limit > 0 and stagnant_generations >= stagnation_limit:
            break

    elapsed_time = time.perf_counter() - start_time
    return MAResult(
        best_chromosome=best_overall,
        best_schedule=best_overall.schedule,
        best_makespan=best_overall.makespan,
        best_utilization=best_overall.utilization,
        generations_run=generations_run,
        execution_time_sec=round(elapsed_time, 4),
        best_makespan_history=best_makespan_history,
        avg_makespan_history=avg_makespan_history,
        best_fitness_history=best_fitness_history,
    )
