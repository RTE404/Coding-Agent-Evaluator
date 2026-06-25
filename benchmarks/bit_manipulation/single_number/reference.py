from functools import reduce
from operator import xor


def solve(nums: list[int]) -> int:
    """O(n) XOR — pairs cancel, unique value remains."""
    return reduce(xor, nums)
