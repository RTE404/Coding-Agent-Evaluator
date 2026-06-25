def solve(nums, target):
    seen = {}
    for i, num in enumerate(nums):
        if target - num in seen:
            return sorted([seen[target - num], i])
        seen[num] = i
    return []
