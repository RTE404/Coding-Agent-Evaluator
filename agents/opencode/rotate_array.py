def solve(nums, k):
    if not nums:
        return nums[:]
    result = nums[:]
    n = len(result)
    k = k % n if n else 0
    for _ in range(k):
        last = result[-1]
        for i in range(n - 1, 0, -1):
            result[i] = result[i - 1]
        result[0] = last
    return result
