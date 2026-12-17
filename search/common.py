"""Shared result type and path reconstruction."""
from dataclasses import dataclass, field


@dataclass
class SearchResult:
    found: bool
    path: list = field(default_factory=list)        # [(action, state), ...]
    nodes_expanded: int = 0
    time_sec: float = 0.0
    cost: float = 0.0                               # total non-uniform action cost
    step_costs: list = field(default_factory=list)  # per-step costs aligned with path

    @property
    def length(self):
        return len(self.path)


def reconstruct(parents, state):
    """Reconstruct path and costs from parents map:
       parents[s] = (parent_state, action, step_cost) or None for start.
    Returns (path, total_cost, step_costs).
    """
    path = []
    step_costs = []
    while parents[state] is not None:
        parent, action, step_cost = parents[state]
        path.append((action, state))
        step_costs.append(step_cost)
        state = parent
    path.reverse()
    step_costs.reverse()
    return path, sum(step_costs), step_costs
