from __future__ import annotations
import random
from typing import Optional
from jsp.genetic_algorithm import Chromosome
def swap_mutation(
    chromosome: Chromosome,
    mutation_rate: float = 0.1,
    rng: Optional[random.Random] = None,
) -> Chromosome:
    if not 0.0 <= mutation_rate <= 1.0:
        raise ValueError("mutation_rate must be between 0.0 and 1.0")
    rng = rng or random.Random()
    child = chromosome.clone()
    if len(child.genes) < 2 or rng.random() >= mutation_rate:
        child.evaluate()
        return child
    i = rng.randrange(len(child.genes))
    candidates = [j for j in range(len(child.genes)) if child.genes[j] != child.genes[i]]
    if not candidates:
        child.evaluate()
        return child
    j = rng.choice(candidates)
    child.genes[i], child.genes[j] = child.genes[j], child.genes[i]
    child.evaluate()
    return child
def inversion_mutation(
    chromosome: Chromosome,
    mutation_rate: float = 0.1,
    rng: Optional[random.Random] = None,
) -> Chromosome:
    if not 0.0 <= mutation_rate <= 1.0:
        raise ValueError("mutation_rate must be between 0.0 and 1.0")
    rng = rng or random.Random()
    child = chromosome.clone()
    if len(child.genes) < 2 or rng.random() >= mutation_rate:
        child.evaluate()
        return child
    i, j = sorted(rng.sample(range(len(child.genes)), 2))
    child.genes[i : j + 1] = reversed(child.genes[i : j + 1])
    child.evaluate()
    return child