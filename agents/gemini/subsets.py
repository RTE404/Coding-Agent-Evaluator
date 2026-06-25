def solve(nums):
    result = [[]]
    for n in sorted(nums):
        result = result + [s + [n] for s in result]
    return sorted(result)
