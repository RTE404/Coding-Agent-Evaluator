def solve(nums):
    farthest = 0
    for i, v in enumerate(nums):
        if i > farthest:
            return False
        farthest = max(farthest, i + v)
    return True
