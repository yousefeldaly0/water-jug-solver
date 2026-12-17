"""Informed search: A*, Weighted A*, Greedy Best-First, and IDA*.

All cost-aware algorithms use non-uniform step costs from problem.successors()
and best_g tracking (skipping stale heap entries via g_val > best_g[state]
while allowing strictly cheaper g-cost discoveries to re-open states cleanly).
This guarantees A* with any admissible heuristic (even an inconsistent one)
always finds the globally optimal cost (cost(A*) == cost(UCS) <= cost(BFS)).
"""
import heapq
import itertools
import math
import time

from .common import SearchResult, reconstruct


def _best_first(problem, heuristic, weight=1.0, use_g=True):
    t0 = time.perf_counter()
    start = problem.initial_state()
    counter = itertools.count()  # deterministic tie-breaker so heap never compares states
    parents = {start: None}
    best_g = {start: 0}
    f0 = weight * heuristic(start)
    # Heap item: (f, g, tie_breaker, state)
    frontier = [(f0, 0, next(counter), start)]
    expanded = 0

    while frontier:
        _, g_val, _, state = heapq.heappop(frontier)
        # Skip outdated entries; allows re-opening whenever a strictly cheaper g is found
        if g_val > best_g[state]:
            continue
        if problem.is_goal(state):
            path, total_cost, step_costs = reconstruct(parents, state)
            return SearchResult(True, path, expanded,
                                time.perf_counter() - t0,
                                cost=total_cost, step_costs=step_costs)
        expanded += 1
        for action, nxt, step_cost in problem.successors(state):
            new_g = g_val + step_cost
            if nxt not in best_g or new_g < best_g[nxt]:
                best_g[nxt] = new_g
                parents[nxt] = (state, action, step_cost)
                f = (new_g if use_g else 0) + weight * heuristic(nxt)
                heapq.heappush(frontier, (f, new_g, next(counter), nxt))

    return SearchResult(False, [], expanded, time.perf_counter() - t0)


def astar(problem, heuristic):
    """A* Search: f(n) = g(n) + h(n). Optimal in cost when h is admissible."""
    return _best_first(problem, heuristic, weight=1.0, use_g=True)


def weighted_astar(problem, heuristic, weight=2.5):
    """Weighted A* Search: f(n) = g(n) + w * h(n) with w > 1.
    Expands fewer nodes than A* while bounding solution cost <= w * optimal_cost
    when h is admissible.
    """
    if weight < 1.0:
        raise ValueError("Weighted A* requires weight >= 1.0")
    return _best_first(problem, heuristic, weight=float(weight), use_g=True)


def greedy(problem, heuristic):
    """Greedy Best-First Search: f(n) = h(n) (ignores accumulated g-cost)."""
    return _best_first(problem, heuristic, weight=1.0, use_g=False)


# ── IDA* (Iterative Deepening A*) ────────────────────────────────────────────
# Combines the O(d) memory efficiency of DFS with heuristic guidance f = g + h.

_FOUND = object()   # sentinel so we can return a path up the recursion
_LIMIT = object()   # sentinel when optional max_nodes budget is exceeded


def idastar(problem, heuristic, max_nodes=None):
    t0 = time.perf_counter()
    start = problem.initial_state()
    threshold = heuristic(start)
    # path entries: (action, state, step_cost); root has action=None, step_cost=0
    path = [(None, start, 0)]
    in_path = {start}        # O(1) cycle detection along the active DFS path
    expanded = [0]

    def search(g, threshold):
        """Returns (_FOUND | _LIMIT | None, min_exceeded)."""
        _, state, _ = path[-1]
        f = g + heuristic(state)
        if f > threshold:
            return None, f
        if problem.is_goal(state):
            return _FOUND, f
        if max_nodes is not None and expanded[0] >= max_nodes:
            return _LIMIT, math.inf
        min_exceeded = math.inf
        expanded[0] += 1
        for act, nxt, step_cost in problem.successors(state):
            if nxt in in_path:
                continue
            path.append((act, nxt, step_cost))
            in_path.add(nxt)
            result, t = search(g + step_cost, threshold)
            if result is _FOUND or result is _LIMIT:
                return result, t
            if t < min_exceeded:
                min_exceeded = t
            path.pop()
            in_path.remove(nxt)
        return None, min_exceeded

    while True:
        result, t = search(0, threshold)
        if result is _FOUND:
            solution = [(act, st) for act, st, _ in path[1:]]
            step_costs = [sc for _, _, sc in path[1:]]
            return SearchResult(True, solution, expanded[0],
                                time.perf_counter() - t0,
                                cost=sum(step_costs), step_costs=step_costs)
        if result is _LIMIT or t == math.inf:
            return SearchResult(False, [], expanded[0],
                                time.perf_counter() - t0)
        threshold = t
