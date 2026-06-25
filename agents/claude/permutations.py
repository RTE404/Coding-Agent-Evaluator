def solve(nums):
    result = []

    def bt(path, remaining):
        if not remaining:
            result.append(path[:])
            return
        for i, num in enumerate(remaining):
            path.append(num)
            bt(path, remaining[:i] + remaining[i + 1:])
            path.pop()

    bt([], nums)
    return sorted(result)
