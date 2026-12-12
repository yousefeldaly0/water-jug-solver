"""Feature engineering for state representation.
Padded to MAX_JUGS so a single unified model handles both 2- and 3-jug problems."""
from functools import reduce
from math import gcd

MAX_JUGS = 3
FEATURE_NAMES = (
    [f"cap{i+1}" for i in range(MAX_JUGS)] + ["target", "n_jugs", "gcd"]
    + [f"amt{i+1}" for i in range(MAX_JUGS)]
    + [f"diff{i+1}" for i in range(MAX_JUGS)]
    + ["min_diff", "total_water", "n_full", "n_empty"]
)


def state_features(capacities, target, state):
    n = len(capacities)
    pad = MAX_JUGS - n
    caps = list(capacities) + [0] * pad
    amts = list(state) + [0] * pad
    diffs = [abs(a - target) for a in state] + [0] * pad
    g = reduce(gcd, capacities)
    return (caps + [target, n, g] + amts + diffs
            + [min(abs(a - target) for a in state), sum(state),
               sum(1 for a, c in zip(state, capacities) if a == c),
               sum(1 for a in state if a == 0)])
