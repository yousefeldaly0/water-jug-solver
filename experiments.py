"""Benchmark runner: compares all algorithms on several test cases,
then saves results.csv and generates comparison charts (charts.png)."""
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")   # non-interactive backend — works without a display

from heuristics import classic_heuristic, learned_heuristic
from problem import WaterJugProblem
from search.bidirectional import bidirectional
from search.informed import astar, greedy, idastar
from search.uninformed import bfs, dfs
from solvability import is_solvable

TEST_CASES = [  # (capacities, target, initial or None)
    ((3, 5),   4, None),
    ((4, 9),   6, None),
    ((7, 11),  5, None),
    ((13, 17), 9, None),
    ((6, 9),   4, None),          # unsolvable — skipped
    ((8, 5, 3),  4, (8, 0, 0)),   # classic 3-jug
    ((10, 7, 4), 6, None),
    ((11, 8, 5), 7, None),
]

ALGO_COLORS = {
    "BFS":            "#4e79a7",
    "DFS":            "#f28e2b",
    "Bidirectional":  "#59a14f",
    "IDA*+learned":   "#ff9800",
    "A*+classic":     "#e15759",
    "A*+learned":     "#b07aa1",
    "Greedy+learned": "#76b7b2",
}


def run(model_path="models/rf.joblib", out="results.csv", chart_out="charts.png"):
    model = joblib.load(model_path)
    # Warm up the MLP pipeline once so the first benchmarked call has no cold-start spike
    _warmup_problem = WaterJugProblem((3, 5), 4)
    learned_heuristic(_warmup_problem, model)(_warmup_problem.initial_state())

    rows = []
    for caps, target, init in TEST_CASES:
        problem = WaterJugProblem(caps, target, init)
        if not is_solvable(caps, target, init):
            print(f"{caps} -> {target}: skipped (unsolvable by gcd check)")
            continue
        algos = {
            "BFS":            lambda: bfs(problem),
            "DFS":            lambda: dfs(problem),
            "Bidirectional":  lambda: bidirectional(problem),
            "IDA*+learned":   lambda: idastar(problem, learned_heuristic(problem, model)),
            "A*+classic":     lambda: astar(problem, classic_heuristic(problem)),
            "A*+learned":     lambda: astar(problem, learned_heuristic(problem, model)),
            "Greedy+learned": lambda: greedy(problem, learned_heuristic(problem, model)),
        }
        for name, fn in algos.items():
            r = fn()
            rows.append(dict(
                config=f"{caps}\n→{target}",
                capacities=str(caps), target=target, algorithm=name,
                found=r.found, steps=r.length,
                nodes_expanded=r.nodes_expanded,
                time_ms=round(r.time_sec * 1000, 3)
            ))

    df = pd.DataFrame(rows)
    df.to_csv(out, index=False)
    print(df.drop(columns="config").to_string(index=False))
    _plot_charts(df, chart_out)
    print(f"\nCharts saved → {chart_out}")


def _plot_charts(df, path):
    df_solved = df[df["found"] == True].copy()
    configs = df_solved["config"].unique()
    algos   = list(ALGO_COLORS.keys())
    colors  = list(ALGO_COLORS.values())
    x = range(len(configs))
    width = 0.13

    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    fig.suptitle("Water Jug Solver — Algorithm Comparison", fontsize=15, fontweight="bold")

    for ax, metric, label, use_log in zip(
        axes,
        ["steps", "nodes_expanded", "time_ms"],
        ["Solution Length (steps)", "Nodes Expanded (log scale)", "Time in ms (log scale)"],
        [False, True, True],
    ):
        for i, (algo, color) in enumerate(zip(algos, colors)):
            vals = []
            for cfg in configs:
                row = df_solved[(df_solved["config"] == cfg) & (df_solved["algorithm"] == algo)]
                v = float(row[metric].values[0]) if len(row) else 0.0
                if use_log and v <= 0:
                    v = 1e-3
                vals.append(v)
            offset = (i - len(algos) / 2) * width + width / 2
            ax.bar([xi + offset for xi in x], vals, width, label=algo, color=color, alpha=0.9)

        if use_log:
            ax.set_yscale("log")
        ax.set_xticks(list(x))
        ax.set_xticklabels(configs, fontsize=8)
        ax.set_ylabel(label)
        ax.set_title(label)
        ax.legend(fontsize=7, loc="upper left")
        ax.grid(axis="y", which="both", linestyle="--", alpha=0.35)

    plt.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    run()
