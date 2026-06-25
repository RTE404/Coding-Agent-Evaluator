def solve(nums):
    max_r = 0
    for i in range(len(nums)):
        if i > max_r:
            return False
        if i + nums[i] > max_r:
            max_r = i + nums[i]
    return True
