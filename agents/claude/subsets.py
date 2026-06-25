def solve(nums):
    result = [[]]
    for num in sorted(nums):
        result += [subset + [num] for subset in result]
    return sorted(result)
