"""Uninformed search algorithms: BFS (min steps), DFS, and UCS (min cost)."""
import heapq
import itertools
import time
from collections import deque

from .common import SearchResult, reconstruct


def bfs(problem, heuristic=None):
    """Breadth-First Search: guarantees minimum step count (ignores action costs)."""
    t0 = time.perf_counter()
    start = problem.initial_state()
    parents = {start: None}
    frontier = deque([start])
    expanded = 0
    while frontier:
        state = frontier.popleft()
        if problem.is_goal(state):
            path, total_cost, step_costs = reconstruct(parents, state)
            return SearchResult(True, path, expanded,
                                time.perf_counter() - t0,
                                cost=total_cost, step_costs=step_costs)
        expanded += 1
        for action, nxt, step_cost in problem.successors(state):
            if nxt not in parents:
                parents[nxt] = (state, action, step_cost)
                frontier.append(nxt)
    return SearchResult(False, [], expanded, time.perf_counter() - t0)


def dfs(problem, heuristic=None):
    """Depth-First Search: not optimal in steps or cost. Good for comparison."""
    t0 = time.perf_counter()
    start = problem.initial_state()
    parents = {start: None}
    stack = [start]
    expanded = 0
    while stack:
        state = stack.pop()
        if problem.is_goal(state):
            path, total_cost, step_costs = reconstruct(parents, state)
            return SearchResult(True, path, expanded,
                                time.perf_counter() - t0,
                                cost=total_cost, step_costs=step_costs)
        expanded += 1
        for action, nxt, step_cost in problem.successors(state):
            if nxt not in parents:
                parents[nxt] = (state, action, step_cost)
                stack.append(nxt)
    return SearchResult(False, [], expanded, time.perf_counter() - t0)


def ucs(problem, heuristic=None):
    """Uniform-Cost Search (Dijkstra): guarantees minimum total action cost.
    Uses best_g tracking so cheaper g-cost discoveries always replace older
    frontier entries cleanly, guaranteeing cost(UCS) <= cost(BFS).
    """
    t0 = time.perf_counter()
    start = problem.initial_state()
    counter = itertools.count()
    best_g = {start: 0}
    parents = {start: None}
    frontier = [(0, next(counter), start)]
    expanded = 0

    while frontier:
        g_val, _, state = heapq.heappop(frontier)
        if g_val > best_g[state]:
            continue  # stale heap entry superseded by a cheaper path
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
                heapq.heappush(frontier, (new_g, next(counter), nxt))

    return SearchResult(False, [], expanded, time.perf_counter() - t0)
