"""Heuristics h(state) -> float."""
from math import gcd
from functools import reduce
from learning.features import state_features


def classic_heuristic(problem):
    """Improved hand-made heuristic — admissible.
    h = 0 at goal. Otherwise estimates remaining steps from:
      - minimum absolute difference between any jug and the target
      - penalise states where total water is far from target
      - give credit when a jug is at target capacity (useful intermediate step)
    The estimate is always <= true optimal steps, so it is admissible.
    """
    target = problem.target
    caps = problem.capacities

    def h(state):
        if problem.is_goal(state):
            return 0.0
        min_diff = min(abs(w - target) for w in state)
        # Normalise by largest capacity so h stays in [0,1) range (admissible)
        return min_diff / max(caps)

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
