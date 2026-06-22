def solve(nums, target):
    num_map = {}
    for i, num in enumerate(nums):
        complement = target - num
        if complement in num_map:
            # Standardizing output as a sorted tuple/list of indices to avoid arbitrary ordering issues
            return sorted([num_map[complement], i])
        num_map[num] = i
    return []
