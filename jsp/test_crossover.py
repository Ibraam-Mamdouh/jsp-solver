import random
import unittest
from collections import Counter

from jsp.models import Operation, Job, JSPInstance
from jsp.genetic_algorithm import Chromosome
from jsp.crossover import jox_crossover


def _make_dummy_instance() -> JSPInstance:
    """Creates a minimal 3x2 JSPInstance matching genes [0, 1, 0, 2, 1, 2]."""
    jobs = [
        Job(job_id=0, operations=[Operation(machine=0, duration=2), Operation(machine=1, duration=3)]),
        Job(job_id=1, operations=[Operation(machine=1, duration=2), Operation(machine=0, duration=1)]),
        Job(job_id=2, operations=[Operation(machine=0, duration=1), Operation(machine=1, duration=2)]),
    ]
    return JSPInstance(name="Test3x2", n_jobs=3, n_machines=2, jobs=jobs)

class TestJoxCrossover(unittest.TestCase):

    def setUp(self):
        self.instance = _make_dummy_instance()
        self.p1 = Chromosome(genes=[0, 1, 0, 2, 1, 2], instance=self.instance)
        self.p2 = Chromosome(genes=[2, 0, 1, 1, 2, 0], instance=self.instance)

    def test_crossover_rate_zero_returns_clones(self):
        c1, c2 = jox_crossover(self.p1, self.p2, crossover_rate=0.0, rng=random.Random(42))
        self.assertEqual(c1.genes, self.p1.genes)
        self.assertEqual(c2.genes, self.p2.genes)

    def test_children_keep_gene_counts(self):
        rng = random.Random(42)
        for _ in range(100):
            c1, c2 = jox_crossover(self.p1, self.p2, crossover_rate=1.0, rng=rng)
            self.assertEqual(Counter(c1.genes), Counter(self.p1.genes))
            self.assertEqual(Counter(c2.genes), Counter(self.p1.genes))

    def test_parents_not_modified(self):
        jox_crossover(self.p1, self.p2, crossover_rate=1.0, rng=random.Random(1))
        self.assertEqual(self.p1.genes, [0, 1, 0, 2, 1, 2])
        self.assertEqual(self.p2.genes, [2, 0, 1, 1, 2, 0])

    def test_different_lengths_raise(self):
        bad_p1 = Chromosome(genes=[0, 1], instance=self.instance)
        bad_p2 = Chromosome(genes=[0, 1, 1], instance=self.instance)
        with self.assertRaises(ValueError):
            jox_crossover(bad_p1, bad_p2, crossover_rate=1.0)


if __name__ == "__main__":
    unittest.main()