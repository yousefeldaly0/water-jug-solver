"""Bidirectional BFS search.
The goal is a SET of states (any jug == target), so the backward search
starts from all goal states simultaneously and expands true reverse edges
(problem.predecessors). The two frontiers expand level by level until they
share a common state, guaranteeing a valid minimum-step path.
"""
import itertools
import time
from collections import deque

from .common import SearchResult


def _all_goal_states(problem):
    """Generate all valid states where at least one jug equals problem.target."""
    caps = problem.capacities
    target = problem.target
    n = problem.n
    goals = set()
    for i in range(n):
        if target <= caps[i]:
            ranges = [
                (target,) if j == i else range(caps[j] + 1)
                for j in range(n)
            ]
            for state in itertools.product(*ranges):
                goals.add(state)
    return goals


def _merge_paths(fwd_parents, bwd_next, meeting):
    """Reconstruct full valid forward path: initial -> meeting -> goal.
    Returns (path, total_cost, step_costs).
    """
    fwd = []
    fwd_costs = []
    state = meeting
    while fwd_parents[state] is not None:
        parent, action, step_cost = fwd_parents[state]
        fwd.append((action, state))
        fwd_costs.append(step_cost)
        state = parent
    fwd.reverse()
    fwd_costs.reverse()

    bwd = []
    bwd_costs = []
    state = meeting
    while bwd_next[state] is not None:
        nxt, action, step_cost = bwd_next[state]
        bwd.append((action, nxt))
        bwd_costs.append(step_cost)
        state = nxt

    path = fwd + bwd
    step_costs = fwd_costs + bwd_costs
    return path, sum(step_costs), step_costs


def bidirectional(problem, heuristic=None):
    """Bidirectional BFS using forward successors and backward predecessors.
    Guaranteed to return a valid minimum-step path (with exact non-uniform cost reported)."""
    t0 = time.perf_counter()
    start = problem.initial_state()

    if problem.is_goal(start):
        return SearchResult(True, [], 0, time.perf_counter() - t0, cost=0, step_costs=[])

    goal_states = _all_goal_states(problem)
    if not goal_states:
        return SearchResult(False, [], 0, time.perf_counter() - t0)

    # Forward frontier (from start): state -> (parent, action, step_cost) | None
    fwd_visited = {start: None}
    fwd_frontier = deque([start])

    # Backward frontier (from all goal states): state -> (next_state, action, step_cost) | None
    bwd_visited = {g: None for g in goal_states}
    bwd_frontier = deque(goal_states)

    expanded = 0

    def expand_level(frontier, visited, other_visited, forward):
        """Expand one full BFS level; return meeting state or None."""
        nonlocal expanded
        for _ in range(len(frontier)):
            state = frontier.popleft()
            expanded += 1
            neighbors = (
                problem.successors(state) if forward
                else problem.predecessors(state)
            )
            for action, nxt, step_cost in neighbors:
                if nxt not in visited:
                    visited[nxt] = (state, action, step_cost)
                    frontier.append(nxt)
                if nxt in other_visited:
                    return nxt
        return None

    while fwd_frontier and bwd_frontier:
        if len(fwd_frontier) <= len(bwd_frontier):
            meeting = expand_level(fwd_frontier, fwd_visited, bwd_visited, True)
        else:
            meeting = expand_level(bwd_frontier, bwd_visited, fwd_visited, False)

        if meeting is not None:
            path, total_cost, step_costs = _merge_paths(fwd_visited, bwd_visited, meeting)
            return SearchResult(True, path, expanded,
                                time.perf_counter() - t0,
                                cost=total_cost, step_costs=step_costs)

    return SearchResult(False, [], expanded, time.perf_counter() - t0)
