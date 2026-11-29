import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
from jsp.schedule import Schedule


def plot_gantt_chart(schedule: Schedule, n_machines: int, n_jobs: int, title: str = "Job Shop Schedule"):
    fig, ax = plt.subplots(figsize=(10, max(4, n_machines * 0.7)))
    cmap = plt.get_cmap("tab20")

    for op in schedule.operations:
        color = cmap(op.job_id % 20)
        ax.barh(
            y=op.machine,
            width=op.duration,
            left=op.start,
            height=0.6,
            color=color,
            edgecolor="black",
            alpha=0.9,
        )
        if op.duration >= 1:
            ax.text(
                x=op.start + op.duration / 2,
                y=op.machine,
                s=f"J{op.job_id}-O{op.op_index}",
                va="center",
                ha="center",
                color="white",
                fontsize=8,
                fontweight="bold",
            )

    ax.set_yticks(range(n_machines))
    ax.set_yticklabels([f"Machine {m}" for m in range(n_machines)])
    ax.invert_yaxis()
    ax.set_xlabel("Time")
    ax.set_title(f"{title} (Makespan: {schedule.makespan})")
    ax.grid(axis="x", linestyle="--", alpha=0.5)

    if n_jobs <= 15:
        handles = [mpatches.Patch(color=cmap(j % 20), label=f"Job {j}") for j in range(n_jobs)]
        ax.legend(handles=handles, bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=8)

    plt.tight_layout()
    return fig


def plot_convergence(ga_history: list[int], ma_history: list[int]):
    fig, ax = plt.subplots(figsize=(8, 4))
    if ga_history:
        ax.plot(range(1, len(ga_history) + 1), ga_history, label="Genetic Algorithm (GA)", linewidth=2)
    if ma_history:
        ax.plot(range(1, len(ma_history) + 1), ma_history, label="Memetic Algorithm (MA)", linewidth=2)

    ax.set_xlabel("Generation")
    ax.set_ylabel("Best Makespan (Lower is Better)")
    ax.set_title("Convergence Curve: GA vs MA")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    return fig


def plot_comparison_bars(results_df: pd.DataFrame):
    valid_df = results_df.dropna(subset=["Makespan"])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

    ax1.bar(valid_df["Algorithm"], valid_df["Makespan"], color=["#4C72B0", "#55A868", "#C44E52"])
    ax1.set_title("Makespan Comparison (Lower is Better)")
    ax1.set_ylabel("Makespan")
    ax1.grid(axis="y", linestyle="--", alpha=0.5)

    ax2.bar(results_df["Algorithm"], results_df["Execution Time (s)"], color=["#4C72B0", "#55A868", "#C44E52"])
    ax2.set_title("Execution Time Comparison (Seconds)")
    ax2.set_ylabel("Time (s)")
    ax2.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    return fig