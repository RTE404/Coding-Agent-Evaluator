def solve(nums):
    out = [x for x in nums if x != 0]
    return out + [0] * (len(nums) - len(out))
