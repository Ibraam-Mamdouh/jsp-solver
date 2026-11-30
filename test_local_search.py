
import random

from jsp.parser import load_instance
from jsp.genetic_algorithm import generate_random_chromosome
from jsp.local_search import local_search
from jsp.validation import is_valid
from random_instance import get_random_instance_name


def test_local_search():

    random.seed()

    path = "data/jobshop1.txt"

    instance_name = get_random_instance_name(path)

    print("Selected Instance:", instance_name)

    instance = load_instance(path, instance_name)

    initial_solution = generate_random_chromosome(instance)

    #run local search
    final_solution = local_search(
        initial_solution,
        max_iterations=100
    )

    print("Initial Makespan:", initial_solution.makespan)
    print("Final Makespan:", final_solution.makespan)

    #validate final sol
    assert is_valid(instance, final_solution.schedule)

    assert final_solution.makespan <= initial_solution.makespan

    print("Schedule Valid: True")
    print("Local Search Test Passed!")

if __name__ == "__main__":
    test_local_search()
