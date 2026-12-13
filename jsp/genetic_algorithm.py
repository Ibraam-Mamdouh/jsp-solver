# import random
# import math
# from typing import List, Tuple, Dict, Optional
# from jsp.models import Operation, Job, JSPInstance
# from jsp.schedule import ScheduledOperation, Schedule
# from jsp.validation import is_valid
# import time
# from dataclasses import dataclass
# from jsp.selection import tournament_selection, roulette_wheel_selection, rank_selection
# from jsp.crossover import jox_crossover
# from jsp.mutation import swap_mutation, inversion_mutation


# class Chromosome:
#     def __init__(self,genes:list[int],instance:JSPInstance):
#         self.genes:List[int]=genes
#         self.instance:JSPInstance=instance
#         self.schedule:Optional[Schedule]=None
#         self.makespan:int=0
#         self.fitness:float=0.0
#         self.utilization:float = 0.0

#     def decode(self)->Schedule:
#         n_jobs=self.instance.n_jobs
#         n_machines=self.instance.n_machines
#         job_available_time=[0]*n_jobs
#         machine_available_time=[0]*n_machines
#         job_op_step=[0]*n_jobs

#         scheduled_ops: List[ScheduledOperation]=[]

#         for job_id in self.genes:
#             op_idx=job_op_step[job_id]
#             operation:Operation=self.instance.get_operation(job_id,op_idx)

#             mach=operation.machine
#             dur=operation.duration

#             start_time=max(job_available_time[job_id],machine_available_time[mach])
#             end_time=start_time+dur
#             scheduled_ops.append(
#                 ScheduledOperation(
#                     job_id=job_id,
#                     op_index=op_idx,
#                     machine=mach,
#                     start=start_time,
#                     end=end_time
#                 )
#             )  

#             job_available_time[job_id]=end_time
#             machine_available_time[mach]=end_time
#             job_op_step[job_id]+=1

#         self.schedule = Schedule(operations=scheduled_ops)
#         return self.schedule        

#     def evaluate(self) -> float:
#         if self.schedule is None:
#             self.decode()
#         self.makespan = self.schedule.makespan
#         # self.fitness = 1000.0 / self.makespan
#         #mariam
#         self.fitness = 1000.0 / max(1, self.makespan)
#         total_processing_time = sum(
#             op.duration for job in self.instance.jobs for op in job.operations
#         )
#         denom = self.instance.n_machines * self.makespan
#         self.utilization = round((total_processing_time / denom) * 100, 2) if denom > 0 else 0.0
#         #mariam
#         return self.fitness

#     # def clone(self) -> "Chromosome":
#     #         new_ind = Chromosome(genes=list(self.genes), instance=self.instance)
#     #         new_ind.schedule = self.schedule
#     #         new_ind.makespan = self.makespan
#     #         new_ind.fitness = self.fitness
#     #         return new_ind
#     #mariam
#     def clone(self) -> "Chromosome":
#         new_ind = Chromosome(genes=list(self.genes), instance=self.instance)
#         new_ind.schedule = None
#         new_ind.makespan = self.makespan
#         new_ind.fitness = self.fitness
#         new_ind.utilization = self.utilization
#         return new_ind
#     #mariam

# def generate_random_chromosome(instance:JSPInstance)->Chromosome:
#      genes=[]
#      for job in instance.jobs:
#          genes.extend([job.job_id]*job.n_operations)
#      random.shuffle(genes)

#      ind=Chromosome(genes=genes,instance=instance)
#      ind.evaluate()
#      return ind

# def generate_spt_chromosome(instance:JSPInstance)->Chromosome:
#      remaining_ops={job.job_id: list(job.operations) for job in instance.jobs}
#      genes=[]
#      while any(remaining_ops.values()):
#         candidates=[(j_id,ops[0].duration) for j_id,ops in remaining_ops.items() if ops]
#         best_job_id=min(candidates,key=lambda x:x[1])[0]
#         genes.append(best_job_id)
#         remaining_ops[best_job_id].pop(0)
#      ind=Chromosome(genes=genes,instance=instance)
#      ind.evaluate()
#      return ind   

    
# def create_initial_population(instance:JSPInstance,pop_size:int=50,include_spt:bool=True)->list[Chromosome]:
#     population:list[Chromosome]=[]
#     if include_spt:
#         population.append(generate_spt_chromosome(instance))

#     while len(population)<pop_size:
#         population.append(generate_random_chromosome(instance))
#     return population        

# @dataclass
# class GAResult:
#     """Stores the final output and progression metrics of a Genetic Algorithm run."""
#     best_chromosome: Chromosome
#     best_schedule: Schedule
#     best_makespan: int
#     best_utilization: float
#     generations_run: int
#     execution_time_sec: float
#     best_makespan_history: List[int]
#     avg_makespan_history: List[float]
#     best_fitness_history: List[float]


# def run_ga(
#     instance: JSPInstance,
#     pop_size: int = 50,
#     max_generations: int = 200,
#     crossover_rate: float = 0.8,
#     mutation_rate: float = 0.1,
#     elitism_count: int = 2,
#     stagnation_limit: int = 50,
#     selection_method: str = "tournament",   # "tournament", "roulette", or "rank"
#     tournament_k: int = 3,
#     mutation_method: str = "swap",          # "swap" or "inversion"
#     include_spt: bool = True,
#     seed: Optional[int] = None,
# ) -> GAResult:
#     """Runs the complete Genetic Algorithm loop for a given JSPInstance."""
#     if pop_size < 2:
#         raise ValueError("pop_size must be at least 2")
#     if not 0 <= elitism_count < pop_size:
#         raise ValueError("elitism_count must be between 0 and pop_size - 1")

#     start_time = time.perf_counter()
#     rng = random.Random(seed)
#     if seed is not None:
#        random.seed(seed)
#     # 1. Initialize & evaluate population (Generation 0)
#     population = create_initial_population(
#         instance=instance,
#         pop_size=pop_size,
#         include_spt=include_spt,
#     )

#     best_overall = min(population, key=lambda ind: ind.makespan).clone()
#     best_overall.evaluate()

#     best_makespan_history: List[int] = [best_overall.makespan]
#     avg_makespan_history: List[float] = [sum(ind.makespan for ind in population) / pop_size]
#     best_fitness_history: List[float] = [best_overall.fitness]

#     stagnant_generations = 0
#     generations_run = 0

#     def _select_parent(pop: List[Chromosome]) -> Chromosome:
#         if selection_method == "tournament":
#             return tournament_selection(pop, k=tournament_k, rng=rng)
#         elif selection_method == "roulette":
#             return roulette_wheel_selection(pop, rng=rng)
#         elif selection_method == "rank":
#             return rank_selection(pop, rng=rng)
#         else:
#             raise ValueError(f"Unknown selection_method: {selection_method}")

#     def _mutate_child(ind: Chromosome) -> Chromosome:
#         if mutation_method == "swap":
#             return swap_mutation(ind, mutation_rate=mutation_rate, rng=rng)
#         elif mutation_method == "inversion":
#             return inversion_mutation(ind, mutation_rate=mutation_rate, rng=rng)
#         else:
#             raise ValueError(f"Unknown mutation_method: {mutation_method}")

#     # 2. Evolutionary Generations Loop
#     for gen in range(1, max_generations + 1):
#         generations_run = gen

#         # Sort population by makespan ascending (best first) for Elitism
#         sorted_pop = sorted(population, key=lambda ind: ind.makespan)

#         # Elitism: carry top `elitism_count` individuals directly into the next generation
#         next_population: List[Chromosome] = []
#         for i in range(elitism_count):
#             elite = sorted_pop[i].clone()
#             elite.evaluate()
#             next_population.append(elite)

#         # Fill the rest of the new population via Selection -> Crossover -> Mutation
#         while len(next_population) < pop_size:
#             parent1 = _select_parent(population)
#             parent2 = _select_parent(population)

#             child1, child2 = jox_crossover(
#                 parent1, parent2, crossover_rate=crossover_rate, rng=rng
#             )

#             child1 = _mutate_child(child1)
#             next_population.append(child1)

#             if len(next_population) < pop_size:
#                 child2 = _mutate_child(child2)
#                 next_population.append(child2)

#         population = next_population

#         # Track generation statistics
#         gen_best = min(population, key=lambda ind: ind.makespan)
#         gen_avg = sum(ind.makespan for ind in population) / pop_size

#         if gen_best.makespan < best_overall.makespan:
#             best_overall = gen_best.clone()
#             best_overall.evaluate()
#             stagnant_generations = 0
#         else:
#             stagnant_generations += 1

#         best_makespan_history.append(best_overall.makespan)
#         avg_makespan_history.append(gen_avg)
#         best_fitness_history.append(best_overall.fitness)

#         # Early stopping if no improvement for `stagnation_limit` generations
#         if stagnation_limit > 0 and stagnant_generations >= stagnation_limit:
#             break

#     elapsed_time = time.perf_counter() - start_time

#     return GAResult(
#         best_chromosome=best_overall,
#         best_schedule=best_overall.schedule,
#         best_makespan=best_overall.makespan,
#         best_utilization=best_overall.utilization,
#         generations_run=generations_run,
#         execution_time_sec=round(elapsed_time, 4),
#         best_makespan_history=best_makespan_history,
#         avg_makespan_history=avg_makespan_history,
#         best_fitness_history=best_fitness_history,
#     )

import random
import math
import time
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional
from jsp.models import Operation, Job, JSPInstance
from jsp.schedule import ScheduledOperation, Schedule
from jsp.validation import is_valid


class Chromosome:
    def __init__(self, genes: list[int], instance: JSPInstance):
        self.genes: List[int] = genes
        self.instance: JSPInstance = instance
        self.schedule: Optional[Schedule] = None
        self.makespan: int = 0
        self.fitness: float = 0.0
        self.utilization: float = 0.0

    def decode(self) -> Schedule:
        n_jobs = self.instance.n_jobs
        n_machines = self.instance.n_machines
        job_available_time = [0] * n_jobs
        machine_available_time = [0] * n_machines
        job_op_step = [0] * n_jobs
        scheduled_ops: List[ScheduledOperation] = []
        for job_id in self.genes:
            op_idx = job_op_step[job_id]
            operation: Operation = self.instance.get_operation(job_id, op_idx)
            mach = operation.machine
            dur = operation.duration
            start_time = max(job_available_time[job_id], machine_available_time[mach])
            end_time = start_time + dur
            scheduled_ops.append(
                ScheduledOperation(
                    job_id=job_id,
                    op_index=op_idx,
                    machine=mach,
                    start=start_time,
                    end=end_time,
                )
            )
            job_available_time[job_id] = end_time
            machine_available_time[mach] = end_time
            job_op_step[job_id] += 1
        self.schedule = Schedule(operations=scheduled_ops)
        return self.schedule

    def evaluate(self) -> float:
        if self.schedule is None:
            self.decode()
        self.makespan = self.schedule.makespan
        self.fitness = 1000.0 / max(1, self.makespan)
        total_processing_time = sum(
            op.duration for job in self.instance.jobs for op in job.operations
        )
        denom = self.instance.n_machines * self.makespan
        self.utilization = round((total_processing_time / denom) * 100, 2) if denom > 0 else 0.0
        return self.fitness

    def clone(self) -> "Chromosome":
        new_ind = Chromosome(genes=list(self.genes), instance=self.instance)
        new_ind.schedule = None
        new_ind.makespan = self.makespan
        new_ind.fitness = self.fitness
        new_ind.utilization = self.utilization
        return new_ind


def generate_random_chromosome(instance: JSPInstance) -> Chromosome:
    genes = []
    for job in instance.jobs:
        genes.extend([job.job_id] * job.n_operations)
    random.shuffle(genes)
    ind = Chromosome(genes=genes, instance=instance)
    ind.evaluate()
    return ind

def generate_spt_chromosome(instance: JSPInstance) -> Chromosome:
    remaining_ops = {job.job_id: list(job.operations) for job in instance.jobs}
    genes = []
    while any(remaining_ops.values()):
        candidates = [(j_id, ops[0].duration) for j_id, ops in remaining_ops.items() if ops]
        best_job_id = min(candidates, key=lambda x: x[1])[0]
        genes.append(best_job_id)
        remaining_ops[best_job_id].pop(0)
    ind = Chromosome(genes=genes, instance=instance)
    ind.evaluate()
    return ind

def create_initial_population(
    instance: JSPInstance, pop_size: int = 50, include_spt: bool = True
) -> list[Chromosome]:
    population: list[Chromosome] = []
    if include_spt:
        population.append(generate_spt_chromosome(instance))

    while len(population) < pop_size:
        population.append(generate_random_chromosome(instance))
    return population



from jsp.selection import tournament_selection, roulette_wheel_selection, rank_selection
from jsp.crossover import jox_crossover
from jsp.mutation import swap_mutation, inversion_mutation
@dataclass
class GAResult:
    best_chromosome: Chromosome
    best_schedule: Schedule
    best_makespan: int
    best_utilization: float
    generations_run: int
    execution_time_sec: float
    best_makespan_history: List[int]
    avg_makespan_history: List[float]
    best_fitness_history: List[float]


def run_ga(
    instance: JSPInstance,
    pop_size: int = 50,
    max_generations: int = 200,
    crossover_rate: float = 0.8,
    mutation_rate: float = 0.1,
    elitism_count: int = 2,
    stagnation_limit: int = 50,
    selection_method: str = "tournament",   
    tournament_k: int = 3,
    mutation_method: str = "swap", 
    include_spt: bool = True,
    seed: Optional[int] = None,
) -> GAResult:
    if pop_size < 2:
        raise ValueError("pop_size must be at least 2")
    if not 0 <= elitism_count < pop_size:
        raise ValueError("elitism_count must be between 0 and pop_size - 1")
    start_time = time.perf_counter()
    rng = random.Random(seed)
    if seed is not None:
        random.seed(seed)
    population = create_initial_population(
        instance=instance,
        pop_size=pop_size,
        include_spt=include_spt,
    )
    best_overall = min(population, key=lambda ind: ind.makespan).clone()
    best_overall.evaluate()
    best_makespan_history: List[int] = [best_overall.makespan]
    avg_makespan_history: List[float] = [sum(ind.makespan for ind in population) / pop_size]
    best_fitness_history: List[float] = [best_overall.fitness]
    stagnant_generations = 0
    generations_run = 0

    def _select_parent(pop: List[Chromosome]) -> Chromosome:
        if selection_method == "tournament":
            return tournament_selection(pop, k=tournament_k, rng=rng)
        elif selection_method == "roulette":
            return roulette_wheel_selection(pop, rng=rng)
        elif selection_method == "rank":
            return rank_selection(pop, rng=rng)
        else:
            raise ValueError(f"Unknown selection_method: {selection_method}")

    def _mutate_child(ind: Chromosome) -> Chromosome:
        if mutation_method == "swap":
            return swap_mutation(ind, mutation_rate=mutation_rate, rng=rng)
        elif mutation_method == "inversion":
            return inversion_mutation(ind, mutation_rate=mutation_rate, rng=rng)
        else:
            raise ValueError(f"Unknown mutation_method: {mutation_method}")

    for gen in range(1, max_generations + 1):
        generations_run = gen
        sorted_pop = sorted(population, key=lambda ind: ind.makespan)
        next_population: List[Chromosome] = []
        for i in range(elitism_count):
            elite = sorted_pop[i].clone()
            elite.evaluate()
            next_population.append(elite)
        while len(next_population) < pop_size:
            parent1 = _select_parent(population)
            parent2 = _select_parent(population)
            child1, child2 = jox_crossover(
                parent1, parent2, crossover_rate=crossover_rate, rng=rng
            )
            child1 = _mutate_child(child1)
            next_population.append(child1)
            if len(next_population) < pop_size:
                child2 = _mutate_child(child2)
                next_population.append(child2)
        population = next_population
        gen_best = min(population, key=lambda ind: ind.makespan)
        gen_avg = sum(ind.makespan for ind in population) / pop_size
        if gen_best.makespan < best_overall.makespan:
            best_overall = gen_best.clone()
            best_overall.evaluate()
            stagnant_generations = 0
        else:
            stagnant_generations += 1
        best_makespan_history.append(best_overall.makespan)
        avg_makespan_history.append(gen_avg)
        best_fitness_history.append(best_overall.fitness)
        if stagnation_limit > 0 and stagnant_generations >= stagnation_limit:
            break
    elapsed_time = time.perf_counter() - start_time
    return GAResult(
        best_chromosome=best_overall,
        best_schedule=best_overall.schedule,
        best_makespan=best_overall.makespan,
        best_utilization=best_overall.utilization,
        generations_run=generations_run,
        execution_time_sec=round(elapsed_time, 4),
        best_makespan_history=best_makespan_history,
        avg_makespan_history=avg_makespan_history,
        best_fitness_history=best_fitness_history,
    )