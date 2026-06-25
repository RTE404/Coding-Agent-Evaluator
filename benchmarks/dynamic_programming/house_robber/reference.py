def solve(nums: list[int]) -> int:
    """O(n) O(1) rolling two-variable DP."""
    prev2, prev1 = 0, 0
    for num in nums:
        curr = max(prev1, prev2 + num)
        prev2, prev1 = prev1, curr
    return prev1
