"""Uninformed search algorithms: BFS (optimal) and DFS."""
import time
from collections import deque

from .common import SearchResult, reconstruct


def bfs(problem, heuristic=None):
    t0 = time.perf_counter()
    start = problem.initial_state()
    parents = {start: None}
    frontier = deque([start])
    expanded = 0
    while frontier:
        state = frontier.popleft()
        if problem.is_goal(state):
            return SearchResult(True, reconstruct(parents, state), expanded,
                                time.perf_counter() - t0)
        expanded += 1
        for action, nxt in problem.successors(state):
            if nxt not in parents:
                parents[nxt] = (state, action)
                frontier.append(nxt)
    return SearchResult(False, [], expanded, time.perf_counter() - t0)


def dfs(problem, heuristic=None):
    """Not optimal: finds *a* solution, often a long one. Good for comparison."""
    t0 = time.perf_counter()
    start = problem.initial_state()
    parents = {start: None}
    stack = [start]
    expanded = 0
    while stack:
        state = stack.pop()
        if problem.is_goal(state):
            return SearchResult(True, reconstruct(parents, state), expanded,
                                time.perf_counter() - t0)
        expanded += 1
        for action, nxt in problem.successors(state):
            if nxt not in parents:
                parents[nxt] = (state, action)
                stack.append(nxt)
    return SearchResult(False, [], expanded, time.perf_counter() - t0)
