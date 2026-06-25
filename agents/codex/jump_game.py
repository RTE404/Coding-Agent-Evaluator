def solve(nums):
    n = len(nums)
    can_reach = [False] * n
    can_reach[0] = True
    for i in range(n):
        if can_reach[i]:
            for j in range(i + 1, min(n, i + nums[i] + 1)):
                can_reach[j] = True
    return can_reach[n - 1]
