def solve(nums, target):
    # Sub-optimal O(n^2) time, O(1) space solution
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return sorted([i, j])
    return []
