# Job Shop Scheduling (JSP) Solver

A Python framework for the **Job Shop Scheduling Problem**, built for the AI310 / CS361 group project (Project 17).
The goal is to solve JSP instances with three algorithms: **Backtracking Search**, a **Genetic Algorithm (GA)** and a **Memetic Algorithm (MA)**.

This README documents the shared foundation every module builds on: problem representation, constraints, input validation and the benchmark loader.

---

## 1. Problem Description

A set of **jobs** must be processed on a set of **machines**.

- Each job is a strict, ordered sequence of **operations**.
- Each operation runs on one specific machine for a fixed **duration**.
- A **schedule** assigns a start time to every operation.

**Objective:** minimise the **makespan**, i.e. the time at which the last operation finishes.

### Constraints

A schedule is valid only if all of the following hold:

1. **Precedence:** inside a job, operation `k+1` cannot start before operation `k` ends.
2. **Machine capacity:** a machine processes at most one operation at a time.
3. **No preemption:** an operation runs continuously from its start to its end (`end - start` equals its duration).
4. **Completeness:** every operation of the instance is scheduled exactly once (nothing missing, duplicated or extra).

Start times must also be non-negative. Back-to-back operations are allowed (`start == previous end`).

### Example

| Job | Operations as (machine, duration) |
|---|---|
| 0 | (0, 3), (1, 2), (2, 2) |
| 1 | (0, 2), (2, 1), (1, 4) |
| 2 | (1, 4), (2, 3) |

One valid schedule for this instance has a makespan of **12**:

| Machine | Operations as job(op) start-end |
|---|---|
| 0 | job1(0) 0-2, job0(0) 2-5 |
| 1 | job2(0) 0-4, job1(2) 4-8, job0(1) 8-10 |
| 2 | job1(1) 2-3, job2(1) 4-7, job0(2) 10-12 |

---

## 2. Project Structure

```
jsp-solver/
├── data/
│   └── jobshop1.txt             # benchmark instances (OR-Library format)
├── jsp/
│   ├── __init__.py
│   ├── models.py                # Operation, Job, JSPInstance
│   ├── schedule.py              # ScheduledOperation, Schedule (+ makespan)
│   ├── parser.py                # load_instance(): read a benchmark by name
│   ├── validation.py            # validate_instance(), validate_schedule(), is_valid()
│   ├── backtracking.py          # Backtracking search (Branch & Bound)
│   ├── genetic_algorithm.py     # GA (run_ga): chromosomes, population, fitness
│   ├── selection.py             # GA selection operators
│   ├── crossover.py             # GA crossover (JOX)
│   ├── mutation.py              # GA mutation operators
│   ├── local_search.py          # local search used by the memetic algorithm
│   ├── memetic_algorithm.py     # MA (run_ma)
│   └── test_*.py                # unit tests (parser, schedule, validation, backtracking, GA, selection, crossover, mutation)
├── app.py                       # Streamlit GUI
├── visualization.py             # Gantt, convergence and comparison charts
├── random_instance.py           # helper: picks a random benchmark for the test scripts
├── test_local_search.py         # local search tests
├── test_memetic_algorithm.py    # memetic algorithm tests
├── pyproject.toml / poetry.lock # dependencies (Poetry)
├── .gitignore
└── README.md
```

**Requirements:** Python 3.9 or newer. The solvers use only the standard library; the GUI additionally needs `streamlit`, `pandas` and `matplotlib` (see Section 8).

---

## 3. Conventions (read this before writing code)

- **All indices start at 0:** `job_id`, machine ids and `op_index`.
- Machine ids are in the range `0 .. n_machines - 1`.
- Times and durations are **integers**.
- `op_index` is the position of the operation inside its job, so `(job_id, op_index)` identifies an operation uniquely.
- Import everything through the package: `from jsp.models import Operation`.

---

## 4. Core Classes

### Problem side (`jsp/models.py`)

| Class | Fields | Members |
|---|---|---|
| `Operation` (frozen) | `machine: int`, `duration: int` | |
| `Job` | `job_id: int`, `operations: list[Operation]` | `n_operations` (property) |
| `JSPInstance` | `name: str`, `n_jobs: int`, `n_machines: int`, `jobs: list[Job]` | `total_operations` (property), `get_operation(job_id, op_index)` |

### Solution side (`jsp/schedule.py`)

| Class | Fields | Members |
|---|---|---|
| `ScheduledOperation` (frozen) | `job_id`, `op_index`, `machine`, `start`, `end` (all `int`) | `duration` (property, `end - start`) |
| `Schedule` | `operations: list[ScheduledOperation]` | `makespan` (property, 0 if empty), `operations_on_machine(m)` (sorted by start), `get(job_id, op_index)` |

`Schedule.get` raises `ValueError` if the operation is not scheduled. `JSPInstance.get_operation` raises `ValueError` for an unknown job.

---

## 5. Functions

| Function | Module | Returns | Description |
|---|---|---|---|
| `load_instance(path, name)` | `jsp.parser` | `JSPInstance` | Loads one benchmark by name (e.g. `"ft06"`). Raises `FileNotFoundError` or `ValueError` (unknown name, malformed data). |
| `validate_instance(instance)` | `jsp.validation` | `list[str]` | Checks the problem itself: machine ids in range, durations > 0. Empty list = valid. |
| `validate_schedule(instance, schedule)` | `jsp.validation` | `list[str]` | Checks a solution against the four constraints. Returns **all** violations, each with a readable message. Empty list = valid. |
| `is_valid(instance, schedule)` | `jsp.validation` | `bool` | Shortcut for `validate_schedule(...) == []`. |

Error messages start with a category: `Instance Error`, `Completeness Error`, `Time Error`, `Data Consistency Error`, `Duration Error`, `Precedence Error`, `Machine Capacity Error`.

---

## 6. Usage

### Load a benchmark and validate it

```python
from pathlib import Path
from jsp.parser import load_instance
from jsp.validation import validate_instance

data_file = Path("data") / "jobshop1.txt"
instance = load_instance(str(data_file), "ft06")

print(instance.n_jobs, instance.n_machines, instance.total_operations)  # 6 6 36
print(instance.jobs[0].operations[0])  # Operation(machine=2, duration=1)

errors = validate_instance(instance)
print("Instance is valid" if not errors else errors)
```

### Build and validate a schedule

```python
from jsp.models import Operation, Job, JSPInstance
from jsp.schedule import Schedule, ScheduledOperation
from jsp.validation import validate_schedule, is_valid

instance = JSPInstance(
    name="example", n_jobs=3, n_machines=3,
    jobs=[
        Job(0, [Operation(0, 3), Operation(1, 2), Operation(2, 2)]),
        Job(1, [Operation(0, 2), Operation(2, 1), Operation(1, 4)]),
        Job(2, [Operation(1, 4), Operation(2, 3)]),
    ],
)

S = ScheduledOperation  # (job_id, op_index, machine, start, end)
schedule = Schedule([
    S(1, 0, 0, 0, 2), S(0, 0, 0, 2, 5),
    S(2, 0, 1, 0, 4), S(1, 2, 1, 4, 8), S(0, 1, 1, 8, 10),
    S(1, 1, 2, 2, 3), S(2, 1, 2, 4, 7), S(0, 2, 2, 10, 12),
])

print(is_valid(instance, schedule))   # True
print(schedule.makespan)              # 12
print(validate_schedule(instance, schedule))  # []
```

Run these snippets from the repository root.

---

## 7. Benchmark Data

`data/jobshop1.txt` holds 82 instances. Each one looks like this:

```
 instance ft06
 +++++++++++++++++++++++++++++
 Fisher and Thompson 6x6 instance, alternate name (mt06)
 6 6                      <- number of jobs, number of machines
 2  1  0  3  1  6 ...     <- one line per job: machine duration machine duration ...
```

The file contains the families abz (5), ft (3), la (40), orb (10), swv (20) and yn (4). The instances used in the experiments are `ft06`, `ft10`, `la01`-`la05` and `abz5`. Instance sizes (jobs x machines) of the main families:

| Family | Instances | Size |
|---|---|---|
| `ft` (Fisher & Thompson) | `ft06`, `ft10`, `ft20` | 6x6, 10x10, 20x5 |
| `la` (Lawrence) | `la01`-`la05` / `la06`-`la10` / `la11`-`la15` | 10x5 / 15x5 / 20x5 |
| | `la16`-`la20` / `la21`-`la25` / `la26`-`la30` | 10x10 / 15x10 / 20x10 |
| | `la31`-`la35` / `la36`-`la40` | 30x10 / 15x15 |
| `abz` (Adams, Balas, Zawack) | `abz5`-`abz6` / `abz7`-`abz9` | 10x10 / 20x15 |
| `orb` (Applegate & Cook) | `orb01`-`orb10` | 10x10 |

Instance names are case sensitive and match exactly (`abz5`, not `abz05`; `la01`, not `la1`).

---

## 8. Graphical User Interface (GUI)

The three solvers are wrapped in an interactive **Streamlit** web application (`app.py`). The user picks a problem and the parameters in the sidebar, then presses one button to run and compare all three algorithms.

### Running the application

```bash
pip install streamlit pandas matplotlib
streamlit run app.py
```

Run it from the repository root so the `data/` folder is found. The app opens in the browser (usually at `http://localhost:8501`).

### Features

- **Three input sources:** the built-in 3x3 sample, any of the 82 benchmark instances in `jobshop1.txt` (`ft06` is preselected), or a **custom instance** entered in an editable table (2 to 15 jobs / machines, durations 1 to 500). Custom input is validated and an error is shown if it is inconsistent.
- **Instance preview:** a table with one row per job and one column per operation, summary cards (name, jobs, machines, operations) and an expandable panel with the constraints and the objective.
- **Adjustable parameters:** see the table below.
- **Run & Compare Algorithms:** runs Backtracking, GA and MA on the chosen instance and checks every returned schedule with `is_valid`.
- **Results table and summary:** makespan, resource utilisation, execution time, search effort (states explored and pruned branches for Backtracking, generations for GA and MA), validity and status, plus a banner with the best makespan and the fastest run time. An expandable panel gives an automatic analysis of the results.
- **Charts:** bar charts comparing makespan and execution time, a convergence curve (best makespan per generation, GA vs MA) and a **Gantt chart** per algorithm in tabs.
- **Export:** below each Gantt chart a table lists the start, end and duration of every operation, and the schedule can be downloaded as a **CSV** file.

### Parameters

| Parameter | Range in the GUI | Default |
|---|---|---|
| Backtracking maximum number of states | 5,000 - 500,000 (step 5,000) | 100,000 |
| Population size (GA and MA) | 10 - 100 | 50 |
| Maximum generations (GA and MA) | 10 - 300 | 100 |
| Crossover rate | 0.1 - 1.0 | 0.8 |
| Mutation rate | 0.01 - 0.5 | 0.1 |
| Selection method (GA and MA) | tournament / roulette / rank | tournament |
| Mutation method (GA and MA) | swap / inversion | swap |
| Local-search iterations (MA) | 5 - 50 | 15 |

### Backtracking status

- `Optimal`: the search finished before the state limit, so the makespan is proven optimal.
- `State Limit (N)`: the limit was reached; the schedule is the best one found so far.
- `No solution in N states`: no complete schedule was found within the limit.

GA and MA report `Max Generations`, or `Converged (Early Stop)` when the best makespan stopped improving for several consecutive generations.

---

## 9. Project Modules

| Responsibility | Main code | Status |
|---|---|---|
| Problem representation, constraints, input validation, documentation | `models`, `schedule`, `parser`, `validation` | done |
| Backtracking search (Branch & Bound pruning, state limit) + tests | `backtracking.py` | done |
| GA: chromosomes, initial population (SPT heuristic), fitness function | `genetic_algorithm.py` | done |
| GA: selection, crossover (JOX), mutation, generations | `selection.py`, `crossover.py`, `mutation.py`, `run_ga` | done |
| Memetic algorithm: local search + tests | `local_search.py`, `memetic_algorithm.py` (`run_ma`) | done |
| User interface, visualisation, performance comparison | `app.py`, `visualization.py` | done |