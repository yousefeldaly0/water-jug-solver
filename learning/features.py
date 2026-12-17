"""Feature engineering for state representation.

Jugs are canonicalized (sorted ascending by (capacity, amount)) and zero-padded
to MAX_JUGS so a single unified model is permutation-invariant across jug orderings
(e.g., (8, 5, 3) and (3, 5, 8) produce identical feature vectors) and handles
both 2- and 3-jug problems seamlessly.
"""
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
    # Sort (cap, amt) pairs ascending so jug ordering never causes train/test shift
    pairs = sorted(zip(capacities, state), key=lambda p: (p[0], p[1]))
    sorted_caps = [c for c, _ in pairs]
    sorted_amts = [a for _, a in pairs]

    pad = MAX_JUGS - n
    caps = sorted_caps + [0] * pad
    amts = sorted_amts + [0] * pad
    diffs = [abs(a - target) for a in sorted_amts] + [0] * pad
    g = reduce(gcd, sorted_caps)
    return (
        caps + [target, n, g] + amts + diffs
        + [
            min(abs(a - target) for a in sorted_amts),
            sum(sorted_amts),
            sum(1 for a, c in pairs if a == c),
            sum(1 for a in sorted_amts if a == 0),
        ]
    )
