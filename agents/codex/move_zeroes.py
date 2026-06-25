def solve(nums):
    result = []
    zeros = 0
    for n in nums:
        if n != 0:
            result.append(n)
        else:
            zeros += 1
    return result + [0] * zeros
