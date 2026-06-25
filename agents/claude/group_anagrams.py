from collections import defaultdict

def solve(strs):
    groups = defaultdict(list)
    for s in strs:
        groups[tuple(sorted(s))].append(s)
    return [sorted(g) for g in groups.values()]
