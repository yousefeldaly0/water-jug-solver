"""Solvability verification via Bézout's Identity and GCD.
Zero-cost optimization that prunes mathematically unsolvable targets before search.
"""
from functools import reduce
from math import gcd


def is_solvable(capacities, target):
    """Necessary condition from the initial empty state: the target must fit in
    some jug and be a multiple of gcd(capacities)."""
    if target < 0 or target > max(capacities):
        return False
    return target % reduce(gcd, capacities) == 0
