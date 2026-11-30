
import random

from jsp.genetic_algorithm import (
    Chromosome,
    create_initial_population
)
from jsp.selection import tournament_selection
from jsp.crossover import jox_crossover
from jsp.mutation import swap_mutation
from jsp.local_search import local_search


def memetic_algorithm(
    instance,
    pop_size=45,
    generations=100,
    crossover_rate=0.8,
    mutation_rate=0.1,
    local_search_iterations=15):
    
    population = create_initial_population(
        instance,
        pop_size=pop_size
    )

    population.sort(key=lambda x: x.makespan)

    for generation in range(generations):

        new_population = []

        new_population.append(population[0].clone())

        while len(new_population) < pop_size:

            #selection
            genes_population = [individual.genes for individual in population]
            fitnesses = [individual.makespan for individual in population]

            parent1 = tournament_selection(
                genes_population,
                fitnesses
            )

            parent2 = tournament_selection(
                genes_population,
                fitnesses
            )

            #crossover
            if random.random() < crossover_rate:
                child1_genes, child2_genes = jox_crossover(
                    parent1,
                    parent2
                )
            else:
                child1_genes = parent1[:]
                child2_genes = parent2[:]

            #mutation
            for child_genes in [child1_genes, child2_genes]:

                child_genes = swap_mutation(
                    child_genes,
                    mutation_rate
                )

                child = Chromosome(
                    genes=child_genes,
                    instance=instance
                )

                child.evaluate()

                #pplying local search
                child = local_search(
                    child,
                    max_iterations=local_search_iterations
                )

                new_population.append(child)

                if len(new_population) == pop_size:
                    break

        new_population.sort(key=lambda x: x.makespan)
        population = new_population

    best_solution = min(population, key=lambda x: x.makespan)

    return best_solution
