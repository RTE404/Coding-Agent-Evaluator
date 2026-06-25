def solve(nums):
    result = nums[:]
    pos = 0
    for num in result:
        if num != 0:
            result[pos] = num
            pos += 1
    for i in range(pos, len(result)):
        result[i] = 0
    return result
