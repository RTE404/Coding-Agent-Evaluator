def solve(nums, target):
    lookup = {}
    for idx, val in enumerate(nums):
        diff = target - val
        if diff in lookup:
            return sorted([lookup[diff], idx])
        lookup[val] = idx
    return []
