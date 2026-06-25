def solve(nums):
    nums = sorted(nums)
    result = []

    def bt(start, curr):
        result.append(curr[:])
        for i in range(start, len(nums)):
            curr.append(nums[i])
            bt(i + 1, curr)
            curr.pop()

    bt(0, [])
    return sorted(result)
