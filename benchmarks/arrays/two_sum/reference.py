def solve(nums: list[int], target: int) -> list[int]:
    """O(n) hash-table solution."""
    seen = {}
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return sorted([seen[complement], i])
        seen[num] = i
    return []
