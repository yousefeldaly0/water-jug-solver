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


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/solve", methods=["POST"])
def solve():
    data = request.json
    try:
        caps    = tuple(int(c) for c in data["caps"] if str(c).strip())
        target  = int(data["target"])
        initial = tuple(int(x) for x in data.get("initial", [])) or None
        algo    = data.get("algo", "astar")

        if not (2 <= len(caps) <= 3):
            return jsonify(error="Provide 2 or 3 jug capacities."), 400
        if any(c <= 0 for c in caps):
            return jsonify(error="All capacities must be positive."), 400
        if target <= 0:
            return jsonify(error="Target must be positive."), 400
        if initial:
            if len(initial) != len(caps):
                return jsonify(error="Initial state length must match number of jugs."), 400
            if any(w < 0 or w > c for w, c in zip(initial, caps)):
                return jsonify(error="Initial water levels cannot exceed capacity or be negative."), 400
        if not is_solvable(caps, target, initial):
            return jsonify(error=f"No solution exists: target {target} is not reachable "
                                 f"with capacities {caps}  (must be ≤ max capacity "
                                 f"and divisible by gcd of capacities/initial levels)."), 400

        problem = WaterJugProblem(caps, target, initial)

        if algo == "bfs":
            result = bfs(problem)
        elif algo == "dfs":
            result = dfs(problem)
        elif algo == "bidirectional":
            result = bidirectional(problem)
        elif algo == "astar-classic":
            result = astar(problem, classic_heuristic(problem))
        elif algo == "idastar":
            result = idastar(problem, learned_heuristic(problem, MODEL))
        elif algo == "greedy":
            result = greedy(problem, learned_heuristic(problem, MODEL))
        else:  # astar (default)
            result = astar(problem, learned_heuristic(problem, MODEL))

        if not result.found:
            return jsonify(error="No solution found by this algorithm."), 400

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


if __name__ == "__main__":
    print("\n  Water Jug Solver GUI")
    print("  Open http://127.0.0.1:5000 in your browser\n")
    app.run(debug=False, port=5000)
