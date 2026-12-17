"""Flask web GUI for the Water Jug Problem Solver (Non-Uniform Action Costs)."""
import os
import joblib
from flask import Flask, render_template, request, jsonify

from heuristics import admissible_heuristic, learned_heuristic
from problem import WaterJugProblem
from search.bidirectional import bidirectional
from search.informed import astar, greedy, idastar, weighted_astar
from search.uninformed import bfs, dfs, ucs
from solvability import is_solvable

app = Flask(__name__)
MODEL_PATH = "models/mlp.joblib" if os.path.exists("models/mlp.joblib") else "models/rf.joblib"
MODEL = joblib.load(MODEL_PATH)

# Warm up MLP pipeline once at startup so the first live request has no cold-start delay
_warmup = WaterJugProblem((3, 5), 4)
learned_heuristic(_warmup, MODEL)(_warmup.initial_state())


def _parse_int(val, field_name):
    if val is None or isinstance(val, bool) or str(val).strip() == "":
        raise ValueError(f"Missing or invalid integer for {field_name}.")
    return int(val)


def _parse_and_validate(data):
    """Parse and validate request fields. Returns (problem, caps, target, weight, error_msg)."""
    if not isinstance(data, dict):
        return None, None, None, 2.5, "Invalid JSON request body."

    raw_caps = data.get("caps")
    if not isinstance(raw_caps, list):
        return None, None, None, 2.5, "Capacities must be a list of 2 or 3 positive integers."

    try:
        caps = tuple(_parse_int(c, "jug capacity") for c in raw_caps)
        target = _parse_int(data.get("target"), "target")
        raw_init = data.get("initial")
        if raw_init is None or raw_init == []:
            initial = None
        elif isinstance(raw_init, list):
            initial = tuple(_parse_int(x, "initial water level") for x in raw_init)
        else:
            return None, None, None, 2.5, "Initial state must be a list of integers."

        weight = float(data.get("weight", 2.5))
    except (ValueError, TypeError) as exc:
        return None, None, None, 2.5, str(exc)

    if not (2 <= len(caps) <= 3):
        return None, None, None, weight, "Provide 2 or 3 jug capacities."
    if any(c <= 0 for c in caps):
        return None, None, None, weight, "All capacities must be positive integers."
    if target <= 0:
        return None, None, None, weight, "Target must be positive."
    if not (1.0 <= weight <= 10.0):
        return None, None, None, weight, "Weighted A* weight must be between 1.0 and 10.0."
    if initial is not None:
        if len(initial) != len(caps):
            return None, None, None, weight, "Initial state length must match number of jugs."
        if any(w < 0 or w > c for w, c in zip(initial, caps)):
            return None, None, None, weight, "Initial water levels cannot exceed capacity or be negative."
    if not is_solvable(caps, target, initial):
        return None, None, None, weight, (
            f"No solution exists: target {target} is not reachable "
            f"with capacities {caps} (must be ≤ max capacity "
            f"and divisible by gcd of capacities/initial levels)."
        )

    return WaterJugProblem(caps, target, initial), caps, target, weight, None


def _run_algorithm(problem, algo, weight=2.5, idastar_max_nodes=None):
    if algo == "bfs":
        return bfs(problem)
    if algo == "dfs":
        return dfs(problem)
    if algo == "ucs":
        return ucs(problem)
    if algo == "bidirectional":
        return bidirectional(problem)
    if algo in ("astar", "astar-classic"):
        return astar(problem, admissible_heuristic(problem))
    if algo == "wastar":
        return weighted_astar(problem, admissible_heuristic(problem), weight=weight)
    if algo == "astar-ml":
        return astar(problem, learned_heuristic(problem, MODEL))
    if algo == "greedy":
        return greedy(problem, learned_heuristic(problem, MODEL))
    if algo == "idastar":
        return idastar(problem, admissible_heuristic(problem), max_nodes=idastar_max_nodes)
    return astar(problem, admissible_heuristic(problem))


def _serialize_steps(result):
    return [
        {"action": a, "state": list(s), "cost": c}
        for (a, s), c in zip(result.path, result.step_costs)
    ]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/solve", methods=["POST"])
def solve():
    data = request.get_json(silent=True) or {}
    try:
        problem, caps, target, weight, err = _parse_and_validate(data)
        if err:
            return jsonify(error=err), 400

        algo = data.get("algo", "astar")
        result = _run_algorithm(problem, algo, weight=weight, idastar_max_nodes=100000)

        if not result.found:
            return jsonify(error="No solution found by this algorithm (node limit reached or unreachable)."), 400

        return jsonify(
            steps=_serialize_steps(result),
            total_cost=result.cost,
            caps=list(caps),
            initial=list(problem.initial_state()),
            target=target,
            nodes_expanded=result.nodes_expanded,
            time_ms=round(result.time_sec * 1000, 2),
            algo=algo,
            weight=weight,
        )

    except Exception as e:
        return jsonify(error=str(e)), 500


@app.route("/compare", methods=["POST"])
def compare():
    """Run all 9 search algorithms side-by-side on the same configuration."""
    data = request.get_json(silent=True) or {}
    try:
        problem, caps, target, weight, err = _parse_and_validate(data)
        if err:
            return jsonify(error=err), 400

        algo_specs = [
            ("bfs",           "BFS (Min Steps)"),
            ("ucs",           "UCS (Optimal Cost)"),
            ("astar",         "A* (Admissible h)"),
            ("wastar",        f"Weighted A* (w={weight:g})"),
            ("astar-ml",      "A* + MLP Neural h"),
            ("greedy",        "Greedy + MLP h"),
            ("bidirectional", "Bidirectional BFS"),
            ("idastar",       "IDA* (Admissible h)"),
            ("dfs",           "DFS (Uninformed)"),
        ]

        raw_results = []
        bfs_steps = None
        bfs_cost = None
        ucs_cost = None
        ucs_nodes = None

        for key, label in algo_specs:
            r = _run_algorithm(problem, key, weight=weight, idastar_max_nodes=50000)
            if key == "bfs" and r.found:
                bfs_steps = r.length
                bfs_cost = r.cost
            elif key == "ucs" and r.found:
                ucs_cost = r.cost
                ucs_nodes = r.nodes_expanded
            raw_results.append((key, label, r))

        results = []
        for key, label, r in raw_results:
            pruned_vs_ucs = None
            if ucs_nodes and ucs_nodes > 0 and r.found:
                pruned_vs_ucs = round((1.0 - r.nodes_expanded / ucs_nodes) * 100.0, 1)

            cost_saved_vs_bfs = None
            if bfs_cost is not None and r.found:
                cost_saved_vs_bfs = round(bfs_cost - r.cost, 2)

            results.append({
                "algo": key,
                "label": label,
                "found": r.found,
                "steps_count": r.length if r.found else None,
                "total_cost": r.cost if r.found else None,
                "optimal_cost": (r.found and ucs_cost is not None and r.cost == ucs_cost),
                "optimal_steps": (r.found and bfs_steps is not None and r.length == bfs_steps),
                "nodes_expanded": r.nodes_expanded,
                "pruned_vs_ucs_pct": pruned_vs_ucs,
                "cost_saved_vs_bfs": cost_saved_vs_bfs,
                "time_ms": round(r.time_sec * 1000, 2),
                "steps": _serialize_steps(r) if r.found else [],
            })

        return jsonify(
            caps=list(caps),
            initial=list(problem.initial_state()),
            target=target,
            weight=weight,
            bfs_steps=bfs_steps,
            bfs_cost=bfs_cost,
            ucs_cost=ucs_cost,
            ucs_nodes=ucs_nodes,
            results=results,
        )

    except Exception as e:
        return jsonify(error=str(e)), 500


if __name__ == "__main__":
    print("\n  Water Jug Solver GUI (Non-Uniform Water Costs)")
    print("  Open http://127.0.0.1:5000 in your browser\n")
    app.run(debug=False, port=5000)
