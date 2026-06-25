def solve(nums):
    if not nums:
        return 0
    if len(nums) == 1:
        return nums[0]
    prev2, prev1 = 0, 0
    for x in nums:
        tmp = max(prev1, prev2 + x)
        prev2, prev1 = prev1, tmp
    return prev1
