"""Solvability verification via Bézout's Identity and GCD.
Zero-cost optimization that prunes mathematically unsolvable targets before search.
"""
from functools import reduce
from math import gcd


def is_solvable(capacities, target, initial=None):
    """Necessary condition via Bézout's Identity: the target must fit in some jug
    and be a multiple of gcd(capacities, initial_amounts). When starting from
    empty jugs, this reduces to gcd(capacities)."""
    if target < 0 or target > max(capacities):
        return False
    values = list(capacities)
    if initial:
        values.extend(initial)
    return target % reduce(gcd, values) == 0
