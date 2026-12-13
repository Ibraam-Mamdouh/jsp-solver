import random
import unittest
from pathlib import Path

from jsp.parser import load_instance
from jsp.genetic_algorithm import generate_random_chromosome
from jsp.local_search import local_search
from jsp.validation import is_valid


class TestLocalSearch(unittest.TestCase):
    FILE_PATH = str(Path(__file__).resolve().parent / "Data" / "jobshop1.txt")

    def test_local_search_improves_or_maintains_makespan(self):
        try:
            instance = load_instance(self.FILE_PATH, "ft06")
        except FileNotFoundError:
            self.skipTest(f"Data file not found at {self.FILE_PATH}")

        random.seed(42)
        initial_solution = generate_random_chromosome(instance)

        final_solution = local_search(
            initial_solution,
            max_iterations=100,
        )

        self.assertTrue(is_valid(instance, final_solution.schedule))
        self.assertLessEqual(final_solution.makespan, initial_solution.makespan)
        self.assertIsNot(final_solution, initial_solution)


if __name__ == "__main__":
    unittest.main()