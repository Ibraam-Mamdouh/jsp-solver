# import time
# import random
# import pandas as pd
# import streamlit as st

# from jsp.models import Operation, Job, JSPInstance
# from jsp.parser import load_instance
# from jsp.validation import is_valid, validate_instance
# from jsp.backtracking import solve_backtracking
# from jsp.genetic_algorithm import Chromosome, create_initial_population
# from jsp.selection import tournament_selection
# from jsp.crossover import jox_crossover
# from jsp.mutation import swap_mutation
# from jsp.local_search import local_search
# from visualization import plot_gantt_chart, plot_convergence, plot_comparison_bars


# def run_ga_with_history(instance: JSPInstance, pop_size=50, generations=100, crossover_rate=0.8, mutation_rate=0.1):
#     population = create_initial_population(instance, pop_size=pop_size)
#     population.sort(key=lambda x: x.makespan)
#     history = [population[0].makespan]

#     for _ in range(generations):
#         new_population = [population[0].clone()]
#         while len(new_population) < pop_size:
#             genes_pop = [ind.genes for ind in population]
#             fitnesses = [ind.makespan for ind in population]
#             p1 = tournament_selection(genes_pop, fitnesses)
#             p2 = tournament_selection(genes_pop, fitnesses)

#             if random.random() < crossover_rate:
#                 c1_genes, c2_genes = jox_crossover(p1, p2)
#             else:
#                 c1_genes, c2_genes = p1[:], p2[:]

#             for c_genes in [c1_genes, c2_genes]:
#                 c_genes = swap_mutation(c_genes, mutation_rate)
#                 child = Chromosome(genes=c_genes, instance=instance)
#                 child.evaluate()
#                 new_population.append(child)
#                 if len(new_population) == pop_size:
#                     break

#         new_population.sort(key=lambda x: x.makespan)
#         population = new_population
#         history.append(population[0].makespan)

#     best = min(population, key=lambda x: x.makespan)
#     return best.schedule, history


# def run_ma_with_history(instance: JSPInstance, pop_size=45, generations=100, crossover_rate=0.8, mutation_rate=0.1, ls_iter=15):
#     population = create_initial_population(instance, pop_size=pop_size)
#     population.sort(key=lambda x: x.makespan)
#     history = [population[0].makespan]

#     for _ in range(generations):
#         new_population = [population[0].clone()]
#         while len(new_population) < pop_size:
#             genes_pop = [ind.genes for ind in population]
#             fitnesses = [ind.makespan for ind in population]
#             p1 = tournament_selection(genes_pop, fitnesses)
#             p2 = tournament_selection(genes_pop, fitnesses)

#             if random.random() < crossover_rate:
#                 c1_genes, c2_genes = jox_crossover(p1, p2)
#             else:
#                 c1_genes, c2_genes = p1[:], p2[:]

#             for c_genes in [c1_genes, c2_genes]:
#                 c_genes = swap_mutation(c_genes, mutation_rate)
#                 child = Chromosome(genes=c_genes, instance=instance)
#                 child.evaluate()
#                 child = local_search(child, max_iterations=ls_iter)
#                 new_population.append(child)
#                 if len(new_population) == pop_size:
#                     break

#         new_population.sort(key=lambda x: x.makespan)
#         population = new_population
#         history.append(population[0].makespan)

#     best = min(population, key=lambda x: x.makespan)
#     return best.schedule, history


# def get_sample_3x3() -> JSPInstance:
#     jobs = [
#         Job(0, [Operation(0, 3), Operation(1, 2), Operation(2, 2)]),
#         Job(1, [Operation(0, 2), Operation(2, 1), Operation(1, 4)]),
#         Job(2, [Operation(1, 4), Operation(2, 3), Operation(0, 1)]),
#     ]
#     return JSPInstance(name="Sample_3x3", n_jobs=3, n_machines=3, jobs=jobs)


# def get_available_instances(filepath: str) -> list[str]:
#     names = []
#     try:
#         with open(filepath, "r", encoding="utf-8") as f:
#             for line in f:
#                 parts = line.strip().split()
#                 if len(parts) == 2 and parts[0].lower() == "instance":
#                     names.append(parts[1])
#     except FileNotFoundError:
#         pass
#     return names


# def parse_custom_input(text: str, name: str = "Custom_Instance") -> JSPInstance:
#     lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
#     jobs = []
#     max_machine = -1
#     for job_id, line in enumerate(lines):
#         tokens = [int(x) for x in line.split()]
#         if len(tokens) % 2 != 0:
#             raise ValueError(f"Job {job_id} must have pairs of (machine duration).")
#         ops = []
#         for i in range(0, len(tokens), 2):
#             m, d = tokens[i], tokens[i + 1]
#             max_machine = max(max_machine, m)
#             ops.append(Operation(machine=m, duration=d))
#         jobs.append(Job(job_id=job_id, operations=ops))
#     return JSPInstance(name=name, n_jobs=len(jobs), n_machines=max_machine + 1, jobs=jobs)


# def instance_to_dataframe(instance: JSPInstance) -> pd.DataFrame:
#     rows = []
#     for job in instance.jobs:
#         row = {"Job": f"Job {job.job_id}"}
#         for idx, op in enumerate(job.operations):
#             row[f"Op {idx}"] = f"M{op.machine} ({op.duration}u)"
#         rows.append(row)
#     return pd.DataFrame(rows)


# # --- Page Config & Custom Styling ---
# st.set_page_config(page_title="JSP Solver | AI Project", page_icon="⚙️", layout="wide")

# st.markdown(
#     """
#     <style>
#         .block-container {
#             padding-top: 1.5rem;
#             padding-bottom: 2rem;
#         }
#         .hero-banner {
#             background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
#             padding: 1.8rem 2rem;
#             border-radius: 12px;
#             color: white;
#             margin-bottom: 1.5rem;
#             box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
#         }
#         .hero-banner h1 {
#             margin: 0;
#             font-size: 2.1rem;
#             font-weight: 700;
#             color: white;
#         }
#         .hero-banner p {
#             margin: 0.5rem 0 0 0;
#             font-size: 1.05rem;
#             opacity: 0.92;
#         }
#         div[data-testid="metric-container"] {
#             background-color: #f8fafc;
#             border: 1px solid #e2e8f0;
#             padding: 1rem;
#             border-radius: 10px;
#             box-shadow: 0 1px 3px rgba(0,0,0,0.05);
#         }
#     </style>
#     """,
#     unsafe_allow_html=True,
# )

# # --- Hero Banner ---

# st.markdown(
#     """
#     <div class="hero-banner">
#         <h1>⚙️ Job Shop Scheduling Problem (JSP) Solver</h1>
#         <p>Intelligent Optimization & Comparative Analysis: <b>Backtracking Search</b> vs. <b>Genetic Algorithm (GA)</b> vs. <b>Memetic Algorithm (MA)</b></p>
#     </div>
#     """,
#     unsafe_allow_html=True,
# )

# # --- Sidebar Configuration ---
# st.sidebar.header("1. Problem Instance")
# source_option = st.sidebar.radio(
#     "Select Input Source:",
#     ["Built-in Small (3x3)", "Benchmark Dataset (jobshop1.txt)", "Custom Manual Input"],
# )

# instance = None
# if source_option == "Built-in Small (3x3)":
#     instance = get_sample_3x3()
# elif source_option == "Benchmark Dataset (jobshop1.txt)":
#     data_path = "Data/jobshop1.txt"
#     available = get_available_instances(data_path)
#     if available:
#         default_idx = available.index("ft06") if "ft06" in available else 0
#         selected_name = st.sidebar.selectbox("Choose Benchmark Instance:", available, index=default_idx)
#         instance = load_instance(data_path, selected_name)
#     else:
#         st.sidebar.error("Data/jobshop1.txt not found! Falling back to 3x3 sample.")
#         instance = get_sample_3x3()
# else:
#     st.sidebar.markdown("Enter each job on a new line as `machine duration` pairs:")
#     sample_text = "0 3 1 2 2 2\n0 2 2 1 1 4\n1 4 2 3 0 1"
#     custom_text = st.sidebar.text_area("Jobs Definition:", value=sample_text, height=120)
#     try:
#         instance = parse_custom_input(custom_text)
#         errs = validate_instance(instance)
#         if errs:
#             st.sidebar.error("\n".join(errs))
#             instance = None
#     except Exception as e:
#         st.sidebar.error(f"Invalid input format: {e}")

# st.sidebar.header("2. Algorithm Parameters")
# bt_timeout = st.sidebar.slider("Backtracking Time Limit (sec)", 1, 30, 5)
# pop_size = st.sidebar.slider("Population Size (GA & MA)", 10, 100, 40)
# generations = st.sidebar.slider("Generations (GA & MA)", 10, 300, 80)
# crossover_rate = st.sidebar.slider("Crossover Rate", 0.1, 1.0, 0.8)
# mutation_rate = st.sidebar.slider("Mutation Rate", 0.01, 0.5, 0.15)
# ls_iterations = st.sidebar.slider("Local Search Iterations (MA)", 5, 50, 15)

# # --- Top Dashboard KPI Cards & Input Preview ---

# if instance:
#     k1, k2, k3, k4 = st.columns(4)
#     k1.metric("Selected Instance", instance.name)
#     k2.metric("Total Jobs", instance.n_jobs)
#     k3.metric("Total Machines", instance.n_machines)
#     k4.metric("Total Operations", instance.total_operations)

#     with st.expander("📋 View Problem Routing & Processing Times Matrix", expanded=False):
#         st.caption("Format: `M<machine_id> (<duration> units)` in sequential operation order.")
#         st.dataframe(instance_to_dataframe(instance), use_container_width=True, hide_index=True)

#     st.markdown("---")

#     col_btn, col_note = st.columns([1, 3])
#     with col_btn:
#         run_clicked = st.button("🚀 Run & Compare Algorithms", type="primary", use_container_width=True)
#     with col_note:
#         st.caption("Executes Backtracking, Genetic Algorithm, and Memetic Algorithm on the active instance and generates comparative charts.")

#     if run_clicked:
#         results = []
#         schedules = {}
#         progress = st.progress(0, text="Starting optimization...")

#         # 1. Backtracking Search
#         progress.progress(10, text="⏳ Step 1/3: Running Backtracking Search...")
#         t0 = time.perf_counter()
#         bt_sched = solve_backtracking(instance, time_limit=bt_timeout)
#         bt_time = time.perf_counter() - t0
#         if bt_sched:
#             schedules["Backtracking"] = bt_sched
#             results.append({
#                 "Algorithm": "Backtracking",
#                 "Makespan": bt_sched.makespan,
#                 "Execution Time (s)": round(bt_time, 4),
#                 "Valid Schedule": "✅ Yes" if is_valid(instance, bt_sched) else "❌ No",
#                 "Status": "Optimal / Best Found",
#             })
#         else:
#             results.append({
#                 "Algorithm": "Backtracking",
#                 "Makespan": None,
#                 "Execution Time (s)": round(bt_time, 4),
#                 "Valid Schedule": "⚠️ N/A",
#                 "Status": f"Timeout ({bt_timeout}s)",
#             })

#         # 2. Genetic Algorithm
#         progress.progress(40, text="🧬 Step 2/3: Evolving Genetic Algorithm (GA)...")
#         t0 = time.perf_counter()
#         ga_sched, ga_hist = run_ga_with_history(
#             instance, pop_size=pop_size, generations=generations,
#             crossover_rate=crossover_rate, mutation_rate=mutation_rate
#         )
#         ga_time = time.perf_counter() - t0
#         schedules["Genetic Algorithm (GA)"] = ga_sched
#         results.append({
#             "Algorithm": "Genetic Algorithm (GA)",
#             "Makespan": ga_sched.makespan,
#             "Execution Time (s)": round(ga_time, 4),
#             "Valid Schedule": "✅ Yes" if is_valid(instance, ga_sched) else "❌ No",
#             "Status": "Completed",
#         })

#         # 3. Memetic Algorithm
#         progress.progress(70, text="🧠 Step 3/3: Running Memetic Algorithm (MA + Local Search)...")
#         t0 = time.perf_counter()
#         ma_sched, ma_hist = run_ma_with_history(
#             instance, pop_size=pop_size, generations=generations,
#             crossover_rate=crossover_rate, mutation_rate=mutation_rate, ls_iter=ls_iterations
#         )
#         ma_time = time.perf_counter() - t0
#         schedules["Memetic Algorithm (MA)"] = ma_sched
#         results.append({
#             "Algorithm": "Memetic Algorithm (MA)",
#             "Makespan": ma_sched.makespan,
#             "Execution Time (s)": round(ma_time, 4),
#             "Valid Schedule": "✅ Yes" if is_valid(instance, ma_sched) else "❌ No",
#             "Status": "Completed",
#         })

#         progress.progress(100, text="✅ All algorithms completed!")
#         time.sleep(0.3)
#         progress.empty()

#         # Highlight Best Winner
#         valid_results = [r for r in results if r["Makespan"] is not None]
#         if valid_results:
#             winner = min(valid_results, key=lambda x: x["Makespan"])
#             st.success(f"🏆 **Best Schedule Found by {winner['Algorithm']}** with a Makespan of **{winner['Makespan']}** units (in {winner['Execution Time (s)']}s).")

#         # Display Performance Comparison
#         st.subheader("📊 1. Performance Comparison Table")
#         df = pd.DataFrame(results)
#         st.dataframe(df, use_container_width=True, hide_index=True)

#         col1, col2 = st.columns(2)
#         with col1:
#             st.subheader("📈 2. Makespan & Runtime Comparison")
#             st.pyplot(plot_comparison_bars(df))
#         with col2:
#             st.subheader("📉 3. Convergence Curve (GA vs MA)")
#             st.pyplot(plot_convergence(ga_hist, ma_hist))

#         # Display Gantt Charts
#         st.subheader("🗓️ 4. Generated Schedules (Gantt Charts)")
#         tabs = st.tabs(list(schedules.keys()))
#         for tab, (algo_name, sched) in zip(tabs, schedules.items()):
#             with tab:
#                 st.pyplot(plot_gantt_chart(sched, instance.n_machines, instance.n_jobs, title=f"{algo_name} - {instance.name}"))

import time
import pandas as pd
import streamlit as st
from jsp.models import Operation, Job, JSPInstance
from jsp.parser import load_instance
from jsp.validation import is_valid, validate_instance
from jsp.backtracking import solve_backtracking
from jsp.genetic_algorithm import run_ga
from jsp.memetic_algorithm import run_ma
from visualization import plot_gantt_chart, plot_convergence, plot_comparison_bars


def get_sample_3x3() -> JSPInstance:
    jobs = [
        Job(0, [Operation(0, 3), Operation(1, 2), Operation(2, 2)]),
        Job(1, [Operation(0, 2), Operation(2, 1), Operation(1, 4)]),
        Job(2, [Operation(1, 4), Operation(2, 3), Operation(0, 1)]),
    ]
    return JSPInstance(name="Sample_3x3", n_jobs=3, n_machines=3, jobs=jobs)


def get_available_instances(filepath: str) -> list[str]:
    names = []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) == 2 and parts[0].lower() == "instance":
                    names.append(parts[1])
    except FileNotFoundError:
        pass
    return names


def build_default_grid(n_jobs: int, n_machines: int) -> pd.DataFrame:
    rows = []
    for j in range(n_jobs):
        row = {"Job": f"Job {j}"}
        for op_idx in range(n_machines):
            row[f"Op {op_idx} Machine"] = (j + op_idx) % n_machines
            row[f"Op {op_idx} Duration"] = ((j + op_idx) % 4) + 1
        rows.append(row)
    return pd.DataFrame(rows)


def dataframe_to_instance(df: pd.DataFrame, n_jobs: int, n_machines: int, name: str = "Custom_Instance") -> JSPInstance:
    jobs = []
    for j in range(n_jobs):
        ops = []
        for op_idx in range(n_machines):
            m = int(df.loc[j, f"Op {op_idx} Machine"])
            d = int(df.loc[j, f"Op {op_idx} Duration"])
            ops.append(Operation(machine=m, duration=d))
        jobs.append(Job(job_id=j, operations=ops))
    return JSPInstance(name=name, n_jobs=n_jobs, n_machines=n_machines, jobs=jobs)


def instance_to_dataframe(instance: JSPInstance) -> pd.DataFrame:
    rows = []
    for job in instance.jobs:
        row = {"Job": f"Job {job.job_id}"}
        for idx, op in enumerate(job.operations):
            row[f"Op {idx}"] = f"M{op.machine} ({op.duration}u)"
        rows.append(row)
    return pd.DataFrame(rows)


# --- Page Config & Custom Styling ---
st.set_page_config(page_title="JSP Solver | AI Project", page_icon="⚙️", layout="wide")

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }
        .hero-banner {
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            padding: 1.8rem 2rem;
            border-radius: 12px;
            color: white;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }
        .hero-banner h1 {
            margin: 0;
            font-size: 2.1rem;
            font-weight: 700;
            color: white;
        }
        .hero-banner p {
            margin: 0.5rem 0 0 0;
            font-size: 1.05rem;
            opacity: 0.92;
        }
        div[data-testid="metric-container"] {
            background-color: #f8fafc;
            border: 1px solid #e2e8f0;
            padding: 1rem;
            border-radius: 10px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }
    </style>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    """
    <div class="hero-banner">
        <h1>⚙️ Job Shop Scheduling Problem (JSP) Solver</h1>
        <p>Intelligent Optimization & Comparative Analysis: <b>Backtracking Search</b> vs. <b>Genetic Algorithm (GA)</b> vs. <b>Memetic Algorithm (MA)</b></p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.sidebar.header("1. Problem Instance")
source_option = st.sidebar.radio(
    "Select Input Source:",
    ["Built-in Small (3x3)", "Benchmark Dataset (jobshop1.txt)", "Custom Interactive Table"],
)

instance = None
if source_option == "Built-in Small (3x3)":
    instance = get_sample_3x3()

elif source_option == "Benchmark Dataset (jobshop1.txt)":
    data_path = "Data/jobshop1.txt"
    available = get_available_instances(data_path)
    if available:
        default_idx = available.index("ft06") if "ft06" in available else 0
        selected_name = st.sidebar.selectbox("Choose Benchmark Instance:", available, index=default_idx)
        instance = load_instance(data_path, selected_name)
    else:
        st.sidebar.error("Data/jobshop1.txt not found! Falling back to 3x3 sample.")
        instance = get_sample_3x3()

else:
    st.subheader("✍️ Custom Problem Builder")
    st.caption("Configure the number of jobs and machines, then edit each operation's assigned machine and duration directly in the table.")
    c_jobs, c_machs, c_name = st.columns([1, 1, 2])
    custom_jobs = c_jobs.number_input("Number of Jobs", min_value=2, max_value=15, value=3, step=1)
    custom_machines = c_machs.number_input("Number of Machines", min_value=2, max_value=15, value=3, step=1)
    custom_name = c_name.text_input("Instance Name", value="Custom_3x3")
    default_df = build_default_grid(int(custom_jobs), int(custom_machines))
    col_config = {
        "Job": st.column_config.TextColumn("Job", disabled=True),
    }
    for op_idx in range(int(custom_machines)):
        col_config[f"Op {op_idx} Machine"] = st.column_config.NumberColumn(
            f"Op {op_idx} Machine",
            min_value=0,
            max_value=int(custom_machines) - 1,
            step=1,
            required=True,
        )
        col_config[f"Op {op_idx} Duration"] = st.column_config.NumberColumn(
            f"Op {op_idx} Duration",
            min_value=1,
            max_value=500,
            step=1,
            required=True,
        )

    edited_df = st.data_editor(
        default_df,
        column_config=col_config,
        use_container_width=True,
        hide_index=True,
        key=f"editor_{custom_jobs}_{custom_machines}",
    )

    try:
        candidate = dataframe_to_instance(
            edited_df,
            n_jobs=int(custom_jobs),
            n_machines=int(custom_machines),
            name=custom_name.strip() or "Custom_Instance",
        )
        errs = validate_instance(candidate)
        if errs:
            st.error("❌ Invalid Schedule Setup:\n- " + "\n- ".join(errs))
        else:
            instance = candidate
    except Exception as e:
        st.error(f"❌ Could not parse table values: {e}")

st.sidebar.header("2. Algorithm Parameters")
bt_max_states = st.sidebar.slider("Backtracking Max States", 5_000, 500_000, 100_000, step=5_000)
pop_size = st.sidebar.slider("Population Size (GA & MA)", 10, 100, 50)
generations = st.sidebar.slider("Max Generations (GA & MA)", 10, 300, 100)
crossover_rate = st.sidebar.slider("Crossover Rate", 0.1, 1.0, 0.8)
mutation_rate = st.sidebar.slider("Mutation Rate", 0.01, 0.5, 0.1)
selection_method = st.sidebar.selectbox("Selection Method", ["tournament", "roulette", "rank"])
mutation_method = st.sidebar.selectbox("Mutation Method", ["swap", "inversion"])
ls_iterations = st.sidebar.slider("Local Search Iterations (MA)", 5, 50, 15)
if instance:
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Selected Instance", instance.name)
    k2.metric("Total Jobs", instance.n_jobs)
    k3.metric("Total Machines", instance.n_machines)
    k4.metric("Total Operations", instance.total_operations)

    with st.expander("📋 View Problem Routing, Processing Times & JSP Constraints", expanded=False):
        st.markdown(
            """
            **Scheduling Rules & Objective:**
            - **Precedence Constraint:** Operations of each job must execute strictly in sequence (`Op 0` → `Op 1` → ...).
            - **Machine Capacity Constraint:** Each machine processes at most one operation at a time (no overlaps).
            - **Objective:** Minimize total completion time (**Makespan**) and maximize **Machine Utilization**.
            """
        )
        st.caption("Matrix Format: `M<machine_id> (<duration> units)` in sequential operation order.")
        st.dataframe(instance_to_dataframe(instance), use_container_width=True, hide_index=True)

    st.markdown("---")

    col_btn, col_note = st.columns([1, 3])
    with col_btn:
        run_clicked = st.button("🚀 Run & Compare Algorithms", type="primary", use_container_width=True)
    with col_note:
        st.caption("Executes Backtracking, Genetic Algorithm, and Memetic Algorithm on the active instance and generates comparative charts.")

    if run_clicked:
        results = []
        schedules = {}
        progress = st.progress(0, text="Starting optimization...")
        progress.progress(10, text="⏳ Step 1/3: Running Backtracking Search...")
        bt_res = solve_backtracking(instance, max_states=bt_max_states)
        if bt_res.best_schedule is not None:
            schedules["Backtracking"] = bt_res.best_schedule
            status_str = "Optimal" if bt_res.is_optimal else f"State Limit ({bt_max_states:,})"
            results.append({
                "Algorithm": "Backtracking",
                "Makespan": bt_res.best_makespan,
                "Utilization (%)": f"{bt_res.best_utilization}%",
                "Execution Time (s)": bt_res.execution_time_sec,
                "Search Effort": f"{bt_res.states_explored:,} states ({bt_res.pruned_branches:,} pruned)",
                "Valid Schedule": "✅ Yes" if is_valid(instance, bt_res.best_schedule) else "❌ No",
                "Status": status_str,
            })
        else:
            results.append({
                "Algorithm": "Backtracking",
                "Makespan": None,
                "Utilization (%)": "0.0%",
                "Execution Time (s)": bt_res.execution_time_sec,
                "Search Effort": f"{bt_res.states_explored:,} states ({bt_res.pruned_branches:,} pruned)",
                "Valid Schedule": "⚠️ N/A",
                "Status": f"No solution in {bt_max_states:,} states",
            })
        progress.progress(40, text="🧬 Step 2/3: Evolving Genetic Algorithm (GA)...")
        ga_res = run_ga(
            instance,
            pop_size=pop_size,
            max_generations=generations,
            crossover_rate=crossover_rate,
            mutation_rate=mutation_rate,
            selection_method=selection_method,
            mutation_method=mutation_method,
        )
        schedules["Genetic Algorithm (GA)"] = ga_res.best_schedule
        results.append({
            "Algorithm": "Genetic Algorithm (GA)",
            "Makespan": ga_res.best_makespan,
            "Utilization (%)": f"{ga_res.best_utilization}%",
            "Execution Time (s)": ga_res.execution_time_sec,
            "Search Effort": f"{ga_res.generations_run} / {generations} gens",
            "Valid Schedule": "✅ Yes" if is_valid(instance, ga_res.best_schedule) else "❌ No",
            "Status": "Converged (Early Stop)" if ga_res.generations_run < generations else "Max Generations",
        })

        progress.progress(70, text="🧠 Step 3/3: Running Memetic Algorithm (MA + Local Search)...")
        ma_res = run_ma(
            instance,
            pop_size=pop_size,
            max_generations=generations,
            crossover_rate=crossover_rate,
            mutation_rate=mutation_rate,
            local_search_iterations=ls_iterations,
            selection_method=selection_method,
            mutation_method=mutation_method,
        )
        schedules["Memetic Algorithm (MA)"] = ma_res.best_schedule
        results.append({
            "Algorithm": "Memetic Algorithm (MA)",
            "Makespan": ma_res.best_makespan,
            "Utilization (%)": f"{ma_res.best_utilization}%",
            "Execution Time (s)": ma_res.execution_time_sec,
            "Search Effort": f"{ma_res.generations_run} / {generations} gens",
            "Valid Schedule": "✅ Yes" if is_valid(instance, ma_res.best_schedule) else "❌ No",
            "Status": "Converged (Early Stop)" if ma_res.generations_run < generations else "Max Generations",
        })

        progress.progress(100, text="✅ All algorithms completed!")
        time.sleep(0.3)
        progress.empty()
        valid_results = [r for r in results if r["Makespan"] is not None]
        if valid_results:
            winner = min(valid_results, key=lambda x: x["Makespan"])
            fastest = min(valid_results, key=lambda x: x["Execution Time (s)"])
            st.success(
                f"🏆 **Best Makespan:** **{winner['Algorithm']}** ({winner['Makespan']} units, Utilization: {winner['Utilization (%)']})  |  "
                f"⚡ **Fastest Runtime:** **{fastest['Algorithm']}** ({fastest['Execution Time (s)']}s)"
            )

            with st.expander("💡 Automated Analysis & Algorithm Insights", expanded=True):
                bt_note = (
                    f"**Backtracking** explored `{bt_res.states_explored:,}` states and pruned `{bt_res.pruned_branches:,}` branches "
                    + ("to reach the exact global optimum." if bt_res.is_optimal else "before hitting the state limit (exact search grows exponentially on larger instances).")
                )
                ma_vs_ga = (
                    f"**Memetic Algorithm** improved Makespan over standard GA by **{ga_res.best_makespan - ma_res.best_makespan} units** using Hill-Climbing Local Search."
                    if ma_res.best_makespan < ga_res.best_makespan
                    else f"**Memetic Algorithm** matched GA's Makespan ({ma_res.best_makespan} units) in **{ma_res.generations_run} generations**."
                )
                st.markdown(
                    f"- {bt_note}\n"
                    f"- {ma_vs_ga}\n"
                    f"- **Active Operators:** `{selection_method.title()}` Selection, `JOX` Crossover (`{crossover_rate}`), and `{mutation_method.title()}` Mutation (`{mutation_rate}`)."
                )

        st.subheader("📊 1. Performance Comparison Table")
        df = pd.DataFrame(results)
        st.dataframe(df, use_container_width=True, hide_index=True)
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("📈 2. Makespan & Runtime Comparison")
            st.pyplot(plot_comparison_bars(df))
        with col2:
            st.subheader("📉 3. Convergence Curve (GA vs MA)")
            st.pyplot(plot_convergence(ga_res.best_makespan_history, ma_res.best_makespan_history))
        st.subheader("🗓️ 4. Generated Schedules (Gantt Charts & Operation Timings)")
        tabs = st.tabs(list(schedules.keys()))
        for tab, (algo_name, sched) in zip(tabs, schedules.items()):
            with tab:
                st.pyplot(plot_gantt_chart(sched, instance.n_machines, instance.n_jobs, title=f"{algo_name} - {instance.name}"))
                sched_rows = [
                    {
                        "Job": f"Job {op.job_id}",
                        "Operation": f"Op {op.op_index}",
                        "Machine": f"Machine {op.machine}",
                        "Start Time": op.start,
                        "End Time": op.end,
                        "Duration": op.duration,
                    }
                    for op in sorted(sched.operations, key=lambda x: (x.start, x.machine, x.job_id))
                ]
                sched_df = pd.DataFrame(sched_rows)
                with st.expander(f"📄 View & Export Detailed Schedule Table ({algo_name})", expanded=False):
                    st.dataframe(sched_df, use_container_width=True, hide_index=True)
                    st.download_button(
                        label=f"⬇️ Download {algo_name} Schedule (CSV)",
                        data=sched_df.to_csv(index=False).encode("utf-8"),
                        file_name=f"{instance.name}_{algo_name.replace(' ', '_')}_schedule.csv",
                        mime="text/csv",
                        key=f"dl_{algo_name}",
                    )