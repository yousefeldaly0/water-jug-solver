"""Bidirectional BFS search.
The goal is a SET of states (any jug == target), so the backward search
starts from all reachable goal states simultaneously, using reverse edges.
The two frontiers expand level by level until they share a common state.
"""
import time
from collections import deque

from .common import SearchResult, reconstruct


def _find_all_goal_states(problem):
    """BFS from initial state to discover every reachable goal state."""
    start = problem.initial_state()
    visited = {start}
    queue = deque([start])
    goals = []
    while queue:
        state = queue.popleft()
        if problem.is_goal(state):
            goals.append(state)
        for _, nxt in problem.successors(state):
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return goals


def _merge_paths(fwd_parents, bwd_parents, meeting):
    """Reconstruct full path: initial → meeting → goal."""
    # Forward half: initial → meeting
    fwd = []
    state = meeting
    while fwd_parents[state] is not None:
        parent, action = fwd_parents[state]
        fwd.append((action, state))
        state = parent
    fwd.reverse()

    # Backward half: meeting → goal (follow bwd_parents forward)
    state = meeting
    bwd = []
    while bwd_parents[state] is not None:
        parent, action = bwd_parents[state]
        bwd.append((action, parent))   # action label kept for readability
        state = parent
    # bwd is meeting→goal already in forward order
    return fwd + bwd


def bidirectional(problem, heuristic=None):
    """Bidirectional BFS.  Returns a SearchResult (may not be strictly
    optimal when the two frontiers meet at different depths, but is
    correct and usually far faster than plain BFS on large graphs)."""
    t0 = time.perf_counter()
    start = problem.initial_state()

    # ── Forward frontier (from start) ──────────────────────────────────
    fwd_visited = {start: None}      # state → (parent, action) | None for root
    fwd_frontier = deque([start])

    # ── Backward frontier (from all goal states) ───────────────────────
    goal_states = _find_all_goal_states(problem)
    if not goal_states:
        return SearchResult(False, [], 0, time.perf_counter() - t0)

    bwd_visited = {g: None for g in goal_states}
    bwd_frontier = deque(goal_states)

    expanded = 0

    def expand_level(frontier, visited, other_visited, forward):
        """Expand one full BFS level; return meeting state or None."""
        nonlocal expanded
        for _ in range(len(frontier)):
            state = frontier.popleft()
            expanded += 1
            for action, nxt in problem.successors(state):
                if nxt not in visited:
                    visited[nxt] = (state, action)
                    frontier.append(nxt)
                if nxt in other_visited:
                    return nxt          # frontiers met!
        return None

    while fwd_frontier or bwd_frontier:
        # Expand whichever frontier is smaller (balanced expansion)
        if len(fwd_frontier) <= len(bwd_frontier):
            meeting = expand_level(fwd_frontier, fwd_visited, bwd_visited, True)
        else:
            meeting = expand_level(bwd_frontier, bwd_visited, fwd_visited, False)

        if meeting is not None:
            path = _merge_paths(fwd_visited, bwd_visited, meeting)
            return SearchResult(True, path, expanded, time.perf_counter() - t0)

    return SearchResult(False, [], expanded, time.perf_counter() - t0)

