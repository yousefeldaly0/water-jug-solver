"""Heuristics h(state) -> float for non-uniform Water-Conservation costs.

Action costs in WaterJugProblem:
  - Fill jug i      : caps[i] - state[i]  (>= 1)
  - Empty jug i     : state[i]            (>= 1)
  - Pour jug i -> j : 1
"""
from learning.features import state_features


def admissible_heuristic(problem):
    """Provably admissible heuristic h(state) <= c*(state) for WaterJugProblem.

    Combines three mathematically sound lower bounds (taking their maximum):
      1. Water-deficit bound: Every transition satisfies cost(u, v) >= max(0, sum(v) - sum(u)).
         Since any goal state s_g has sum(s_g) >= target, reaching a goal from state
         requires total Fill cost >= max(0, target - sum(state)). Moreover, if
         sum(state) < target and target is not equal to any jug capacity, pure Fill
         actions alone cannot produce target, so at least one extra Pour/Empty action
         (cost >= 1) is also mandatory.
      2. Exact 1-step goal check: If no single legal move from state reaches a goal,
         at least 2 actions (cost >= 2) are required; if a 1-step goal move exists
         with cheapest cost c1, then any solution costs >= min(c1, 2).
      3. 2-jug pure-pour closure bound: When n == 2 and sum(state) >= target, pure
         Pour actions preserve total water and can only visit <= 3 states. If none of
         those states is a goal, any path must execute at least one Fill or Empty from
         one of those states (plus 1 pour cost if starting from a state != current).

    Because every bound individually satisfies lb(state) <= c*(state), their maximum
    is guaranteed admissible, so A* with this heuristic guarantees cost == UCS <= BFS.
    """
    target = problem.target
    caps = problem.capacities
    target_in_caps = target in caps
    cache = {}

    def h(state):
        if problem.is_goal(state):
            return 0.0
        cached = cache.get(state)
        if cached is not None:
            return cached

        total = sum(state)

        # Bound 1: water deficit (+1 non-fill step if target cannot be hit by Fill alone)
        need = max(0, target - total)
        extra = 1 if (need > 0 and not target_in_caps) else 0
        lb = need + extra

        # Bound 2: exact 1-step goal check
        min_1step = None
        for _, nxt, cost in problem.successors(state):
            if problem.is_goal(nxt):
                if min_1step is None or cost < min_1step:
                    min_1step = cost
        lb = max(lb, 2 if min_1step is None else min(min_1step, 2))

        # Bound 3: 2-jug pure-pour closure bound
        if problem.n == 2 and total >= target:
            c0, c1 = caps
            pour_states = {
                state,
                (min(c0, total), max(0, total - c0)),
                (max(0, total - c1), min(c1, total)),
            }
            if not any(problem.is_goal(ps) for ps in pour_states):
                best_escape = None
                for ps in pour_states:
                    fe_costs = (
                        [c - w for w, c in zip(ps, caps) if w < c]
                        + [w for w in ps if w > 0]
                    )
                    if fe_costs:
                        cand = (0 if ps == state else 1) + min(fe_costs)
                        if best_escape is None or cand < best_escape:
                            best_escape = cand
                if best_escape is not None:
                    lb = max(lb, best_escape)

        val = float(lb)
        cache[state] = val
        return val

    return h


# Alias preserved for backwards compatibility
classic_heuristic = admissible_heuristic


def learned_heuristic(problem, model):
    """Wrap a trained cost regressor as h(state). Predictions are cached.
    Because a learned model may slightly overestimate, A* with it is NOT
    guaranteed strictly optimal; use admissible_heuristic for guaranteed optimality.
    """
    cache = {}

    def h(state):
        if problem.is_goal(state):
            return 0.0
        if state not in cache:
            x = [state_features(problem.capacities, problem.target, state)]
            cache[state] = max(0.0, float(model.predict(x)[0]))
        return cache[state]

    return h
