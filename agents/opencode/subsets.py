def solve(nums):
    result = [[]]
    for n in sorted(nums):
        new = [s + [n] for s in result]
        result.extend(new)
    return sorted(result)
