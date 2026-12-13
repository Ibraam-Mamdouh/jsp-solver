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