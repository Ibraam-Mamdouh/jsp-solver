# import time
# try:
#     from jsp.models import JSPInstance
#     from jsp.schedule import Schedule, ScheduledOperation
#     from jsp.validation import validate_schedule
# except ImportError:
#     from models import JSPInstance
#     from schedule import Schedule, ScheduledOperation
#     from validation import validate_schedule

# def solve_backtracking(instance , time_limit=None):
#     start_wall_time = time.time()
    
#     best_makespan = float('inf')
#     best_scheduled_ops = None

#     job_next_op = {job.job_id: 0 for job in instance.jobs}
#     machine_free_time = {m: 0 for m in range(instance.n_machines)}
#     job_ready_time = {job.job_id: 0 for job in instance.jobs}
#     current_ops_schedule = [] 

#     def backtrack():
#         nonlocal best_makespan, best_scheduled_ops

#         if time_limit and (time.time() - start_wall_time) > time_limit:
#             return

#         if all(job_next_op[job.job_id] >= job.n_operations for job in instance.jobs):
#             current_makespan = max(job_ready_time.values())
#             if current_makespan < best_makespan:
#                 best_makespan = current_makespan
#                 best_scheduled_ops = list(current_ops_schedule)
#             return

#         for job in instance.jobs:
#             op_idx = job_next_op[job.job_id]
#             if op_idx < job.n_operations:
#                 op = job.operations[op_idx]
#                 machine = op.machine
#                 duration = op.duration

#                 start_time = max(job_ready_time[job.job_id], machine_free_time[machine])
#                 end_time = start_time + duration

#                 if start_time >= best_makespan:
#                     continue

#                 old_machine_time = machine_free_time[machine]
#                 old_job_time = job_ready_time[job.job_id]

#                 job_next_op[job.job_id] += 1
#                 machine_free_time[machine] = end_time
#                 job_ready_time[job.job_id] = end_time
                
#                 sched_op = ScheduledOperation(
#                     job_id=job.job_id,
#                     op_index=op_idx,
#                     machine=machine,
#                     start=start_time,  
#                     end=end_time       
#                 )
#                 current_ops_schedule.append(sched_op)

#                 backtrack()
#                 current_ops_schedule.pop()
#                 job_next_op[job.job_id] -= 1
#                 machine_free_time[machine] = old_machine_time
#                 job_ready_time[job.job_id] = old_job_time

#     backtrack()
#     if best_scheduled_ops is not None:
#         final_schedule = Schedule(operations=best_scheduled_ops)
#         errors = validate_schedule(instance, final_schedule)
#         if errors:
#             print("Validation Errors found in Backtracking schedule:", errors)
#         return final_schedule

#     return None

from __future__ import annotations
import time
from dataclasses import dataclass
from typing import List, Optional
from jsp.models import JSPInstance
from jsp.schedule import Schedule, ScheduledOperation
from jsp.validation import validate_schedule

@dataclass
class BacktrackingResult:
    """Stores the final output and search metrics of a Backtracking run."""
    best_schedule: Optional[Schedule]
    best_makespan: Optional[int]
    best_utilization: float
    states_explored: int
    pruned_branches: int
    execution_time_sec: float
    limit_reached: bool
    is_optimal: bool

def solve_backtracking(instance , max_states=10000):
    start_wall_time = time.perf_counter()
    if not isinstance(max_states, int) or max_states <= 0:
     raise ValueError("max_states must be a positive integer")
    best_makespan = float('inf')
    best_scheduled_ops = None
    states_explored = 0
    pruned_branches = 0
    limit_reached = False
    job_next_op = {job.job_id: 0 for job in instance.jobs}
    machine_free_time = {m: 0 for m in range(instance.n_machines)}
    job_ready_time = {job.job_id: 0 for job in instance.jobs}
    current_ops_schedule = [] 

    def backtrack():
        nonlocal best_makespan, best_scheduled_ops,states_explored,pruned_branches,limit_reached
        if states_explored >= max_states:
           limit_reached = True
           return
        states_explored += 1
        if all(job_next_op[job.job_id] >= job.n_operations for job in instance.jobs):
            current_makespan = max(job_ready_time.values())
            if current_makespan < best_makespan:
                best_makespan = current_makespan
                best_scheduled_ops = list(current_ops_schedule)
            return
        for job in instance.jobs:
            if limit_reached:
                break
            op_idx = job_next_op[job.job_id]
            if op_idx < job.n_operations:
                op = job.operations[op_idx]
                machine = op.machine
                duration = op.duration
                start_time = max(job_ready_time[job.job_id], machine_free_time[machine])
                end_time = start_time + duration
                if start_time >= best_makespan:
                    pruned_branches += 1
                    continue
                old_machine_time = machine_free_time[machine]
                old_job_time = job_ready_time[job.job_id]
                job_next_op[job.job_id] += 1
                machine_free_time[machine] = end_time
                job_ready_time[job.job_id] = end_time
                
                sched_op = ScheduledOperation(
                    job_id=job.job_id,
                    op_index=op_idx,
                    machine=machine,
                    start=start_time,  
                    end=end_time       
                )
                current_ops_schedule.append(sched_op)
                backtrack()
                current_ops_schedule.pop()
                job_next_op[job.job_id] -= 1
                machine_free_time[machine] = old_machine_time
                job_ready_time[job.job_id] = old_job_time

    backtrack()

    execution_time = time.perf_counter() - start_wall_time

    # print("States Explored:", states_explored)
    # print("Pruned Branches:", pruned_branches)
    # print("Execution Time:", round(execution_time, 4), "seconds")

    # if limit_reached:
    #     print("State Limit Reached")
    # else:
    #     print("Search Completed")

    # if best_scheduled_ops is None:
    #     print("No complete schedule found.")
    #     return None

    if best_scheduled_ops is None:
        return BacktrackingResult(
            best_schedule=None,
            best_makespan=None,
            best_utilization=0.0,
            states_explored=states_explored,
            pruned_branches=pruned_branches,
            execution_time_sec=round(execution_time, 4),
            limit_reached=limit_reached,
            is_optimal=False,
        )

    final_schedule = Schedule(operations=best_scheduled_ops)
    errors = validate_schedule(instance, final_schedule)
    if errors:
        print("Validation Errors:", errors)
    print("Best Makespan:", best_makespan)

    total_processing_time = sum(
        op.duration
        for job in instance.jobs
        for op in job.operations
    )

    utilization = round((
        total_processing_time /
        (instance.n_machines * best_makespan)
    ) * 100,2)

    print("Resource Utilization:", round(utilization, 2), "%")
    return BacktrackingResult(
        best_schedule=final_schedule,
        best_makespan=int(best_makespan),
        best_utilization=utilization,
        states_explored=states_explored,
        pruned_branches=pruned_branches,
        execution_time_sec=round(execution_time, 4),
        limit_reached=limit_reached,
        is_optimal=not limit_reached,
    )