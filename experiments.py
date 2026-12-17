"""Benchmark runner: compares all search algorithms under non-uniform water costs,
saves results.csv, and generates a 4-panel comparison chart (charts.png)."""
import os
import joblib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from heuristics import admissible_heuristic, learned_heuristic
from problem import WaterJugProblem
from search.bidirectional import bidirectional
from search.informed import astar, greedy, idastar, weighted_astar
from search.uninformed import bfs, dfs, ucs
from solvability import is_solvable

TEST_CASES = [  # (capacities, target, initial or None)
    ((3, 5),     4, None),
    ((3, 11),    7, None),          # BFS=12 steps/40 cost vs UCS/A*=14 steps/36 cost vs WA*=21 nodes
    ((7, 11),    5, None),
    ((13, 17),   9, None),
    ((6, 9),     4, None),          # unsolvable — pruned by GCD check at 0 nodes
    ((8, 5, 3),  4, (8, 0, 0)),     # classic 3-jug: BFS cost 12 vs UCS/A* cost 6
    ((10, 7, 4), 6, None),          # UCS 19 nodes -> A* 12 -> WA*(2.5) 6
    ((11, 8, 5), 7, None),          # BFS 6 steps/17 cost vs UCS/A* 7 steps/15 cost
    ((15, 10, 6), 8, None),         # BFS 6 steps/29 cost vs UCS/A* 7 steps/17 cost
    ((16, 11, 6), 9, None),         # BFS 42 cost -> UCS 23 (113n) -> A* 23 (74n) -> WA* 23 (65n)
]

ALGO_COLORS = {
    "BFS":               "#4e79a7",
    "UCS":               "#2ca02c",
    "A* (admissible)":   "#e15759",
    "Weighted A* (2.5)": "#ff9800",
    "A* + MLP":          "#b07aa1",
    "Greedy + MLP":      "#76b7b2",
    "Bidirectional":     "#59a14f",
    "IDA* (admissible)": "#edc948",
    "DFS":               "#f28e2b",
}


def run(model_path="models/mlp.joblib", out="results.csv", chart_out="charts.png"):
    if not os.path.exists(model_path):
        model_path = "models/rf.joblib"
    model = joblib.load(model_path)

    # Warm up the MLP pipeline once so the first benchmarked call has no cold-start spike
    _warmup = WaterJugProblem((3, 5), 4)
    learned_heuristic(_warmup, model)(_warmup.initial_state())

    rows = []
    for caps, target, init in TEST_CASES:
        problem = WaterJugProblem(caps, target, init)
        if not is_solvable(caps, target, init):
            print(f"{caps} -> {target}: skipped (unsolvable by gcd check)")
            continue

        algos = {
            "BFS":               lambda: bfs(problem),
            "UCS":               lambda: ucs(problem),
            "A* (admissible)":   lambda: astar(problem, admissible_heuristic(problem)),
            "Weighted A* (2.5)": lambda: weighted_astar(problem, admissible_heuristic(problem), weight=2.5),
            "A* + MLP":          lambda: astar(problem, learned_heuristic(problem, model)),
            "Greedy + MLP":      lambda: greedy(problem, learned_heuristic(problem, model)),
            "Bidirectional":     lambda: bidirectional(problem),
            "IDA* (admissible)": lambda: idastar(problem, admissible_heuristic(problem), max_nodes=50000),
            "DFS":               lambda: dfs(problem),
        }

        for name, fn in algos.items():
            r = fn()
            rows.append(dict(
                config=f"{caps}\n→{target}",
                capacities=str(caps),
                initial=str(init) if init else "(0,...)",
                target=target,
                algorithm=name,
                found=r.found,
                steps=r.length if r.found else None,
                cost=r.cost if r.found else None,
                nodes_expanded=r.nodes_expanded,
                time_ms=round(r.time_sec * 1000, 3),
            ))

    df = pd.DataFrame(rows)
    df.to_csv(out, index=False)
    print(df.drop(columns="config").to_string(index=False))
    _plot_charts(df, chart_out)
    print(f"\nCharts saved -> {chart_out}")
    return df


def _plot_charts(df, path):
    df_solved = df[df["found"] == True].copy()
    configs = df_solved["config"].unique()
    algos = list(ALGO_COLORS.keys())
    colors = list(ALGO_COLORS.values())
    x = range(len(configs))
    width = 0.095

    fig, axes = plt.subplots(2, 2, figsize=(18, 10))
    fig.suptitle(
        "Water Jug Solver — Algorithm Comparison (Non-Uniform Water Costs)",
        fontsize=15,
        fontweight="bold",
    )

    panels = [
        (axes[0, 0], "steps",          "Solution Length (steps)",      False),
        (axes[0, 1], "cost",           "Total Action Cost (log scale)", True),
        (axes[1, 0], "nodes_expanded", "Nodes Expanded (log scale)",   True),
        (axes[1, 1], "time_ms",        "Time in ms (log scale)",       True),
    ]

    for ax, metric, label, use_log in panels:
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
        ax.set_title(label, fontweight="bold")
        ax.legend(fontsize=7, loc="upper left", ncol=2)
        ax.grid(axis="y", which="both", linestyle="--", alpha=0.35)

    plt.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    run()
