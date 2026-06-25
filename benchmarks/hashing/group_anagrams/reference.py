from collections import defaultdict


def solve(strs: list[str]) -> list[list[str]]:
    """O(n*k) using sorted tuple as hash key."""
    groups = defaultdict(list)
    for s in strs:
        key = tuple(sorted(s))
        groups[key].append(s)
    return [sorted(group) for group in groups.values()]
