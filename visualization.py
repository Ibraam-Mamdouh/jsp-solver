# import matplotlib.pyplot as plt
# import matplotlib.patches as mpatches
# import pandas as pd
# from jsp.schedule import Schedule


# def plot_gantt_chart(schedule: Schedule, n_machines: int, n_jobs: int, title: str = "Job Shop Schedule"):
#     fig, ax = plt.subplots(figsize=(10, max(4, n_machines * 0.7)))
#     cmap = plt.get_cmap("tab20")

#     for op in schedule.operations:
#         color = cmap(op.job_id % 20)
#         ax.barh(
#             y=op.machine,
#             width=op.duration,
#             left=op.start,
#             height=0.6,
#             color=color,
#             edgecolor="black",
#             alpha=0.9,
#         )
#         if op.duration >= 1:
#             ax.text(
#                 x=op.start + op.duration / 2,
#                 y=op.machine,
#                 s=f"J{op.job_id}-O{op.op_index}",
#                 va="center",
#                 ha="center",
#                 color="white",
#                 fontsize=8,
#                 fontweight="bold",
#             )

#     ax.set_yticks(range(n_machines))
#     ax.set_yticklabels([f"Machine {m}" for m in range(n_machines)])
#     ax.invert_yaxis()
#     ax.set_xlabel("Time")
#     ax.set_title(f"{title} (Makespan: {schedule.makespan})")
#     ax.grid(axis="x", linestyle="--", alpha=0.5)

#     if n_jobs <= 15:
#         handles = [mpatches.Patch(color=cmap(j % 20), label=f"Job {j}") for j in range(n_jobs)]
#         ax.legend(handles=handles, bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=8)

#     plt.tight_layout()
#     return fig


# def plot_convergence(ga_history: list[int], ma_history: list[int]):
#     fig, ax = plt.subplots(figsize=(8, 4))
#     if ga_history:
#         ax.plot(range(1, len(ga_history) + 1), ga_history, label="Genetic Algorithm (GA)", linewidth=2)
#     if ma_history:
#         ax.plot(range(1, len(ma_history) + 1), ma_history, label="Memetic Algorithm (MA)", linewidth=2)

#     ax.set_xlabel("Generation")
#     ax.set_ylabel("Best Makespan (Lower is Better)")
#     ax.set_title("Convergence Curve: GA vs MA")
#     ax.legend()
#     ax.grid(True, linestyle="--", alpha=0.5)
#     plt.tight_layout()
#     return fig


# def plot_comparison_bars(results_df: pd.DataFrame):
#     valid_df = results_df.dropna(subset=["Makespan"])
#     fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

#     ax1.bar(valid_df["Algorithm"], valid_df["Makespan"], color=["#4C72B0", "#55A868", "#C44E52"])
#     ax1.set_title("Makespan Comparison (Lower is Better)")
#     ax1.set_ylabel("Makespan")
#     ax1.grid(axis="y", linestyle="--", alpha=0.5)

#     ax2.bar(results_df["Algorithm"], results_df["Execution Time (s)"], color=["#4C72B0", "#55A868", "#C44E52"])
#     ax2.set_title("Execution Time Comparison (Seconds)")
#     ax2.set_ylabel("Time (s)")
#     ax2.grid(axis="y", linestyle="--", alpha=0.5)

#     plt.tight_layout()
#     return fig

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
from jsp.schedule import Schedule

def plot_gantt_chart(schedule: Schedule, n_machines: int, n_jobs: int, title: str = "Job Shop Schedule"):
    fig, ax = plt.subplots(figsize=(11, max(4, n_machines * 0.65)))
    cmap = plt.get_cmap("tab20")
    total_span = max(1, schedule.makespan)
    for op in schedule.operations:
        color = cmap(op.job_id % 20)
        ax.barh(
            y=op.machine,
            width=op.duration,
            left=op.start,
            height=0.6,
            color=color,
            edgecolor="black",
            linewidth=0.8,
            alpha=0.9,
        )
        width_ratio = op.duration / total_span
        if width_ratio >= 0.045:
            label = f"J{op.job_id}-O{op.op_index}"
        elif width_ratio >= 0.025:
            label = f"J{op.job_id}"
        else:
            label = ""

        if label:
            ax.text(
                x=op.start + op.duration / 2,
                y=op.machine,
                s=label,
                va="center",
                ha="center",
                color="white",
                fontsize=8,
                fontweight="bold",
            )

    ax.axvline(schedule.makespan, color="#dc2626", linestyle="--", linewidth=1.3, label=f"Makespan = {schedule.makespan}")
    ax.set_yticks(range(n_machines))
    ax.set_yticklabels([f"Machine {m}" for m in range(n_machines)])
    ax.invert_yaxis()
    ax.set_xlim(0, schedule.makespan * 1.05)
    ax.set_xlabel("Time Units")
    ax.set_title(f"{title} (Makespan: {schedule.makespan})", fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    handles = [mpatches.Patch(color="#dc2626", label=f"Makespan ({schedule.makespan})")]
    if n_jobs <= 15:
        handles.extend([mpatches.Patch(color=cmap(j % 20), label=f"Job {j}") for j in range(n_jobs)])
    ax.legend(handles=handles, bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=8)

    plt.tight_layout()
    return fig


def plot_convergence(ga_history: list[int], ma_history: list[int]):
    fig, ax = plt.subplots(figsize=(8, 4))
    if ga_history:
        ax.plot(range(len(ga_history)), ga_history, label="Genetic Algorithm (GA)", linewidth=2, color="#2563eb")
    if ma_history:
        ax.plot(range(len(ma_history)), ma_history, label="Memetic Algorithm (MA)", linewidth=2, color="#16a34a")
    ax.set_xlabel("Generation (0 = Initial Population)")
    ax.set_ylabel("Best Makespan (Lower is Better)")
    ax.set_title("Convergence Curve: GA vs MA", fontweight="bold")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    return fig


def plot_comparison_bars(results_df: pd.DataFrame):
    valid_df = results_df.dropna(subset=["Makespan"]).copy()
    color_map = {
        "Backtracking": "#3b82f6",
        "Genetic Algorithm (GA)": "#10b981",
        "Memetic Algorithm (MA)": "#f59e0b",
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4))

    if not valid_df.empty:
        c1 = [color_map.get(a, "#64748b") for a in valid_df["Algorithm"]]
        bars1 = ax1.bar(valid_df["Algorithm"], valid_df["Makespan"], color=c1, width=0.5)
        ax1.bar_label(bars1, padding=3, fontsize=9, fontweight="bold")
        ax1.set_ylim(0, valid_df["Makespan"].max() * 1.18)

    ax1.set_title("Makespan Comparison (Lower is Better)", fontweight="bold")
    ax1.set_ylabel("Makespan (Time Units)")
    ax1.tick_params(axis="x", rotation=12)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    c2 = [color_map.get(a, "#64748b") for a in results_df["Algorithm"]]
    bars2 = ax2.bar(results_df["Algorithm"], results_df["Execution Time (s)"], color=c2, width=0.5)
    ax2.bar_label(bars2, fmt="%.4f", padding=3, fontsize=9, fontweight="bold")
    max_t = results_df["Execution Time (s)"].max()
    if max_t > 0:
        ax2.set_ylim(0, max_t * 1.18)

    ax2.set_title("Execution Time Comparison (Seconds)", fontweight="bold")
    ax2.set_ylabel("Time (s)")
    ax2.tick_params(axis="x", rotation=12)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    return fig