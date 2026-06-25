def solve(n: int) -> int:
    """O(n) O(1) Fibonacci-style DP."""
    if n <= 2:
        return n
    a, b = 1, 2
    for _ in range(n - 2):
        a, b = b, a + b
    return b
