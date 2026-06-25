def solve(nums):
    if not nums:
        return [[]]
    result = []
    for i in range(len(nums)):
        for p in solve(nums[:i] + nums[i + 1:]):
            result.append([nums[i]] + p)
    return sorted(result)
