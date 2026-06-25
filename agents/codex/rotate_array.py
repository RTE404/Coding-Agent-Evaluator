def solve(nums, k):
    if not nums:
        return nums[:]
    n = len(nums)
    k = k % n
    result = nums[:]
    for _ in range(k):
        result = [result[-1]] + result[:-1]
    return result
