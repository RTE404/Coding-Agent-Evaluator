def solve(nums, k):
    n = len(nums)
    if not n:
        return nums[:]
    k %= n
    return nums[n - k:] + nums[:n - k]
