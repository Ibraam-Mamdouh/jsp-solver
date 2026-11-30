import random
from jsp.genetic_algorithm import Chromosome

def generate_neighbor(chromosome: Chromosome) -> Chromosome:
    genes = chromosome.genes[:]

    possible_pairs = [
        (i, j)
        for i in range(len(genes))
        for j in range(i + 1, len(genes))
        if genes[i] != genes[j]
    ]

    if not possible_pairs:
        return chromosome.clone()


    i, j = random.choice(possible_pairs)

    genes[i], genes[j] = genes[j], genes[i]

    neighbor = Chromosome(
        genes=genes,
        instance=chromosome.instance
    )

    neighbor.evaluate()
    return neighbor

def local_search(
    chromosome: Chromosome,
    max_iterations: int = 100
) -> Chromosome:

    current = chromosome.clone()
    current.evaluate()

    for _ in range(max_iterations):

        neighbor = generate_neighbor(current)

        #only better solution
        if neighbor.makespan < current.makespan:
            current = neighbor

    return current
