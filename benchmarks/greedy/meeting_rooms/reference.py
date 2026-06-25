def solve(intervals: list[list[int]]) -> bool:
    """O(n log n) sort by start, check overlaps."""
    intervals = sorted(intervals, key=lambda x: x[0])
    for i in range(1, len(intervals)):
        if intervals[i][0] < intervals[i - 1][1]:
            return False
    return True
