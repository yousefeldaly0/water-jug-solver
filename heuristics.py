"""Heuristics h(state) -> float."""
from learning.features import state_features


def classic_heuristic(problem):
    """Hand-crafted admissible heuristic.
    h = 0 at any goal state. Otherwise computes:
        min(|w - target| for w in state) / max(capacities)
    Since target <= max(capacities) and 0 <= w <= max(capacities), for any
    non-goal state we have 0 < min_diff <= max(capacities), so h(state) <= 1.0
    <= h*(state) (every non-goal state needs at least 1 step). Therefore this
    heuristic is guaranteed admissible for A*.
    """
    target = problem.target
    max_cap = max(problem.capacities)

    def h(state):
        if problem.is_goal(state):
            return 0.0
        min_diff = min(abs(w - target) for w in state)
        return min_diff / max_cap

    return h


def learned_heuristic(problem, model):
    """Wrap a trained regressor as h(state). Predictions are cached.
    The model may overestimate, so A* with it is NOT guaranteed optimal."""
    cache = {}

    def h(state):
        if problem.is_goal(state):
            return 0.0
        if state not in cache:
            x = [state_features(problem.capacities, problem.target, state)]
            cache[state] = max(0.0, float(model.predict(x)[0]))
        return cache[state]
    return h
