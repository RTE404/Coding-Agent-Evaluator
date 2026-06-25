def solve(nums, target):
    # Linear scan fallback
    for i, n in enumerate(nums):
        if n == target:
            return i
    return -1
