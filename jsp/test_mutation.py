import random
import unittest
from collections import Counter

from jsp.models import Operation, Job, JSPInstance
from jsp.genetic_algorithm import Chromosome
from jsp.mutation import swap_mutation, inversion_mutation


def _make_dummy_instance() -> JSPInstance:
    """Creates a minimal 3x2 JSPInstance matching genes [0, 1, 0, 2, 1, 2]."""
    jobs = [
        Job(job_id=0, operations=[Operation(machine=0, duration=2), Operation(machine=1, duration=3)]),
        Job(job_id=1, operations=[Operation(machine=1, duration=2), Operation(machine=0, duration=1)]),
        Job(job_id=2, operations=[Operation(machine=0, duration=1), Operation(machine=1, duration=2)]),
    ]
    return JSPInstance(name="Test3x2", n_jobs=3, n_machines=2, jobs=jobs)

class TestMutation(unittest.TestCase):

    def setUp(self):
        self.instance = _make_dummy_instance()
        self.chrom = Chromosome(genes=[0, 1, 0, 2, 1, 2], instance=self.instance)

    def test_swap_rate_one_swaps_two_positions(self):
        rng = random.Random(7)
        for _ in range(100):
            m = swap_mutation(self.chrom, mutation_rate=1.0, rng=rng)
            diff = [i for i in range(len(self.chrom.genes)) if self.chrom.genes[i] != m.genes[i]]
            self.assertIn(len(diff), (0, 2))
            self.assertEqual(Counter(m.genes), Counter(self.chrom.genes))

    def test_inversion_rate_one_keeps_gene_counts(self):
        rng = random.Random(7)
        for _ in range(100):
            m = inversion_mutation(self.chrom, mutation_rate=1.0, rng=rng)
            self.assertEqual(Counter(m.genes), Counter(self.chrom.genes))

    def test_rate_zero_changes_nothing(self):
        m_swap = swap_mutation(self.chrom, mutation_rate=0.0, rng=random.Random(1))
        m_inv = inversion_mutation(self.chrom, mutation_rate=0.0, rng=random.Random(1))
        self.assertEqual(m_swap.genes, self.chrom.genes)
        self.assertEqual(m_inv.genes, self.chrom.genes)

    def test_input_not_modified(self):
        swap_mutation(self.chrom, mutation_rate=1.0, rng=random.Random(3))
        inversion_mutation(self.chrom, mutation_rate=1.0, rng=random.Random(3))
        self.assertEqual(self.chrom.genes, [0, 1, 0, 2, 1, 2])

    def test_edge_cases(self):
        single = Chromosome(genes=[0], instance=self.instance)
        same = Chromosome(genes=[0, 0], instance=self.instance)
        self.assertEqual(swap_mutation(single, mutation_rate=1.0).genes, [0])
        self.assertEqual(swap_mutation(same, mutation_rate=1.0).genes, [0, 0])
        with self.assertRaises(ValueError):
            swap_mutation(self.chrom, mutation_rate=1.5)


if __name__ == "__main__":
    unittest.main()