"""Comprehensive verification tests for Water Jug search, heuristics, ML, and Flask GUI.

Verifies:
  1. Non-uniform action costs cause BFS, UCS, A*, and Weighted A* to differ meaningfully.
  2. Exhaustive admissibility: 0 <= admissible_heuristic(s) <= true_min_cost(s) on EVERY reachable state.
  3. Optimality guarantees: cost(UCS) == cost(A*) <= cost(BFS) and cost(WA*) <= w * cost(UCS).
  4. Visited-state re-opening: A* with an inconsistent admissible heuristic re-opens states
     when a strictly cheaper g-cost path is discovered and still returns the optimal cost.
  5. Path legality for every algorithm (BFS, DFS, UCS, Bidirectional, A*, WA*, A*+MLP, Greedy, IDA*).
  6. ML feature permutation invariance: (8, 5, 3) and (3, 5, 8) produce identical feature vectors.
  7. Flask API (/solve, /compare) repeated calls, validation, and zero-step edge cases.
"""
import os
import joblib

import app as app_mod
from experiments import TEST_CASES
from heuristics import admissible_heuristic, learned_heuristic
from learning.dataset import exact_costs
from learning.features import state_features
from problem import WaterJugProblem
from search.bidirectional import bidirectional
from search.informed import astar, greedy, idastar, weighted_astar
from search.uninformed import bfs, dfs, ucs
from solvability import is_solvable


def _assert_valid_path(problem, result, name):
    assert result.found, f"{name} failed to find a solution"
    assert len(result.path) == len(result.step_costs), f"{name} step_costs mismatch"
    computed_cost = problem.path_cost(result.path)
    assert computed_cost == result.cost == sum(result.step_costs), (
        f"{name} cost mismatch: computed={computed_cost}, reported={result.cost}"
    )
    final_state = result.path[-1][1] if result.path else problem.initial_state()
    assert problem.is_goal(final_state), f"{name} did not end at goal: {final_state}"


def test_admissibility_and_optimality():
    model_path = "models/mlp.joblib" if os.path.exists("models/mlp.joblib") else "models/rf.joblib"
    model = joblib.load(model_path)

    bfs_vs_ucs_diff = 0
    ucs_vs_astar_diff = 0
    astar_vs_wastar_diff = 0

    extra_cases = [
        ((3, 14), 10, None),
        ((4, 6), 3, (3, 0)),       # already at goal
        ((4, 6), 1, (3, 0)),       # odd custom initial state
        ((4, 6), 3, (2, 0)),       # unsolvable with even initial state
    ]

    for caps, target, init in TEST_CASES + extra_cases:
        problem = WaterJugProblem(caps, target, init)
        solv = is_solvable(caps, target, init)
        r_bfs = bfs(problem)
        if not r_bfs.found:
            assert not solv or caps == (4, 6)
            continue
        assert solv, f"False negative solvability on {caps}, {target}, {init}"

        # 1. Exhaustive admissibility check on EVERY reachable state
        h_adm = admissible_heuristic(problem)
        true_c = exact_costs(problem)
        for s, c_star in true_c.items():
            hv = h_adm(s)
            assert 0.0 <= hv <= c_star + 1e-9, (
                f"Admissibility violation on {caps}->{target} state={s}: h={hv} > c*={c_star}"
            )

        # 2. Run all algorithms & check legal transitions + exact cost accounting
        r_ucs = ucs(problem)
        r_astar = astar(problem, h_adm)
        r_wa = weighted_astar(problem, h_adm, weight=2.5)
        r_ml = astar(problem, learned_heuristic(problem, model))
        r_gr = greedy(problem, learned_heuristic(problem, model))
        r_bi = bidirectional(problem)
        r_dfs = dfs(problem)
        r_ida = idastar(problem, h_adm, max_nodes=50000)

        for name, res in [
            ("BFS", r_bfs),
            ("UCS", r_ucs),
            ("A*", r_astar),
            ("WA*(2.5)", r_wa),
            ("A*+MLP", r_ml),
            ("Greedy+MLP", r_gr),
            ("Bidirectional", r_bi),
            ("DFS", r_dfs),
        ]:
            _assert_valid_path(problem, res, f"{name} {caps}->{target}")
        if r_ida.found:
            _assert_valid_path(problem, r_ida, f"IDA* {caps}->{target}")
            assert r_ida.cost == r_ucs.cost, f"IDA* not cost-optimal on {caps}->{target}"

        # 3. Hard optimality guarantees
        assert r_ucs.cost <= r_bfs.cost, f"UCS cost {r_ucs.cost} > BFS cost {r_bfs.cost}"
        assert r_astar.cost == r_ucs.cost, f"A* cost {r_astar.cost} != UCS cost {r_ucs.cost}"
        assert r_astar.cost <= r_bfs.cost, f"A* cost {r_astar.cost} > BFS cost {r_bfs.cost}"
        assert r_wa.cost <= 2.5 * r_ucs.cost + 1e-9, f"WA* violated w-bound: {r_wa.cost} > 2.5*{r_ucs.cost}"
        assert r_bi.length == r_bfs.length, f"Bidirectional not step-optimal: {r_bi.length} vs {r_bfs.length}"

        if r_ucs.cost < r_bfs.cost:
            bfs_vs_ucs_diff += 1
        if r_astar.nodes_expanded < r_ucs.nodes_expanded:
            ucs_vs_astar_diff += 1
        if r_wa.nodes_expanded < r_astar.nodes_expanded or r_wa.cost != r_astar.cost:
            astar_vs_wastar_diff += 1

    assert bfs_vs_ucs_diff >= 4, f"Expected BFS and UCS to differ in cost on >=4 cases, got {bfs_vs_ucs_diff}"
    assert ucs_vs_astar_diff >= 4, f"Expected A* to expand fewer nodes than UCS on >=4 cases, got {ucs_vs_astar_diff}"
    assert astar_vs_wastar_diff >= 4, f"Expected WA* to differ from A* on >=4 cases, got {astar_vs_wastar_diff}"
    print(
        f"[PASS] Admissibility & Optimality verified! "
        f"(UCS<BFS cost: {bfs_vs_ucs_diff} cases, A*<UCS nodes: {ucs_vs_astar_diff} cases, "
        f"WA*!=A*: {astar_vs_wastar_diff} cases)"
    )


def test_inconsistent_heuristic_reopening():
    """Verify A* re-opens closed states when a strictly cheaper g-cost is found."""
    class DiamondGraph:
        # S -> A (cost 1), S -> B (cost 2)
        # B -> C (cost 2) [g=4], A -> C (cost 10) [g=11], C -> G (cost 1)
        # With inconsistent admissible h: h(S)=0, h(A)=0, h(B)=3, h(C)=0, h(G)=0
        # A is popped before B (f=1 < f=5), then C is popped via A at g=11!
        # Next B is popped (f=5), discovers cheaper path to C (g=4 < 11).
        # A broken closed-set A* would skip C and return suboptimal cost 12;
        # proper best_g re-opening must return optimal cost 5!
        edges = {
            "S": [("S->A", "A", 1), ("S->B", "B", 2)],
            "A": [("A->C", "C", 10)],
            "B": [("B->C", "C", 2)],
            "C": [("C->G", "G", 1)],
            "G": [],
        }
        def initial_state(self): return "S"
        def is_goal(self, s): return s == "G"
        def successors(self, s): return self.edges[s]

    g = DiamondGraph()
    h_map = {"S": 0, "A": 0, "B": 3, "C": 0, "G": 0}  # admissible: true c*=(5, 11, 3, 1, 0)
    r_ucs = ucs(g)
    r_astar = astar(g, lambda s: h_map[s])
    assert r_ucs.cost == 5 and r_astar.cost == 5, (
        f"Re-opening failed! UCS={r_ucs.cost}, A*={r_astar.cost} (expected 5)"
    )
    print("[PASS] Inconsistent admissible heuristic re-opening verified (optimal cost 5)!")


def test_ml_feature_permutation_invariance():
    f1 = state_features((8, 5, 3), 4, (8, 0, 0))
    f2 = state_features((3, 5, 8), 4, (0, 0, 8))
    f3 = state_features((5, 8, 3), 4, (0, 8, 0))
    assert f1 == f2 == f3, f"Feature vector not permutation-invariant: {f1} vs {f2}"
    print("[PASS] ML feature permutation invariance verified!")


def test_flask_gui_endpoints_and_repeated_runs():
    client = app_mod.app.test_client()
    r = client.get("/")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    for token in ["Compare All 9 Algorithms", "resetReplay()", "resetAll()", "Weighted A*", "Total Cost"]:
        assert token in html, f"Missing expected UI element: {token}"

    # Repeated /solve calls across different configs and algorithms
    for payload in [
        {"caps": [3, 11], "initial": [0, 0], "target": 7, "algo": "bfs"},
        {"caps": [3, 11], "initial": [0, 0], "target": 7, "algo": "ucs"},
        {"caps": [3, 11], "initial": [0, 0], "target": 7, "algo": "astar"},
        {"caps": [3, 11], "initial": [0, 0], "target": 7, "algo": "wastar", "weight": 2.5},
        {"caps": [8, 5, 3], "initial": [8, 0, 0], "target": 4, "algo": "astar-ml"},
        {"caps": [4, 6], "initial": [3, 0], "target": 3, "algo": "astar"},  # 0 steps
    ]:
        resp = client.post("/solve", json=payload)
        assert resp.status_code == 200, f"/solve failed on {payload}: {resp.get_json()}"
        d = resp.get_json()
        assert "total_cost" in d and "steps" in d

    # /compare verifies UCS == A* <= BFS on (11, 8, 5) -> 7
    resp = client.post("/compare", json={"caps": [11, 8, 5], "initial": [0, 0, 0], "target": 7, "weight": 2.5})
    assert resp.status_code == 200
    by_algo = {row["algo"]: row for row in resp.get_json()["results"]}
    assert by_algo["ucs"]["total_cost"] == 15
    assert by_algo["astar"]["total_cost"] == 15
    assert by_algo["bfs"]["total_cost"] == 17
    assert by_algo["astar"]["nodes_expanded"] < by_algo["ucs"]["nodes_expanded"]

    # Clean 400 validation on bad/empty inputs (no 500 crashes)
    for bad in [
        {"caps": [6, 9], "initial": [0, 0], "target": 4},
        {"caps": [None, 5], "target": 3},
        {"caps": [3, 5], "target": None},
        {"caps": [3, 5], "target": 4, "weight": 0.5},
    ]:
        resp = client.post("/solve", json=bad)
        assert resp.status_code == 400, f"Expected 400 on {bad}, got {resp.status_code}"

    print("[PASS] Flask API (/solve, /compare, repeated runs, 400 validation) verified!")


if __name__ == "__main__":
    test_admissibility_and_optimality()
    test_inconsistent_heuristic_reopening()
    test_ml_feature_permutation_invariance()
    test_flask_gui_endpoints_and_repeated_runs()
    print("\nALL TESTS PASSED SUCCESSFULLY!")
