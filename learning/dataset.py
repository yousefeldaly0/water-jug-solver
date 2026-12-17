"""Dataset generation via multi-source backwards Dijkstra.

For each solvable (capacities, target): explores every reachable state from
(0, ..., 0), reverses all weighted edges, and runs multi-source Dijkstra
backwards from all goal states to label every state with its exact minimum
remaining non-uniform action cost c*(n).
"""
import heapq
import itertools
from collections import deque

import pandas as pd

from problem import WaterJugProblem
from solvability import is_solvable
from learning.features import FEATURE_NAMES, state_features


def exact_costs(problem):
    """Return {state: min remaining action cost to a goal state} for all reachable states."""
    start = problem.initial_state()
    seen = {start}
    queue = deque([start])
    reverse = {start: []}
    while queue:
        s = queue.popleft()
        for _, nxt, cost in problem.successors(s):
            reverse.setdefault(nxt, []).append((s, cost))
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)

    dist = {s: 0 for s in seen if problem.is_goal(s)}
    pq = [(0, s) for s in dist]
    heapq.heapify(pq)
    while pq:
        d, s = heapq.heappop(pq)
        if d > dist[s]:
            continue
        for prev, cost in reverse.get(s, []):
            nd = d + cost
            if prev not in dist or nd < dist[prev]:
                dist[prev] = nd
                heapq.heappush(pq, (nd, prev))
    return dist


# Backwards-compatible alias
exact_distances = exact_costs


def generate_configs(max2=12, max3=9):
    for caps in itertools.combinations_with_replacement(range(2, max2 + 1), 2):
        yield caps
    for caps in itertools.combinations_with_replacement(range(2, max3 + 1), 3):
        yield caps


def build_dataset(path="data/dataset.csv"):
    rows = []
    for caps in generate_configs():
        for target in range(1, max(caps) + 1):
            if not is_solvable(caps, target):
                continue
            problem = WaterJugProblem(caps, target)
            for state, c_star in exact_costs(problem).items():
                rows.append(
                    state_features(caps, target, state)
                    + [c_star, "-".join(map(str, caps)) + f"@{target}"]
                )
    df = pd.DataFrame(rows, columns=FEATURE_NAMES + ["label", "config"])
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")
    return df


if __name__ == "__main__":
    build_dataset()
