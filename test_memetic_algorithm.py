import unittest
from pathlib import Path

from jsp.parser import load_instance
from jsp.memetic_algorithm import run_ma
from jsp.validation import is_valid


class TestMemeticAlgorithm(unittest.TestCase):
    FILE_PATH = str(Path(__file__).resolve().parent / "Data" / "jobshop1.txt")

    def test_memetic_algorithm_produces_valid_schedule(self):
        try:
            instance = load_instance(self.FILE_PATH, "ft06")
        except FileNotFoundError:
            self.skipTest(f"Data file not found at {self.FILE_PATH}")

        result = run_ma(
            instance,
            pop_size=20,
            max_generations=30,
            local_search_iterations=10,
            seed=42,
        )

        # Support both Result dataclass (best_schedule/best_makespan) and Chromosome return types
        schedule = getattr(result, "best_schedule", getattr(result, "schedule", None))
        makespan = getattr(result, "best_makespan", getattr(result, "makespan", None))

        self.assertIsNotNone(schedule)
        self.assertGreater(makespan, 0)
        self.assertTrue(is_valid(instance, schedule))


if __name__ == "__main__":
    unittest.main()