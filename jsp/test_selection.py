import random
import unittest

from jsp.models import Operation, Job, JSPInstance
from jsp.genetic_algorithm import Chromosome
from jsp.selection import tournament_selection, roulette_wheel_selection, rank_selection


def _make_dummy_instance() -> JSPInstance:
    """Creates a minimal 2x2 JSPInstance for testing Chromosome selection."""
    jobs = [
        Job(job_id=0, operations=[Operation(machine=0, duration=2), Operation(machine=1, duration=3)]),
        Job(job_id=1, operations=[Operation(machine=1, duration=2), Operation(machine=0, duration=1)]),
    ]
    return JSPInstance(name="Test2x2", n_jobs=2, n_machines=2, jobs=jobs)


class TestSelection(unittest.TestCase):

    def setUp(self):
        self.instance = _make_dummy_instance()
        c1 = Chromosome(genes=[0, 1, 0, 1], instance=self.instance)
        c2 = Chromosome(genes=[1, 0, 1, 0], instance=self.instance)
        c3 = Chromosome(genes=[0, 0, 1, 1], instance=self.instance)
        # Set explicit fitness values (higher fitness = better individual)
        c1.fitness = 100.0
        c2.fitness = 250.0
        c3.fitness = 150.0
        self.pop = [c1, c2, c3]

    def test_tournament_returns_best_when_k_equals_population(self):
        winner = tournament_selection(self.pop, k=3, rng=random.Random(42))
        self.assertEqual(winner.genes, [1, 0, 1, 0])
        self.assertEqual(winner.fitness, 250.0)

    def test_returns_an_independent_clone(self):
        winner = tournament_selection(self.pop, k=3, rng=random.Random(42))
        winner.genes.append(99)
        self.assertEqual(self.pop[1].genes, [1, 0, 1, 0])

    def test_roulette_and_rank_return_valid_chromosomes(self):
        rng = random.Random(7)
        r_winner = roulette_wheel_selection(self.pop, rng=rng)
        k_winner = rank_selection(self.pop, rng=rng)
        self.assertIn(r_winner.genes, [c.genes for c in self.pop])
        self.assertIn(k_winner.genes, [c.genes for c in self.pop])

    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):
            tournament_selection([], k=2)
        with self.assertRaises(ValueError):
            tournament_selection([self.pop[0]], k=2)


if __name__ == "__main__":
    unittest.main()