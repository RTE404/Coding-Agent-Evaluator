def solve(strs):
    groups = {}
    for s in strs:
        k = tuple(sorted(s))
        if k not in groups:
            groups[k] = []
        groups[k].append(s)
    return [sorted(v) for v in groups.values()]
