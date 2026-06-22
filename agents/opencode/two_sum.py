def solve(nums, target):
    # Buggy solution, fails if correct sum is at the end
    num_map = {}
    for i in range(len(nums) - 1): # BUG: Doesn't check last element
        diff = target - nums[i]
        if diff in num_map:
            return sorted([num_map[diff], i])
        num_map[nums[i]] = i
    return []
