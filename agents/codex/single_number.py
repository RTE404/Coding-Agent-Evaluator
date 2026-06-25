def solve(nums):
    from collections import Counter
    counts = Counter(nums)
    for n, c in counts.items():
        if c == 1:
            return n
    return None
