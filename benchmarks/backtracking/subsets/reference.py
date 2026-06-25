def solve(nums: list[int]) -> list[list[int]]:
    """Iterative power-set generation."""
    result = [[]]
    for num in sorted(nums):
        result += [subset + [num] for subset in result]
    return sorted(result)
