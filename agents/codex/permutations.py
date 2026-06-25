def solve(nums):
    if len(nums) <= 1:
        return [list(nums)]
    result = []
    for i, n in enumerate(nums):
        rest = nums[:i] + nums[i + 1:]
        for p in solve(rest):
            result.append([n] + p)
    return sorted(result)
