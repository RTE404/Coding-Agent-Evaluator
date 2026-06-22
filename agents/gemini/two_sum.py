def solve(nums, target):
    """
    Two sum solution.
    O(n) time, O(n) space.
    """
    m = {}
    for i in range(len(nums)):
        n = nums[i]
        c = target - n
        if c in m:
            return sorted([m[c], i])
        m[n] = i
    return []
