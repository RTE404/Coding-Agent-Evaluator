def solve(nums: list[int], k: int) -> list[int]:
    """O(n) three-reversal rotation."""
    n = len(nums)
    if n == 0:
        return nums
    k = k % n
    if k == 0:
        return nums[:]
    nums = nums[:]
    nums[:] = nums[::-1]
    nums[:k] = nums[:k][::-1]
    nums[k:] = nums[k:][::-1]
    return nums
