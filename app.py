"""Flask web GUI for the Water Jug Problem Solver."""
import joblib
from flask import Flask, render_template, request, jsonify

from heuristics import classic_heuristic, learned_heuristic
from problem import WaterJugProblem
from search.bidirectional import bidirectional
from search.informed import astar, greedy, idastar
from search.uninformed import bfs, dfs
from solvability import is_solvable

app = Flask(__name__)
MODEL = joblib.load("models/rf.joblib")

# Warm up MLP pipeline once at startup so the first live request has no cold-start delay
_warmup = WaterJugProblem((3, 5), 4)
learned_heuristic(_warmup, MODEL)(_warmup.initial_state())


def _parse_and_validate(data):
    """Parse and validate common request fields. Returns (problem, caps, target, error_msg)."""
    caps = tuple(int(c) for c in data["caps"] if str(c).strip())
    target = int(data["target"])
    initial = tuple(int(x) for x in data.get("initial", [])) or None

    if not (2 <= len(caps) <= 3):
        return None, None, None, "Provide 2 or 3 jug capacities."
    if any(c <= 0 for c in caps):
        return None, None, None, "All capacities must be positive."
    if target <= 0:
        return None, None, None, "Target must be positive."
    if initial:
        if len(initial) != len(caps):
            return None, None, None, "Initial state length must match number of jugs."
        if any(w < 0 or w > c for w, c in zip(initial, caps)):
            return None, None, None, "Initial water levels cannot exceed capacity or be negative."
    if not is_solvable(caps, target, initial):
        return None, None, None, (
            f"No solution exists: target {target} is not reachable "
            f"with capacities {caps} (must be ≤ max capacity "
            f"and divisible by gcd of capacities/initial levels)."
        )

    return WaterJugProblem(caps, target, initial), caps, target, None


def _run_algorithm(problem, algo, idastar_max_nodes=None):
    if algo == "bfs":
        return bfs(problem)
    if algo == "dfs":
        return dfs(problem)
    if algo == "bidirectional":
        return bidirectional(problem)
    if algo == "astar-classic":
        return astar(problem, classic_heuristic(problem))
    if algo == "idastar":
        return idastar(problem, learned_heuristic(problem, MODEL), max_nodes=idastar_max_nodes)
    if algo == "greedy":
        return greedy(problem, learned_heuristic(problem, MODEL))
    return astar(problem, learned_heuristic(problem, MODEL))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/solve", methods=["POST"])
def solve():
    data = request.json or {}
    try:
        problem, caps, target, err = _parse_and_validate(data)
        if err:
            return jsonify(error=err), 400

        algo = data.get("algo", "astar")
        result = _run_algorithm(problem, algo, idastar_max_nodes=100000)

        if not result.found:
            return jsonify(error="No solution found by this algorithm (node limit reached or unreachable)."), 400

        steps = [{"action": a, "state": list(s)} for a, s in result.path]
        return jsonify(
            steps=steps,
            caps=list(caps),
            initial=list(problem.initial_state()),
            target=target,
            nodes_expanded=result.nodes_expanded,
            time_ms=round(result.time_sec * 1000, 2),
            algo=algo,
        )

    except Exception as e:
        return jsonify(error=str(e)), 500


@app.route("/compare", methods=["POST"])
def compare():
    """Run all 7 search algorithms on the same configuration for live side-by-side evaluation."""
    data = request.json or {}
    try:
        problem, caps, target, err = _parse_and_validate(data)
        if err:
            return jsonify(error=err), 400

        algo_specs = [
            ("bfs",           "BFS (Uninformed)"),
            ("dfs",           "DFS (Uninformed)"),
            ("bidirectional", "Bidirectional BFS"),
            ("astar-classic", "A* + Classic Heuristic"),
            ("astar",         "A* + MLP Neural Net"),
            ("greedy",        "Greedy + MLP Neural Net"),
            ("idastar",       "IDA* + MLP Neural Net"),
        ]

        results = []
        bfs_steps = None
        bfs_nodes = None

        for key, label in algo_specs:
            r = _run_algorithm(problem, key, idastar_max_nodes=50000)
            if key == "bfs" and r.found:
                bfs_steps = r.length
                bfs_nodes = r.nodes_expanded

            pruned_pct = None
            if bfs_nodes and bfs_nodes > 0 and r.found:
                pruned_pct = round((1.0 - r.nodes_expanded / bfs_nodes) * 100.0, 1)

            results.append({
                "algo": key,
                "label": label,
                "found": r.found,
                "steps_count": r.length if r.found else None,
                "optimal": (r.found and bfs_steps is not None and r.length == bfs_steps),
                "nodes_expanded": r.nodes_expanded,
                "pruned_pct": pruned_pct,
                "time_ms": round(r.time_sec * 1000, 2),
                "steps": [{"action": a, "state": list(s)} for a, s in r.path] if r.found else [],
            })

        return jsonify(
            caps=list(caps),
            initial=list(problem.initial_state()),
            target=target,
            bfs_steps=bfs_steps,
            bfs_nodes=bfs_nodes,
            results=results,
        )

    except Exception as e:
        return jsonify(error=str(e)), 500


if __name__ == "__main__":
    print("\n  Water Jug Solver GUI")
    print("  Open http://127.0.0.1:5000 in your browser\n")
    app.run(debug=False, port=5000)
