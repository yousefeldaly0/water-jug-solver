"""Dataset generation via multi-source backwards BFS.
For each (capacities, target): explores every reachable state, then runs a
multi-source BFS backwards from all goal states to label each state with its
exact shortest-path step distance h*(n)."""
import itertools
from collections import deque

import pandas as pd

from problem import WaterJugProblem
from solvability import is_solvable
from learning.features import FEATURE_NAMES, state_features


def exact_distances(problem):
    """Return {state: min steps to a goal state} for all reachable states."""
    start = problem.initial_state()
    graph, seen, queue = {}, {start}, deque([start])
    while queue:
        s = queue.popleft()
        graph[s] = [nxt for _, nxt in problem.successors(s)]
        for nxt in graph[s]:
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    reverse = {s: [] for s in graph}
    for s, nxts in graph.items():
        for n in nxts:
            reverse[n].append(s)
    dist = {s: 0 for s in graph if problem.is_goal(s)}
    queue = deque(dist)
    while queue:
        s = queue.popleft()
        for p in reverse[s]:
            if p not in dist:
                dist[p] = dist[s] + 1
                queue.append(p)
    return dist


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
            for state, d in exact_distances(problem).items():
                rows.append(state_features(caps, target, state)
                            + [d, "-".join(map(str, caps)) + f"@{target}"])
    df = pd.DataFrame(rows, columns=FEATURE_NAMES + ["label", "config"])
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")
    return df


if __name__ == "__main__":
    build_dataset()
