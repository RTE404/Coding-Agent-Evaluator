def solve(n: int) -> int:
    """O(1) Brian Kernighan's algorithm."""
    count = 0
    while n:
        n &= n - 1
        count += 1
    return count
