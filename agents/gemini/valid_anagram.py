from collections import Counter


def solve(s, t):
    return Counter(s) == Counter(t)
