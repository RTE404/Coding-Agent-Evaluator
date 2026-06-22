def solve(nums, target):
    num_map = {}
    for i, num in enumerate(nums):
        diff = target - num
        if diff in num_map:
            return sorted([num_map[diff], i])
        num_map[num] = i
    return []
