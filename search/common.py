"""Shared result type and path reconstruction."""
from dataclasses import dataclass, field


@dataclass
class SearchResult:
    found: bool
    path: list = field(default_factory=list)   # [(action, state), ...]
    nodes_expanded: int = 0
    time_sec: float = 0.0

    @property
    def length(self):
        return len(self.path)


def reconstruct(parents, state):
    """parents: {state: (parent_state, action)}"""
    path = []
    while parents[state] is not None:
        parent, action = parents[state]
        path.append((action, state))
        state = parent
    return path[::-1]
