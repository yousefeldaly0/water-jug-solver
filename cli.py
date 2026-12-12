"""Command-line interface for the Water Jug Problem Solver.
Example: python cli.py --caps 3 5 --target 4 --algo astar"""
import argparse

import joblib

from heuristics import classic_heuristic, learned_heuristic
from problem import WaterJugProblem
from search.bidirectional import bidirectional
from search.informed import astar, greedy, idastar
from search.uninformed import bfs, dfs
from solvability import is_solvable


def main():
    p = argparse.ArgumentParser(description="Water Jug Problem Solver")
    p.add_argument("--caps", type=int, nargs="+", required=True, help="2 or 3 capacities")
    p.add_argument("--target", type=int, required=True)
    p.add_argument("--initial", type=int, nargs="+", help="optional start amounts")
    p.add_argument("--algo", default="astar",
                   choices=["bfs", "dfs", "astar", "greedy", "astar-classic", "bidirectional", "idastar"])
    p.add_argument("--model", default="models/rf.joblib")
    a = p.parse_args()

    if not 2 <= len(a.caps) <= 3:
        p.error("provide 2 or 3 capacities")
    if not is_solvable(a.caps, a.target, a.initial):
        print("No solution: target must be <= max capacity and divisible by gcd of capacities/initial levels.")
        return
    problem = WaterJugProblem(a.caps, a.target, a.initial)

    if a.algo == "bfs":
        r = bfs(problem)
    elif a.algo == "dfs":
        r = dfs(problem)
    elif a.algo == "bidirectional":
        r = bidirectional(problem)
    elif a.algo == "astar-classic":
        r = astar(problem, classic_heuristic(problem))
    elif a.algo == "idastar":
        h = learned_heuristic(problem, joblib.load(a.model))
        r = idastar(problem, h)
    else:
        h = learned_heuristic(problem, joblib.load(a.model))
        r = astar(problem, h) if a.algo == "astar" else greedy(problem, h)

    if not r.found:
        print("No solution found.")
        return
    print(f"Start: {problem.initial_state()}")
    for i, (action, state) in enumerate(r.path, 1):
        print(f"{i:2d}. {action:20s} -> {state}")
    print(f"\nSteps: {r.length} | nodes expanded: {r.nodes_expanded} | time: {r.time_sec*1000:.2f} ms")


if __name__ == "__main__":
    main()
