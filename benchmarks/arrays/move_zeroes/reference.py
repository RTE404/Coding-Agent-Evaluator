def solve(nums: list[int]) -> list[int]:
    """O(n) two-pointer in-place, O(1) extra space."""
    pos = 0
    nums = nums[:]
    for num in nums:
        if num != 0:
            nums[pos] = num
            pos += 1
    for i in range(pos, len(nums)):
        nums[i] = 0
    return nums
