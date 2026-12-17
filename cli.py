"""Command-line interface for the Water Jug Problem Solver.
Examples:
  python cli.py --caps 3 11 --target 7 --algo ucs
  python cli.py --caps 8 5 3 --initial 8 0 0 --target 4 --algo astar
  python cli.py --caps 11 8 5 --target 7 --algo wastar --weight 2.5
"""
import argparse
import os

import joblib

from heuristics import admissible_heuristic, learned_heuristic
from problem import WaterJugProblem
from search.bidirectional import bidirectional
from search.informed import astar, greedy, idastar, weighted_astar
from search.uninformed import bfs, dfs, ucs
from solvability import is_solvable


def _load_model(path):
    if os.path.exists(path):
        return joblib.load(path)
    if os.path.exists("models/rf.joblib"):
        return joblib.load("models/rf.joblib")
    raise FileNotFoundError(f"Trained model not found at {path}")


def main():
    p = argparse.ArgumentParser(description="Water Jug Problem Solver (Non-Uniform Water Costs)")
    p.add_argument("--caps", type=int, nargs="+", required=True, help="2 or 3 jug capacities")
    p.add_argument("--target", type=int, required=True)
    p.add_argument("--initial", type=int, nargs="+", help="optional start amounts")
    p.add_argument(
        "--algo",
        default="astar",
        choices=["bfs", "dfs", "ucs", "bidirectional", "astar", "wastar", "astar-ml", "greedy", "idastar"],
    )
    p.add_argument("--weight", type=float, default=2.5, help="heuristic weight w >= 1.0 for Weighted A*")
    p.add_argument("--model", default="models/mlp.joblib")
    a = p.parse_args()

    if not 2 <= len(a.caps) <= 3:
        p.error("provide 2 or 3 capacities")
    if a.initial and len(a.initial) != len(a.caps):
        p.error("initial length must match caps length")
    if not is_solvable(a.caps, a.target, a.initial):
        print("No solution: target must be <= max capacity and divisible by gcd of capacities/initial levels.")
        return

    problem = WaterJugProblem(a.caps, a.target, a.initial)

    if a.algo == "bfs":
        r = bfs(problem)
    elif a.algo == "dfs":
        r = dfs(problem)
    elif a.algo == "ucs":
        r = ucs(problem)
    elif a.algo == "bidirectional":
        r = bidirectional(problem)
    elif a.algo == "astar":
        r = astar(problem, admissible_heuristic(problem))
    elif a.algo == "wastar":
        r = weighted_astar(problem, admissible_heuristic(problem), weight=a.weight)
    elif a.algo == "idastar":
        r = idastar(problem, admissible_heuristic(problem))
    else:
        h = learned_heuristic(problem, _load_model(a.model))
        r = astar(problem, h) if a.algo == "astar-ml" else greedy(problem, h)

    if not r.found:
        print("No solution found.")
        return

    print(f"Start: {problem.initial_state()}  (Cost model: Fill=added L, Empty=dumped L, Pour=1)")
    for i, ((action, state), sc) in enumerate(zip(r.path, r.step_costs), 1):
        print(f"{i:2d}. {action:22s} -> {str(state):12s}  (+{sc} cost)")
    print(
        f"\nSteps: {r.length} | Total cost: {r.cost} | "
        f"Nodes expanded: {r.nodes_expanded} | Time: {r.time_sec*1000:.2f} ms"
    )


if __name__ == "__main__":
    main()
