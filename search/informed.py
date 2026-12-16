"""Informed search: A*, Greedy best-first, and IDA*."""
import heapq
import itertools
import time
import math

from .common import SearchResult, reconstruct


def _best_first(problem, heuristic, use_g):
    t0 = time.perf_counter()
    start = problem.initial_state()
    counter = itertools.count()  # tie-breaker so heap never compares states
    parents = {start: None}
    g = {start: 0}
    frontier = [(heuristic(start), next(counter), start)]
    closed = set()
    expanded = 0
    while frontier:
        _, _, state = heapq.heappop(frontier)
        if state in closed:
            continue
        if problem.is_goal(state):
            return SearchResult(True, reconstruct(parents, state), expanded,
                                time.perf_counter() - t0)
        closed.add(state)
        expanded += 1
        for action, nxt in problem.successors(state):
            new_g = g[state] + 1
            if nxt not in g or new_g < g[nxt]:
                g[nxt] = new_g
                parents[nxt] = (state, action)
                f = heuristic(nxt) + (new_g if use_g else 0)
                heapq.heappush(frontier, (f, next(counter), nxt))
    return SearchResult(False, [], expanded, time.perf_counter() - t0)


def astar(problem, heuristic):
    return _best_first(problem, heuristic, use_g=True)


def greedy(problem, heuristic):
    return _best_first(problem, heuristic, use_g=False)


# ── IDA* (Iterative Deepening A*) ────────────────────────────────────────────
# Combines the memory efficiency of DFS (O(d) space) with the heuristic
# guidance of A*. Each iteration runs a depth-limited DFS with threshold
# f = g + h. The threshold grows to the smallest f-value that exceeded
# the previous limit, until a goal is found.

_FOUND = object()   # sentinel so we can return a path up the recursion
_LIMIT = object()   # sentinel when optional max_nodes budget is exceeded


def idastar(problem, heuristic, max_nodes=None):
    t0 = time.perf_counter()
    start = problem.initial_state()
    threshold = heuristic(start)
    path = [(None, start)]   # list of (action, state) pairs; action=None for root
    in_path = {start}        # O(1) cycle detection along the active DFS path
    expanded = [0]           # mutable counter shared across recursive calls

    def search(g, threshold):
        """Returns (_FOUND | _LIMIT | None, min_exceeded)."""
        action, state = path[-1]
        f = g + heuristic(state)
        if f > threshold:
            return None, f
        if problem.is_goal(state):
            return _FOUND, f
        if max_nodes is not None and expanded[0] >= max_nodes:
            return _LIMIT, math.inf
        min_exceeded = math.inf
        expanded[0] += 1
        for act, nxt in problem.successors(state):
            # avoid re-visiting any state already on the current path (prevents all cycles)
            if nxt in in_path:
                continue
            path.append((act, nxt))
            in_path.add(nxt)
            result, t = search(g + 1, threshold)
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
            # path[0] is (None, start), rest are (action, state)
            solution = [(act, st) for act, st in path[1:]]
            return SearchResult(True, solution, expanded[0],
                                time.perf_counter() - t0)
        if result is _LIMIT or t == math.inf:
            return SearchResult(False, [], expanded[0],
                                time.perf_counter() - t0)
        threshold = t   # advance to the next promising f-bound
