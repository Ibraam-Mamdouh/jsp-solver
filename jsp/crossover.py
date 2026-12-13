# """Crossover operator: Job-based Order Crossover (JOX)."""
# from __future__ import annotations

# import random
# from typing import Optional

# # Operation-based chromosome: each job id appears once per operation of that
# # job, e.g. [0, 1, 0, 2, 1, 2]. Any permutation decodes to a valid schedule.
# Chromosome = list[int]


# def _jox_child(a: Chromosome, b: Chromosome, keep: set[int]) -> Chromosome:
#     """Keep genes of the `keep` jobs from a at their positions;
#     fill the remaining positions from b in b's order."""
#     fill = (g for g in b if g not in keep)
#     return [g if g in keep else next(fill) for g in a]


# def jox_crossover(
#     parent1: Chromosome,
#     parent2: Chromosome,
#     rng: Optional[random.Random] = None,
# ) -> tuple[Chromosome, Chromosome]:
#     """Job-based Order Crossover (JOX). Returns two children."""
#     rng = rng or random.Random()
#     if len(parent1) != len(parent2):
#         raise ValueError("parents must have the same length")

#     jobs = sorted(set(parent1))
#     if len(jobs) < 2:
#         return parent1[:], parent2[:]

#     keep = set(rng.sample(jobs, rng.randint(1, len(jobs) - 1)))
#     return _jox_child(parent1, parent2, keep), _jox_child(parent2, parent1, keep)

from __future__ import annotations
import random
from typing import Optional
from jsp.genetic_algorithm import Chromosome

def _jox_genes(genes_a: list[int], genes_b: list[int], keep: set[int]) -> list[int]:
    """Keep genes belonging to `keep` jobs from `genes_a` at their original indices,
    and fill the remaining slots from `genes_b` preserving their relative order."""
    fill = (g for g in genes_b if g not in keep)
    return [g if g in keep else next(fill) for g in genes_a]
def jox_crossover(
    parent1: Chromosome,
    parent2: Chromosome,
    crossover_rate: float = 0.8,
    rng: Optional[random.Random] = None,
) -> tuple[Chromosome, Chromosome]:
    if not 0.0 <= crossover_rate <= 1.0:
        raise ValueError("crossover_rate must be between 0.0 and 1.0")

    if len(parent1.genes) != len(parent2.genes):
        raise ValueError("Parents must have the same chromosome length")

    rng = rng or random.Random()
    if rng.random() >= crossover_rate:
        child1 = parent1.clone()
        child2 = parent2.clone()
        child1.evaluate()
        child2.evaluate()
        return child1, child2

    jobs = sorted(set(parent1.genes))
    if len(jobs) < 2:
        child1 = parent1.clone()
        child2 = parent2.clone()
        child1.evaluate()
        child2.evaluate()
        return child1, child2

    keep = set(rng.sample(jobs, rng.randint(1, len(jobs) - 1)))
    child1_genes = _jox_genes(parent1.genes, parent2.genes, keep)
    child2_genes = _jox_genes(parent2.genes, parent1.genes, keep)
    child1 = Chromosome(genes=child1_genes, instance=parent1.instance)
    child2 = Chromosome(genes=child2_genes, instance=parent2.instance)
    child1.evaluate()
    child2.evaluate()
    return child1, child2