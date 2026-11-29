
import random

from jsp.parser import load_instance
from jsp.memetic_algorithm import memetic_algorithm
from jsp.validation import is_valid
from random_instance import get_random_instance_name


def test_memetic_algorithm():

    random.seed()

    path = "data/jobshop1.txt"

    instance_name = get_random_instance_name(path)

    print("Selected Instance:", instance_name)

    instance = load_instance(path, instance_name)

    #run memetic
    best_solution = memetic_algorithm(
        instance,
        pop_size=20,
        generations=30,
        local_search_iterations=10
    )

    print("Best Makespan:", best_solution.makespan)

    #validate sol
    assert best_solution.makespan > 0

    assert is_valid(instance, best_solution.schedule)

    print("Schedule Valid: True")
    print("Memetic Algorithm Test Passed!")


if __name__ == "__main__":
    test_memetic_algorithm()
